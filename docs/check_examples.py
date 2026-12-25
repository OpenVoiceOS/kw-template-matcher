"""Compare the examples and tables of README.md and docs/ with the source and the tests."""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]
errors = []


def parse(path):
    return ast.parse((ROOT / path).read_text())


def const(node, names):
    if isinstance(node, ast.Attribute) and node.attr in names:
        return names[node.attr]
    return ast.literal_eval(node)


def method_call(node, *methods):
    return (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
            and node.func.attr in methods)


def test_facts():
    """(templates, method, utterance) -> value that a test asserts."""
    facts = {}
    for path in ("test/test_matcher.py", "test/test_opm.py"):
        for cls in (n for n in parse(path).body if isinstance(n, ast.ClassDef)):
            names = {a.targets[0].id: ast.literal_eval(a.value)
                     for a in cls.body if isinstance(a, ast.Assign)}
            for func in (n for n in cls.body if isinstance(n, ast.FunctionDef)):
                templates = samples = utterance = None
                for node in ast.walk(func):
                    if method_call(node, "add_templates"):
                        templates = tuple(const(e, names) for e in node.args[0].elts)
                    elif isinstance(node, ast.Dict):
                        for key, value in zip(node.keys, node.values):
                            if isinstance(key, ast.Constant) and key.value == "samples" \
                                    and isinstance(value, ast.List):
                                samples = tuple(const(e, names) for e in value.elts)
                    elif isinstance(node, ast.keyword) and node.arg == "utterance" \
                            and isinstance(node.value, ast.Constant):
                        utterance = node.value.value
                for node in ast.walk(func):
                    if not method_call(node, "assertEqual"):
                        continue
                    actual, expected = node.args[0], node.args[1]
                    try:
                        value = ast.literal_eval(expected)
                    except ValueError:
                        continue
                    if method_call(actual, "match", "predict"):
                        query = ast.literal_eval(actual.args[0])
                        facts[(templates, actual.func.attr, query)] = value
                    elif isinstance(actual, ast.Attribute) and actual.attr == "match_data":
                        facts[(samples, "transform", utterance)] = value
    return facts


def expansion_facts():
    """template -> sentences listed in the comments of the module's __main__ block."""
    facts, current = {}, None
    for line in (ROOT / "kw_template_matcher/__init__.py").read_text().splitlines():
        line = line.strip()
        if line.startswith("# ### "):
            current = line[6:].strip()
            facts[current] = []
        elif current and (line == "# -" or line.startswith("# - ")):
            facts[current].append(line[4:].strip())
        else:
            current = None
    return facts


def check_outputs():
    facts, expansions = test_facts(), expansion_facts()
    compared = 0
    for page in PAGES:
        name = page.relative_to(ROOT)
        for block in re.findall(r"^```python\n(.*?)^```", page.read_text(), re.S | re.M):
            lines = block.splitlines()
            templates = samples = utterance = None
            for stmt in ast.parse(block).body:
                for node in ast.walk(stmt):
                    if method_call(node, "add_templates"):
                        templates = tuple(ast.literal_eval(node.args[0]))
                    elif isinstance(node, ast.Dict):
                        for key, value in zip(node.keys, node.values):
                            if isinstance(key, ast.Constant) and key.value == "samples":
                                samples = tuple(ast.literal_eval(value))
                    elif isinstance(node, ast.keyword) and node.arg == "utterance":
                        utterance = ast.literal_eval(node.value)
                call = stmt.value if isinstance(stmt, ast.Expr) else None
                if not (isinstance(call, ast.Call) and getattr(call.func, "id", "") == "print"):
                    continue
                arg = call.args[0]
                if method_call(arg, "match", "predict"):
                    expected = facts.get((templates, arg.func.attr, ast.literal_eval(arg.args[0])))
                elif isinstance(arg, ast.Attribute) and arg.attr == "match_data":
                    expected = facts.get((samples, "transform", utterance))
                elif isinstance(arg, ast.Call) and getattr(arg.func, "id", "") == "expand_template":
                    expected = expansions.get(ast.literal_eval(arg.args[0]).strip())
                else:
                    expected = None
                output = lines[stmt.end_lineno] if stmt.end_lineno < len(lines) else ""
                shown = ast.literal_eval(output[2:]) if output.startswith("# ") else None
                compared += 1
                if expected is None or shown != expected:
                    errors.append(f"{name}: {ast.unparse(stmt)} shows {shown!r}, source gives {expected!r}")
    print(f"outputs compared: {compared}")


def signature(func):
    args = func.args
    defaults = [None] * (len(args.args) - len(args.defaults)) + list(args.defaults)
    parts = []
    for arg, default in zip(args.args, defaults):
        if arg.arg == "self":
            continue
        text = f"{arg.arg}: {ast.unparse(arg.annotation)}"
        parts.append(text if default is None else f"{text} = {ast.unparse(default)}")
    returns = f" -> {ast.unparse(func.returns)}" if func.returns else ""
    return f"({', '.join(parts)}){returns}"


def check_signatures():
    source = {}
    for node in parse("kw_template_matcher/__init__.py").body:
        if isinstance(node, ast.FunctionDef):
            source[node.name] = node.name + signature(node)
        elif isinstance(node, ast.ClassDef):
            for func in node.body:
                if isinstance(func, ast.FunctionDef):
                    key = node.name if func.name == "__init__" else func.name
                    text = key + signature(func)
                    source[key] = text.removesuffix(" -> None") if key == node.name else text
    shown = set(re.findall(r"^### `(.+)`$", (ROOT / "docs/api.md").read_text(), re.M))
    if shown != set(source.values()):
        errors.append(f"docs/api.md signatures differ: {sorted(shown ^ set(source.values()))}")
    print(f"signatures compared: {len(source)}")


def table(text, header):
    """First column -> other cells of the table that starts with ``header``."""
    rows = {}
    for line in text.split(header, 1)[1].split("\n\n")[0].splitlines()[2:]:
        cells = [c.strip().strip("`") for c in line.strip("|").split("|")]
        rows[cells[0]] = cells[1:]
    return rows


def check_plugin():
    page = (ROOT / "docs/opm-plugin.md").read_text()
    project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
    group = "opm.transformer.intent"
    (entry, target), = project["entry-points"][group].items()
    opm = parse("kw_template_matcher/opm.py")

    init = next(n for n in ast.walk(opm) if method_call(n, "__init__"))
    name, priority = (ast.literal_eval(a) for a in init.args[:2])
    rows = table(page, "| Entry point group |")
    if rows != {group: [entry, str(priority), name]}:
        errors.append(f"entry point table {rows} != {group}, {entry}, {priority}, {name}")

    for path in ("README.md", "docs/opm-plugin.md"):
        for block in re.findall(r"^```json\n(.*?)^```", (ROOT / path).read_text(), re.S | re.M):
            keys = set(json.loads(block)["intent_transformers"])
            if keys != {entry}:
                errors.append(f"{path}: config names {keys}, entry point is {entry}")

    module, cls = target.split(":")
    if f"`{module}.{cls}`" not in (ROOT / "docs/api.md").read_text():
        errors.append(f"docs/api.md does not name {module}.{cls}")

    topics, fields = set(), set()
    for node in ast.walk(opm):
        if method_call(node, "on"):
            topic = node.args[0]
            if isinstance(topic, ast.Constant):
                topics.add(topic.value)
            elif ast.unparse(topic) == "SpecMessage.INTENT_REGISTER_TEMPLATE.value":
                # the value of the constant, as the tests send it
                topics.update(v for v in re.findall(r'"(ovos\.intent\.register\.\w+)"',
                                                    (ROOT / "test/test_opm.py").read_text()))
        if method_call(node, "get") and ast.unparse(node.func.value) in ("message.data", "data"):
            if isinstance(node.args[0], ast.Constant):
                fields.add(node.args[0].value)
        if isinstance(node, ast.keyword) and node.arg in ("name_key", "blacklist_key"):
            fields.add(node.value.value)
        if isinstance(node, ast.FunctionDef) and node.name == "_unpack_object":
            fields.update(d.value for d in node.args.defaults)
    documented = set(table(page, "| Topic |"))
    if documented != topics:
        errors.append(f"topic table {documented} != {topics}")
    documented = set(table(page, "| Field |"))
    if documented != fields:
        errors.append(f"field table differs: {sorted(documented ^ fields)}")
    print(f"topics compared: {len(topics)}, fields compared: {len(fields)}")


check_outputs()
check_signatures()
check_plugin()
for error in errors:
    print("FAIL", error)
print(f"differences: {len(errors)}")
sys.exit(1 if errors else 0)

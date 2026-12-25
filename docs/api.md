# API reference
<!-- agent-hint
covers: signatures and behaviour of the public functions, classes and methods
source: kw_template_matcher/__init__.py, kw_template_matcher/opm.py
generated: no
verify: python3 docs/check_examples.py
see: docs/templates.md, docs/matching.md
-->

This page lists the public names of the package.

```python
from kw_template_matcher import TemplateMatcher, expand_template, expand_slots
```

## Functions

### `expand_template(template: str) -> list[str]`

Returns each sentence of the template, sorted, with no duplicates. Each `{slot}` stays as text.

### `expand_slots(template: str, slots: dict[str, list[str]]) -> list[str]`

Calls `expand_template`. Then it puts each combination of values from `slots` into each sentence. `slots` maps a slot name to a list of values.

## `TemplateMatcher`

### `TemplateMatcher()`

Takes no argument. The `templates` attribute maps a set of slot names, joined with `|`, to a list of sentences.

### `add_templates(templates: List[str]) -> None`

Expands each template and stores each sentence that has a slot. It does not store a sentence two times.

### `match(query: str, threshold: Optional[float] = None) -> Dict[str, str]`

Returns the slots of the first result of `predict`, or `{}`.

### `predict(query: str, threshold: Optional[float] = None) -> List[Tuple[float, Dict[str, str]]]`

Returns one `(score, slots)` pair for each sentence that matches, highest score first. See [Matching](matching.md).

## Plugin class

`kw_template_matcher.opm.KeywordTemplateMatcher` is the OVOS intent transformer. See [the plugin page](opm-plugin.md).

---
[← Matching](matching.md) · [Home](index.md) · [Next →](opm-plugin.md)

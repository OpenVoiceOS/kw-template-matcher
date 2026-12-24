# AGENTS.md

`keyword-template-matcher` expands sentence templates with slots and matches utterances against them. It also ships an OVOS intent transformer that adds slot values to an intent match.

## Map

| Path | Contents |
|---|---|
| `kw_template_matcher/__init__.py` | `TemplateMatcher`, `expand_template`, `expand_slots` |
| `kw_template_matcher/opm.py` | `KeywordTemplateMatcher`, the `opm.transformer.intent` plugin |
| `kw_template_matcher/version.py` | the version block that the release workflow edits |
| `test/test_matcher.py` | matching, scores, letter case, transform cases |
| `test/test_opm.py` | registration, malformed templates, blacklists, transform rules |
| `examples/` | scripts that use the library |
| `docs/` | user pages and `check_examples.py` |
| `pyproject.toml` | metadata, dependencies and the entry point |

## Setup and tests

`.github/workflows/build_tests.yml` installs the package with the `test` extra and runs `pytest` on `test/`. The same steps in a local venv are:

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e ".[test]"
.venv/bin/python -m pytest test
```

The repository has no lint workflow.

## Docs check

```bash
python3 docs/check_examples.py
```

It compares these items in `README.md` and `docs/` with the source and the tests:

- the printed outputs in the Python blocks
- the signatures in `docs/api.md`
- the plugin entry point
- the bus topics and the registration field names

It does not check other text, for example the `active` key, the syntax table or the `expand_slots` example. It needs only the standard library, with Python 3.11 or later for `tomllib`. No workflow runs it.

## Rules that the tests enforce

- A structurally exact match is never dropped. `threshold` raises a `DeprecationWarning` and has no effect.
- `predict` gives a score from 0 to 1.
- Literal words match with no regard to letter case. A slot value keeps the case of the utterance.
- A malformed template never stops the registration of the other templates.
- A skip warning names the skill, the intent, the language and the topic. A rejection warning names the skill and the language.
- `transform` does not overwrite a slot that the engine set. A `None` value counts as unset.
- A slot blacklist compares the whole value and applies to one language.
- Registration calls no deprecated `ovos-utils` helper.

## Release

Do not edit `version.py` by hand. `release_workflow.yml` publishes an alpha when a pull request merges into `dev`.

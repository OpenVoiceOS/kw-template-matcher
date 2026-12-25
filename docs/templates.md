# Templates
<!-- agent-hint
covers: template syntax, expand_template, expand_slots and their limits
source: kw_template_matcher/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: docs/matching.md, docs/api.md
-->

This page shows how to write a template and how to get its sentences.

## Expand a template

```python
from kw_template_matcher import expand_template

print(expand_template("sentence[s] can have (pre|suf)fixes mid word too"))
# ['sentence can have prefixes mid word too', 'sentence can have suffixes mid word too', 'sentences can have prefixes mid word too', 'sentences can have suffixes mid word too']

print(expand_template("play {query} [in ({device_name}|{skill_name}|{zone_name})]"))
# ['play {query}', 'play {query} in {device_name}', 'play {query} in {skill_name}', 'play {query} in {zone_name}']
```

## Syntax

| Syntax | Meaning |
|---|---|
| `{slot}` | a named part that takes text from the utterance |
| `[text]` | text that can be absent |
| `(a\|b\|c)` | alternatives, one in each sentence |

`expand_template` returns a sorted list with no duplicates. It keeps each `{slot}` as text. It removes the spaces at the start and at the end of each sentence.

An optional segment can hold alternatives. A template that is all optional also gives an empty sentence.

```python
from kw_template_matcher import expand_template

print(expand_template("[(this|that) is optional]"))
# ['', 'that is optional', 'this is optional']
```

## Limits

- **Spaces.** `expand_template` keeps the spaces inside a sentence. Put the space inside the brackets: `turn [the ]light on`. The form `turn [the] light on` gives `turn  light on`, with two spaces. An utterance with one space does not match that sentence.
- **Nested optional segments.** Do not put `[...]` inside `[...]`. The outer brackets stay in the sentences as text.
- **Slot names.** A slot name holds letters, digits and underscores. It does not start with a digit.
- **Repeated slot names.** For `TemplateMatcher`, use each slot name only one time in a sentence. A sentence with a repeated name makes each later call to `match` or `predict` on that matcher raise `re.error`.
- **Wildcard.** `simplematch` reads `*` in a template as any text. It gives no slot.

The OVOS plugin expands each template with `ovos-spec-tools`, which has different rules. See [the plugin page](opm-plugin.md).

## Generate sentences with slot values

`expand_slots` expands the template and then puts each value into its slot.

```python
from kw_template_matcher import expand_slots

sentences = expand_slots(
    "change [the ]brightness to {brightness_level} and color to {color_name}",
    {"brightness_level": ["low", "medium", "high"],
     "color_name": ["red", "green", "blue"]},
)
```

The list holds 18 sentences: two forms of `[the ]`, three levels and three colors. The sentences without `the` come first, because the forms are sorted.

A slot with no entry in the dictionary stays as `{name}`. A slot name that occurs two times in one sentence gets the same value in both places. The list then repeats sentences.

---
[Home](index.md) · [Next →](matching.md)

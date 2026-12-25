# Matching
<!-- agent-hint
covers: TemplateMatcher registration, matching, scores, letter case and limits
source: kw_template_matcher/__init__.py, test/test_matcher.py
generated: no
verify: python3 docs/check_examples.py
see: docs/templates.md, docs/api.md
-->

This page shows how `TemplateMatcher` finds slot values and how it ranks the results.

## Get each result with its score

```python
from kw_template_matcher import TemplateMatcher

matcher = TemplateMatcher()
matcher.add_templates(["turn on the {thing}"])

print(matcher.predict("turn on the lights"))
# [(0.75, {'thing': 'lights'})]
```

`match` returns only the slots of the first result. It returns `{}` when no template matches. Letter case does not count, and a slot value keeps the letter case of the utterance.

```python
from kw_template_matcher import TemplateMatcher

matcher = TemplateMatcher()
matcher.add_templates(["play {query}"])

print(matcher.match("Play The Beatles"))
# {'query': 'The Beatles'}
print(matcher.match("turn off the lights"))
# {}
```

## What happens

1. `add_templates` expands each template.
2. It stores each sentence that has a slot. It ignores a sentence with no slot.
3. It groups the sentences by their set of slot names.
4. `predict` tests each sentence against the utterance with `simplematch`.
5. It sorts the results by score, highest first.

A match is exact and covers the whole utterance. Each literal word of the sentence must be in the utterance, in the same order.

## Scores

The score is the number of literal words in the sentence divided by the number of words in the utterance. The maximum is 1. A word is literal when it is not a `{slot}`.

A sentence with more literal words ranks higher. Thus `play {query} on {device}` ranks before `play {query}` for the utterance `play jazz on spotify`.

Equal scores keep the order of registration. First, the group of slot names that you registered first comes first. Then, inside one group, the order of registration applies.

Use the score to compare the results for one utterance. It is not a confidence value.

## Limits

- **Greedy slots.** A slot takes as much text as it can. With `play {query} on {device}`, the utterance `play jazz on the beach on spotify` gives the query `jazz on the beach`.
- **Spaces and punctuation.** The matcher does not change the utterance. An extra space or a punctuation mark can stop a match, or can become part of a slot value.
- **Optional text.** A space outside the brackets can stop a match. See [Templates](templates.md#limits).

## The `threshold` argument

`threshold` is deprecated. `match` and `predict` accept it, raise a `DeprecationWarning`, and ignore it.

---
[← Templates](templates.md) · [Home](index.md) · [Next →](api.md)

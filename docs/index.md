# KeywordTemplateMatcher documentation
<!-- agent-hint
covers: the reading order of the pages
source: kw_template_matcher/__init__.py, kw_template_matcher/opm.py
generated: no
verify: python3 docs/check_examples.py
see: README.md
-->

Write one template, and read the slot values from each sentence that it describes.

To install the package, see the [README](../README.md#install).

```python
from kw_template_matcher import TemplateMatcher

matcher = TemplateMatcher()
matcher.add_templates(["set an alarm for {time}"])

print(matcher.match("set an alarm for seven thirty in the morning"))
# {'time': 'seven thirty in the morning'}
```

| Page | What you get there |
|---|---|
| [Templates](templates.md) | the template syntax, expansion, and sentence generation |
| [Matching](matching.md) | how a match works, how the scores rank, and the limits |
| [API reference](api.md) | each public class and function |
| [OVOS plugin](opm-plugin.md) | configuration, bus topics, and slot rules |

# KeywordTemplateMatcher
<!-- agent-hint
covers: what the library does, install, quickstart, the OVOS plugin, links into docs/
source: kw_template_matcher/__init__.py, kw_template_matcher/opm.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

KeywordTemplateMatcher is a Python library for sentence templates with slots. It expands a template into each sentence that the template describes. It also reads the slot values from an utterance that matches a template. The package includes an [OpenVoiceOS](https://github.com/OpenVoiceOS) intent transformer plugin.

## Install

```bash
uv pip install --prerelease=allow keyword-template-matcher
```

The newest stable release does not have the behaviour that these pages describe, so allow prereleases.

## Quickstart

A template has `{slot}` names, `[optional]` text and `(a|b)` alternatives.

```python
from kw_template_matcher import expand_template

print(expand_template("[hello,] (call me|my name is) {name}"))
# ['call me {name}', 'hello, call me {name}', 'hello, my name is {name}', 'my name is {name}']
```

`TemplateMatcher` stores templates and returns the slot values of the best match.

```python
from kw_template_matcher import TemplateMatcher

matcher = TemplateMatcher()
matcher.add_templates(["play {query}", "play {query} on {device}"])

print(matcher.match("play jazz on spotify"))
# {'query': 'jazz', 'device': 'spotify'}
```

A match is not fuzzy. The utterance must hold each literal word of one sentence that the template describes.

## OpenVoiceOS

The plugin adds slot values to an intent match before the skill receives it. It takes the templates from the intent registrations on the bus. The default configuration of `ovos-config` already has this entry. In `mycroft.conf` it is:

```json
{
  "intent_transformers": {
    "ovos-keyword-template-matcher": {}
  }
}
```

See [the plugin page](docs/opm-plugin.md) for the rules and the limits.

## Documentation

| Page | What you get there |
|---|---|
| [Templates](docs/templates.md) | the template syntax, expansion, and sentence generation |
| [Matching](docs/matching.md) | how a match works, how the scores rank, and the limits |
| [API reference](docs/api.md) | each public class and function |
| [OVOS plugin](docs/opm-plugin.md) | configuration, bus topics, and slot rules |
| [Examples](examples/) | scripts that you can run |
| [OVOS technical manual](https://openvoiceos.github.io/beta-technical-manual/intent-transformers/) | intent transformers in OpenVoiceOS |

## Credits

[simplematch](https://github.com/tfeldmann/simplematch) by Thomas Feldmann does the slot extraction. JarbasAI is the author of this package.

## License

MIT, as `pyproject.toml` declares. The repository has no license file.

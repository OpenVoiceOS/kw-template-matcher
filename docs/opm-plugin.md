# OVOS plugin
<!-- agent-hint
covers: the KeywordTemplateMatcher intent transformer, its configuration, bus topics, slot rules and limits
source: kw_template_matcher/opm.py, pyproject.toml, test/test_opm.py
generated: no
verify: python3 docs/check_examples.py
see: docs/matching.md
-->

The plugin is an intent transformer. After a pipeline plugin matches an intent, this plugin reads slot values from the utterance. It uses the templates that the skill registered for that intent. It adds the values to `match_data`.

## Example

This example registers a template and transforms a match, with no bus.

```python
from ovos_bus_client.message import Message
from ovos_bus_client.session import Session
from ovos_plugin_manager.templates.pipeline import IntentHandlerMatch
from kw_template_matcher.opm import KeywordTemplateMatcher

plugin = KeywordTemplateMatcher()
plugin.handle_register_template(Message(
    "ovos.intent.register.template",
    data={"intent_name": "demo.intent", "samples": ["play {query}"],
          "lang": "en-US", "skill_id": "test_skill"}))

match = IntentHandlerMatch(match_type="test_skill:demo.intent", match_data={},
                           skill_id="test_skill", utterance="play the beatles",
                           updated_session=Session(lang="en-US"))
print(plugin.transform(match).match_data)
# {'query': 'the beatles'}
```

## Install and enable

The plugin needs `ovos-bus-client` 2.11.1a1 or later. The stable release of `ovos-core` accepts only versions below 2.0.0. Thus, use a prerelease of `ovos-core`.

1. Run `uv pip install --prerelease=allow keyword-template-matcher` in the environment that runs `ovos-core`.
2. If an older version is already there, add `--upgrade` to the command.
3. Restart `ovos-core`.

The `plugins` extra of `ovos-core` also installs the package. The service loads the plugin when `mycroft.conf` names it under `intent_transformers`. The default configuration of `ovos-config` names it.

```json
{
  "intent_transformers": {
    "ovos-keyword-template-matcher": {"active": true}
  }
}
```

| Key | Default | Effect |
|---|---|---|
| `active` | `true` | `false` stops the load of the plugin |

The plugin reads no setting of its own. The transformer service reads `active`. `ovos-core` 2.5.5a2 and later also read an `order` list in the same section. Such a list runs only the plugins that it names. The stable release of `ovos-core` does not read `order`.

| Entry point group | Entry point name | Priority | Internal name |
|---|---|---|---|
| `opm.transformer.intent` | `ovos-keyword-template-matcher` | 1 | `keyword-templates` |

`ovos-core` 2.5.5a2 and later run a lower priority number first. The stable release of `ovos-core` runs the highest number first. Use the entry point name in `mycroft.conf`.

## Registration

The plugin listens on two bus topics. It stores templates for each language and each match name.

| Topic | Match name |
|---|---|
| `padatious:register_intent` | `name` |
| `ovos.intent.register.template` | `skill_id:intent_name` |

Two messages can carry the same registration. The plugin keeps one copy of each sentence.

| Field | Use |
|---|---|
| `name` | the intent name on `padatious:register_intent` |
| `intent_name` | the intent name on `ovos.intent.register.template` |
| `skill_id` | the skill, from the data or the context; `anonymous_skill` when both are empty |
| `lang` | the language; the session language when absent |
| `samples` | the templates |
| `file_name` | a file with one template on each line, read when `samples` is empty |
| `slot_blacklist` | values that a slot must not take, as `{slot: [values]}` |
| `blacklist` | the same, when it is a dictionary and `slot_blacklist` is absent; a list here has no effect |
| `blacklisted_words` | no effect in this plugin |

The plugin does these steps for each registration:

1. It expands each template with `ovos_spec_tools.expansion.expand`. That function applies the OVOS-INTENT-1 template rules. For example, it rejects a slot name with a capital letter, two adjacent slots and an unclosed brace.
2. It skips a malformed template and logs a warning. The warning names the skill, the intent, the language and the topic.
3. It logs a rejection warning when a template fails and no valid sentence remains.
4. It keeps only the sentences with a `{slot}`.

A message with no `samples` and no `file_name` registers nothing and logs a warning. When `samples` is empty and `file_name` is not a file, the handler raises `FileNotFoundError`.

## The transform step

The plugin takes the templates for the session language and for the `match_type` of the match. When there are none, it returns the match with no change. Otherwise, it matches the utterance as [Matching](matching.md) describes.

- A slot that the engine or an earlier transformer set keeps its value.
- A slot that is absent, or set to `None`, takes the value from the template.
- A value in the slot blacklist is not added. The comparison uses the whole value and ignores letter case.
- A slot blacklist applies to one language and one intent.

A skill reads each value from `message.data`.

## Limits

- **Language of the match.** The plugin uses the session language, not the `lang` of the match. When the two differ, the plugin does not use the templates of the match language. Multilingual matching in `ovos-core` can cause this.
- **No removal.** The plugin does not listen for the removal of an intent. Its templates stay until the process stops.
- **Exact text.** An engine can match an utterance that fits no template. Such a match gets no slots from this plugin.

---
[← API reference](api.md) · [Home](index.md)

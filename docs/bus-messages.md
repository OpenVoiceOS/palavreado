# Bus messages
<!-- agent-hint
covers: the message types that the pipeline plugins subscribe to and the replies they send
source: palavreado/opm.py
generated: no
verify: python3 docs/check_examples.py
see: docs/ovos-plugin.md
-->

This page lists the messages that the two pipeline plugins read and send. An intent name in these plugins is `<skill_id>:<intent_name>`.

## Keyword registration

| Message type | Data that the plugin reads | Effect |
|---|---|---|
| `ovos.intent.register.keyword` | `skill_id`, `intent_name`, `lang`, `required`, `optional`, `one_of`, `excluded`, `requires_context`, `excludes_context` | Adds or replaces an intent. |
| `ovos.entity.register` | `skill_id`, `entity_name`, `lang`, `samples` | Replaces the samples of a vocabulary name. |
| `ovos.intent.deregister` | `skill_id`, `intent_name` | Removes an intent from all languages. |
| `ovos.entity.deregister` | `entity_name` | Removes the samples of a vocabulary name. |
| `ovos.skill.deregister` | `skill_id` | Removes the intents of a skill. |
| `ovos.intent.enable` | `skill_id`, `intent_name` | Enables a disabled intent. |
| `ovos.intent.disable` | `skill_id`, `intent_name` | Disables an intent and keeps it. |

The `palavreado` plugin keeps the `excluded` words of an intent name when a message replaces or removes the intent. A later registration with that name has these words and its own.

In `ovos.intent.register.keyword`, each item of `required`, `optional`, `one_of` and `excluded` is a `{"name": ..., "samples": [...]}` object, and `one_of` is a list of groups. The plugin rejects a registration with a warning in these cases:

- `skill_id` or `intent_name` is missing.
- `required` and `one_of` are both empty.
- A vocabulary has no name or no samples.
- A vocabulary name occurs more than one time in `required` and `optional`, or it is in one of them and also in `one_of`.
- No configured language is close to `lang`.

A message that needs `skill_id` must carry it in its data. The plugin does not take it from the message context.

The samples of `ovos.entity.register` apply to a later `register_intent` that names the entity. A keyword registration uses only its own samples.

The plugins do not read template registrations (`ovos.intent.register.template`).

## Adapt registration

| Message type | Data that the plugin reads | Effect |
|---|---|---|
| `register_vocab` | `entity_value`, `entity_type`, `alias_of`, `regex`, `lang` | Adds a word to a vocabulary. With `alias_of`, the word goes into the vocabulary of that name. With `regex`, the plugin stores the pattern under `entity_type`. |
| `register_intent` | the Adapt intent: `name`, `requires`, `optional`, `at_least_one`, `requires_context`, `excludes_context`; and `lang` | Adds an intent from the vocabulary that the plugin has at that time. |
| `detach_intent` | `intent_name` | Removes an intent. |
| `detach_skill` | `skill_id` | Removes the intents of a skill, and the vocabulary whose name starts with the `skill_id`. |

Send `register_vocab` before the `register_intent` that uses it. A second `register_intent` with the same name keeps the slots of the first one.

A regex message without `entity_type` has no effect on an intent.

The `palavreado` plugin finds the intents of a skill by the start of their names. A `skill_id` that is the start of another `skill_id` removes the intents of both skills.

An OpenVoiceOS skill starts its vocabulary names with its `skill_id`. In that prefix, `_` replaces each character that is not a letter or a digit. So `detach_skill` keeps the vocabulary of a `skill_id` that has a `-` or a `.`.

## Queries

| Request | Data | Reply | Reply data |
|---|---|---|---|
| `intent.service.palavreado.get` | `utterance`, `lang` | `intent.service.palavreado.reply` | `intent`: the match data, or `null` |
| `intent.service.palavreado.manifest.get` | none | `intent.service.palavreado.manifest` | `intents` |
| `intent.service.palavreado.vocab.manifest.get` | none | `intent.service.palavreado.vocab.manifest` | `vocab` |

The `get` query does not apply the stage thresholds. Both plugins listen to the queries. When both are loaded, each one sends a reply.

## The match

The message type of a match is the intent name. Its data has the data of the utterance message and these fields:

| Field | Content |
|---|---|
| `name` | The intent name. |
| `conf` | The score. |
| `keywords` | For each filled vocabulary, the list of values. |
| `utterance` | The normalised utterance. |
| `utterance_remainder` | The words that no vocabulary used. |

The session can blacklist an intent or a skill. The plugins do not return a blacklisted intent.

---
[← Prev](ovos-plugin.md) · [Home](index.md) · [Next →](benchmark.md)

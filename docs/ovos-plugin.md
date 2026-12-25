# OpenVoiceOS pipeline plugins
<!-- agent-hint
covers: entry points, stage IDs, configuration, languages, differences from Adapt, the hierarchical plugin
source: pyproject.toml, palavreado/opm.py
generated: no
verify: python3 docs/check_examples.py
see: docs/bus-messages.md
-->

This page tells you how the two pipeline plugins behave in OpenVoiceOS. The [README](../README.md) has the install command and the steps to add the stages.

## The two plugins

| Entry point | Class | Behaviour |
|---|---|---|
| `palavreado` | `PalavreadoPipeline` | Matches all intents and keeps the best one. |
| `ovos-palavreado-hierarchical-pipeline` | `HierarchicalPalavreadoPipeline` | Selects one skill from its keywords, then matches only the intents of that skill. |

Both entry points are in the `opm.pipeline` group. To use a plugin, put its stage IDs in `intents.pipeline`. Write each ID with a hyphen before the level.

| Plugin | Stage IDs |
|---|---|
| `palavreado` | `palavreado-high`, `palavreado-medium`, `palavreado-low` |
| `ovos-palavreado-hierarchical-pipeline` | `ovos-palavreado-hierarchical-pipeline-high`, `ovos-palavreado-hierarchical-pipeline-medium`, `ovos-palavreado-hierarchical-pipeline-low` |

OpenVoiceOS loads each installed pipeline plugin, also when `intents.pipeline` does not name it. To stop one of them, add its entry point name to `intents.blacklisted_pipelines`.

## Configuration

| Key | Default | Effect |
|---|---|---|
| `conf_high` | `0.65` | Lowest score for the high stage. |
| `conf_med` | `0.45` | Lowest score for the medium stage. |
| `conf_low` | `0.25` | Lowest score for the low stage. |
| `max_words` | `50` | The plugin ignores an utterance with this number of words or more. |

A value of `0` gives the default.

The `palavreado` plugin reads `intents.palavreado`. When that section is absent or empty, it reads a top-level `palavreado` section.

The hierarchical plugin reads `intents.ovos-palavreado-hierarchical-pipeline`. When that section is absent or empty, it reads the same sections as the `palavreado` plugin. The class reads `intents.palavreado_hierarchical` only when code constructs it with no `config`. OpenVoiceOS always passes one.

```json
{
  "intents": {
    "ovos-palavreado-hierarchical-pipeline": {
      "conf_high": 0.65,
      "conf_med": 0.45,
      "conf_low": 0.25,
      "max_words": 50
    }
  }
}
```

## Languages

The plugins keep one set of intents for `lang` and one for each entry of `secondary_langs`. These two keys are top-level keys of `mycroft.conf`. Without `lang`, the plugins use `en-US`.

For an utterance, and for a registration, the plugin selects the configured language that is closest to the language tag. It accepts a regional variant, such as `pt-BR` for `pt-PT`, and a member of a macrolanguage, such as `arz` for `ar`. It rejects an unrelated language, such as `es` for `fr`. The plugin then does not store the registration or match the utterance.

[What it matches](matching.md#languages-and-words) tells you how words match in each language.

## Context

An intent can declare `requires_context` and `excludes_context`. The plugin checks them against the context of the session. A key belongs to the skill of the intent, unless the declaration gives it the `shared` scope.

When the session has a live text value whose name is equal to a keyword name of an intent, that value can fill the keyword. A value from the utterance has priority.

## Differences from Adapt

The plugins read the registration messages that the Adapt pipeline reads. They do not behave the same in these cases:

- The match data holds the values under `keywords`, as lists. It has no key for each vocabulary name. A skill handler that reads `message.data.get("<vocabulary name>")` does not get the value that the plugin found.
- Regex vocabulary of a skill (`.rx` files and `register_regex`) has no effect. An intent that requires an entity that only a regex defines does not match.
- In `register_vocab`, Adapt reads `alias_of` as the word that the alias stands for, and the alias stays in the vocabulary `entity_type`. palavreado reads `alias_of` as a vocabulary name. So an alias from that message does not match an intent from `register_intent`. The `ovos-workshop` prereleases from 9.3.0a1 also put the aliases in the samples of `ovos.intent.register.keyword`, and those samples match. `ovos-workshop` does not send that message when a vocabulary of the intent has no samples.
- palavreado does not enforce a `one_of` group. Each vocabulary of the group is optional. An intent that has only `one_of` groups, and no required vocabulary, never matches.
- The `utterance` in the match data is the normalised text. An apostrophe is a space there.
- Excluded vocabulary takes effect only when it arrives in `ovos.intent.register.keyword`.
- The score has a different formula. See [the score](matching.md#the-score).
- The plugin checks only the best intent of an utterance. When that intent is disabled, blacklisted by the session or blocked by a context rule, the plugin does not try the second intent.

## The hierarchical plugin

The hierarchical plugin takes the text before the `:` of an intent name as the skill. It has the differences above, and these:

- It ignores excluded vocabulary.
- When the session has a live context value for a keyword name of a registered intent, it returns no match.

## An intent does not match

1. Make sure that the stage IDs are in `intents.pipeline`.
2. Make sure that the language of the utterance is in `lang` or `secondary_langs`.
3. Ask the plugin for the match and for its intent list. See [the queries](bus-messages.md#queries).
4. Read [the differences from Adapt](#differences-from-adapt).
5. Look at the score. A long utterance with few keywords gets a lower score.

---
[← Prev](library.md) · [Home](index.md) · [Next →](bus-messages.md)

# Use from Python
<!-- agent-hint
covers: IntentCreator, IntentContainer, HierarchicalIntentContainer, context rules, excluded words
source: palavreado/__init__.py, palavreado/builder.py, palavreado/hierarchical.py, test/test_palavreado.py
generated: no
verify: python3 docs/check_examples.py
see: docs/matching.md
-->

This page tells you how to build intents and match utterances in your own program. The library does not need the `ovos` extra or a running OpenVoiceOS. The [README](../README.md) has the install command.

## Take a value from an utterance

An autoregex slot takes a value from a position in a pattern. The patterns use the [simplematch](https://github.com/tfeldmann/simplematch) syntax.

```python
from palavreado import IntentContainer, IntentCreator

container = IntentContainer()
container.add_intent(
    IntentCreator("buy")
    .require_autoregex("item", ["buy {item}", "purchase {item}",
                                "get {item}", "get {item} for me"])
)

result = container.calc_intent("buy milk")
print(result["name"])
print(result["conf"])
print(result["keywords"])
print(result["utterance_remainder"])
```

```text
buy
0.875
{'item': ['milk']}
buy
```

## Build an intent

`IntentCreator(name)` makes an intent. Each method adds samples to a slot and returns the creator, so you can chain the calls.

| Method | Slot | Samples |
|---|---|---|
| `require` | required | keywords |
| `optionally` | optional | keywords |
| `require_regex` | required | regular expressions |
| `optional_regex` | optional | regular expressions |
| `require_autoregex` | required | simplematch patterns |
| `optional_autoregex` | optional | simplematch patterns |
| `build` | | returns the intent as a dict |

Rules for samples:

- A keyword or autoregex sample can have alternatives, `(turn|switch) on`, and optional parts, `lights [please]`. The methods expand them when you call them.
- A regular expression is not expanded and not normalised. Each named group adds its value to `keywords`. A regular expression with no named group gives the matched text as the value of the slot.
- An autoregex pattern must match the full utterance. Use `*` for words that you do not need, as in `* number {number:int}`.
- In a sample that has brackets, write slot names in lowercase and do not write a type such as `{number:int}`.
- A container ignores case. The `case_sensitive` argument of the autoregex methods has no effect there.

## Match with a container

| `IntentContainer` member | Effect |
|---|---|
| `add_intent` | Adds a creator or a built dict. Raises `RuntimeError` when the name is in use. |
| `remove_intent` | Removes an intent. An unknown name is not an error. |
| `intent_names` | The names of the intents. |
| `calc_intent` | The best result. |
| `calc_intents` | All results, in the order of registration. |
| `set_context` | Sets a context as active for an intent. |
| `unset_context` | Removes an active context. |
| `require_context` | The intent matches only when the context is active. |
| `unrequire_context` | Removes that requirement. |
| `exclude_context` | The intent does not match when the context is active. |
| `unexclude_context` | Removes that block. |
| `exclude_keywords` | The intent does not match when the utterance has one of the words. |

The results of `calc_intents` also have the keys `_mw` and `_rw`. `calc_intent` uses them to sort equal scores and removes them from its result.

`remove_intent` keeps the context rules and the excluded words of that name. They apply again when you add an intent with the same name.

### Context rules

A context belongs to one intent. palavreado looks only at whether the context is active. It does not use the value.

```python
from palavreado import IntentContainer, IntentCreator

container = IntentContainer()
container.add_intent(IntentCreator("confirm").require("yes", ["yes", "yeah", "ok"]))
container.require_context("confirm", "confirm_active")

container.calc_intent("yes")["name"]   # None
container.set_context("confirm", "confirm_active")
container.calc_intent("yes")["name"]   # "confirm"
```

`calc_intent` and `calc_intents` also accept `context_candidates`, a dict of `{intent_name: {slot_name: value}}`. A candidate value fills a slot that the utterance did not fill.

### Excluded words

```python
from palavreado import IntentContainer, IntentCreator

container = IntentContainer()
container.add_intent(IntentCreator("play").require("kw", ["play"]))
container.exclude_keywords("play", ["do not play"])

container.calc_intent("please do not play music")["name"]   # None
container.calc_intent("play some music")["name"]            # "play"
```

An excluded word or phrase matches whole words and ignores case. For a single word, only spaces separate the words of the utterance. So `stop` does not block `stop, play music`. palavreado does not normalise an excluded word, and the plural rule does not apply. So an excluded word with an apostrophe never matches.

## Group intents in domains

`HierarchicalIntentContainer` matches in two steps. First it selects one domain from the keywords of the intents in each domain. Then it matches only the intents of that domain. An utterance that fits no domain gets no result.

```python
from palavreado import HierarchicalIntentContainer, IntentCreator

container = HierarchicalIntentContainer()

play = IntentCreator("play").require("PlayKw", ["play", "put on"])
container.register_domain_intent("media", play)

lights = IntentCreator("lights_on")
lights.require("OnKw", ["turn on", "switch on"])
lights.require("LightKw", ["lights", "lamp"])
container.register_domain_intent("home", lights)

container.calc_intent("play some jazz")["name"]      # "play"
container.calc_intent("nice weather today")["name"]  # None
```

| `HierarchicalIntentContainer` method | Effect |
|---|---|
| `register_domain_intent` | Adds an intent to a domain. |
| `remove_domain_intent` | Removes an intent from a domain. |
| `remove_domain` | Removes a domain and its intents. |
| `calc_domain` | The result of the domain step. |
| `calc_intent` | The best result. With `domain=`, it skips the domain step. |
| `calc_intents` | Up to `top_k` results of one domain, highest score first. The default of `top_k` is 5. |

The domain step learns keyword samples only. It does not learn regex or autoregex patterns. So an intent with no keyword samples matches only when another intent of its domain selects the domain, or when you give `domain=`.

The methods of this class do not accept `context_candidates`.

## Helper functions

| Function | Module | Effect |
|---|---|---|
| `expand_samples` | `palavreado.builder` | Expands the bracket syntax into a list of samples. |
| `pattern2regex` | `palavreado.builder` | Changes a simplematch pattern into a regular expression. |
| `normalize_utterance` | `palavreado.bracket_expansion` | Normalises an utterance. |
| `get_utterance_remainder` | `palavreado` | Returns the words of an utterance that the given samples do not use. |

`palavreado.bracket_expansion.expand_parentheses` is deprecated. Use `ovos_spec_tools.expand`.

---
[← Prev](matching.md) · [Home](index.md) · [Next →](ovos-plugin.md)

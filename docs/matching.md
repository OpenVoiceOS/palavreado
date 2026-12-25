# What it matches
<!-- agent-hint
covers: slot matching, normalisation, the confidence score and the choice of the best intent
source: palavreado/__init__.py, palavreado/bracket_expansion.py, test/test_palavreado.py
generated: no
verify: python3 docs/check_examples.py
see: docs/library.md
-->

This page tells you which utterances match an intent and how palavreado scores the match. It applies to the library and to the two pipeline plugins.

## An utterance and its match

This intent has one regex slot and one keyword slot. Both slots are required.

```python
from palavreado import IntentContainer, IntentCreator

container = IntentContainer()
rx = r'\b(at|in|for) (?P<Location>.*)'
container.add_intent(
    IntentCreator("time_in_location")
    .require_regex("Location", rx)
    .require("time", ["time"])
)

result = container.calc_intent("what time is it in London")
print(result["name"])
print(result["conf"])
print(result["keywords"])
print(result["utterance_remainder"])
```

```text
time_in_location
0.8833
{'Location': ['London'], 'time': ['time']}
what is it in
```

A result has these fields:

| Field | Content |
|---|---|
| `name` | The intent name, or `None` when no intent matches. |
| `conf` | The score, from 0 to 1, with 4 decimal places at most. |
| `keywords` | For each filled slot, the list of values. |
| `utterance` | The utterance after normalisation. |
| `utterance_remainder` | The words that no slot used. |

## When an intent matches

- Each required slot has a value. An intent with no required slot never matches.
- An optional slot adds to the score when it has a value.
- A keyword matches whole words. Case has no effect.
- A keyword of one word matches that word in any position.
- A keyword of more than one word needs all its words in the utterance. The score is lower when the words are not adjacent and in order.
- The value in `keywords` is a registered sample, which is not always the word of the utterance. With the samples `light` and `lights`, the word `lights` can give the value `light`.

```mermaid
flowchart LR
  U[Utterance] --> N[Normalise]
  N --> F[Remove the intents that an excluded word or a context rule blocks]
  F --> S[Fill the slots of each intent]
  S --> R{All required slots filled?}
  R -- yes --> C[Score]
  R -- no --> X[No result for this intent]
  C --> B[Select the best result]
```

## Normalisation

palavreado normalises the utterance and the keyword samples in the same way.

Each of these characters becomes a space:

| Code point | Character |
|---|---|
| U+0027 | apostrophe |
| U+2019 | right single quotation mark |
| U+2018 | left single quotation mark |
| U+02BC | modifier letter apostrophe |
| U+02B9 | modifier letter prime |
| U+0060 | grave accent |
| U+00B4 | acute accent |
| U+FF07 | fullwidth apostrophe |

So `it's` becomes `it s`. A sequence of spaces, tabs or line breaks becomes one space.

To compare words, palavreado also makes them lowercase and removes one final `s`. It keeps the `s` of a word that ends in `ss` and of a word of two letters or less. This rule makes `light` and `lights` equal. It is a simple rule for plurals, not a model of a language.

palavreado does not normalise a regex or an autoregex pattern. Do not write an apostrophe in a pattern. Write a space.

## Languages and words

The package has no word lists of its own. It matches the words that you, or the skills, register. The plural rule is the same for all languages.

Words must be separate in the text, with spaces or punctuation. A hyphen does not separate words. In a text without spaces between words, such as Chinese or Japanese, a keyword inside a sentence does not match.

## The score

Each filled slot gives points. palavreado then adjusts the total.

| Part of the score | Value |
|---|---|
| All required slots together | `1.0`, in equal parts |
| All optional slots together | `0.15`, in equal parts |
| Factor for a keyword whose words are not adjacent and in order | `0.8` |
| Factor for a slot that a regex filled | `0.9` |
| Each extra named group of a regex, as a factor of one optional part | `0.2` |
| Penalty, multiplied by the share of words that no slot used | `0.2` |
| Bonus, multiplied by the share of words that the slots used | `0.05` |
| Bonus, multiplied by the number of `keywords` entries divided by the number of slots | `0.05` |

A comma, a full stop, a question mark or an exclamation mark that is attached to a word counts as a word that no slot used. It does not add to the number of words of the utterance. `utterance_remainder` contains the mark. The exception is a mark inside the value of a named group of a regex or an autoregex pattern: the slot then uses the mark.

A regex or an autoregex pattern that fills a slot also uses each word that is equal to the slot name. For example, a slot `number` with the pattern `* number {number:int}` leaves `i want` from `i want number 3`. A `_` divides a slot name into words, and each of these words counts. A regex with no named group uses only the words of the slot name. The other words of the text that it matched stay unused, unless a different slot uses them.

The final score is between 0 and 1.

For the `lights_off` example of the [README](../README.md), the two required slots give `1.0`. The utterance has 8 words, and the slots do not use 5 of them. The score is `1.0 - 0.2 × 5/8 + 0.05 × 3/8 + 0.05 × 2/2`, which rounds to `0.9438`.

## The best match

`calc_intent` returns the intent with the highest score. For equal scores, it applies these rules in order:

1. The intent whose values have more words.
2. The intent that leaves fewer words.
3. The intent whose name is first in alphabetical order.

When no intent matches, `name` is `None`, `conf` is `0` and `keywords` is empty.

---
[Home](index.md) · [Next →](library.md)

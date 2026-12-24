# Comparison with Adapt
<!-- agent-hint
covers: the scripts in benchmark/, their data set and how to read their numbers
source: benchmark/compare.py, benchmark/accuracy.py, benchmark/dataset.py
generated: no
verify: python3 docs/check_examples.py
see: docs/matching.md
-->

This page tells you how to run the scripts that compare palavreado with Adapt on the same intents.

## Run the scripts

Run these commands in a clone of the repository:

```bash
uv venv .venv
uv pip install --python .venv/bin/python --prerelease=allow -e .
.venv/bin/python benchmark/accuracy.py
.venv/bin/python benchmark/compare.py
```

`accuracy.py` measures palavreado only. `compare.py` measures palavreado, then Adapt. To measure Adapt, install it before you run `compare.py`:

```bash
uv pip install --python .venv/bin/python --prerelease=allow ovos-adapt-parser
```

Without Adapt, `compare.py` prints a `[SKIP]` line for it.

## What the scripts print

- Accuracy, precision, recall and F1.
- The number of false positives and of false negatives.
- The median, the 95th percentile and the maximum time of one query.
- The utterances whose result is not the expected one.

## The data set

`benchmark/dataset.py` has 26 intents in 11 domains. Most intents need two keywords, an action and an object. The action words are the same in several domains, so the object word decides the domain.

The data set has utterances with an expected intent, and utterances that must match no intent. Many of the second group contain a keyword that is not used as a command.

## Reading the numbers

The data set is small and tuned by hand. It is a reference set to compare two keyword parsers, not a sample of real use. The mix of its sections changes the result and can favour one engine. Do not take a number from it as the accuracy of palavreado on your intents.

---
[← Prev](bus-messages.md) · [Home](index.md)

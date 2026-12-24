# AGENTS.md

palavreado is a keyword intent parser. It is a Python library and two OpenVoiceOS `opm.pipeline` plugins.

## Map

| Path | Content |
|---|---|
| `palavreado/__init__.py` | `IntentContainer`, the slot matching and the score |
| `palavreado/builder.py` | `IntentCreator` |
| `palavreado/bracket_expansion.py` | normalisation and the plural rule |
| `palavreado/hierarchical.py` | `HierarchicalIntentContainer` |
| `palavreado/opm.py` | the two pipeline plugins and their bus handlers |
| `palavreado/version.py` | the version, written by the release workflows |
| `pyproject.toml` | dependencies, the `ovos`, `dev` and `test` extras, entry points |
| `test/` | unit tests, plugin tests and ovoscope end-to-end tests |
| `benchmark/` | comparison with Adapt |
| `docs/` | user documentation |

## Setup and test

```bash
uv venv .venv
uv pip install --python .venv/bin/python --prerelease=allow -e ".[test]"
.venv/bin/pytest test/
```

- `.github/workflows/build-tests.yml` builds the package and runs `test/` with the `test` extra.
- `.github/workflows/coverage.yml` measures the coverage of `palavreado` on `test/`.
- `.github/workflows/ovoscope.yml` runs `test/test_ovoscope_e2e.py`, `test/test_ovoscope_hierarchical_e2e.py` and `test/end2end/`. These tests are skipped when `ovoscope` is not installed.
- `.github/workflows/lint.yml` runs `ruff check`.
- `.github/workflows/opm-check.yml` installs the `ovos` extra and checks that the plugins are found, import and have the pipeline interface.
- `.github/workflows/license_check.yml` and `pip_audit.yml` check the dependencies.

## Rules that tests enforce

- The core library imports and matches without the packages of the `ovos` extra (`test/test_core_import.py`).
- The plugins act on the `skill_id` of the message data, not of the context (`test/test_intent4_payload_skill_id.py`).
- A second `ovos.entity.register` replaces the samples (`test/test_spec_entity_replacement.py`).
- Language selection accepts regional and macrolanguage matches and rejects unrelated languages (`test/test_lang_distance_boundary.py`).
- `add_intent` raises `RuntimeError` for a name in use (`test/test_palavreado.py`).

## Docs

`docs/check_examples.py` compares the tables and examples in the pages with the source and the tests. Run it after a change to the pages or to the code:

```bash
python3 docs/check_examples.py
```

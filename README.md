# palavreado
<!-- agent-hint
covers: what palavreado is, how to install it, the OpenVoiceOS config, one Python example
source: pyproject.toml, palavreado/__init__.py, palavreado/opm.py, test/test_palavreado.py
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

palavreado is a keyword intent parser. You give each intent lists of words, and the intent matches an utterance that has a word from each required list. The package is a Python library and two [OpenVoiceOS](https://openvoiceos.org) pipeline plugins. The plugins take the intent registrations that the [Adapt](https://github.com/MycroftAI/adapt) pipeline takes.

## Install

For OpenVoiceOS, install the plugin in the environment that runs OpenVoiceOS:

```bash
uv pip install --prerelease=allow "palavreado[ovos]"
```

For the Python library only:

```bash
uv pip install --prerelease=allow palavreado
```

The `--prerelease=allow` option is necessary: the stable release on PyPI, 0.2.0, has no pipeline plugin, and these pages describe the prereleases.

## Use it in OpenVoiceOS

1. Put the stage IDs in the `intents.pipeline` list of `mycroft.conf`. If your list has Adapt stages, put each palavreado stage at the position of the Adapt stage.

   | Stage ID | The stage matches when the score is at least |
   |---|---|
   | `palavreado-high` | `conf_high` |
   | `palavreado-medium` | `conf_med` |
   | `palavreado-low` | `conf_low` |

2. Restart OpenVoiceOS.

The settings are optional. These are the defaults:

```json
{
  "intents": {
    "palavreado": {
      "conf_high": 0.65,
      "conf_med": 0.45,
      "conf_low": 0.25,
      "max_words": 50
    }
  }
}
```

| Key | Default | Effect |
|---|---|---|
| `conf_high` | `0.65` | Lowest score for the high stage. |
| `conf_med` | `0.45` | Lowest score for the medium stage. |
| `conf_low` | `0.25` | Lowest score for the low stage. |
| `max_words` | `50` | The plugin ignores an utterance with this number of words or more. |

Read [the differences from Adapt](docs/ovos-plugin.md#differences-from-adapt) before you replace Adapt. For example, regex files of a skill have no effect in palavreado.

## Use it from Python

```python
from palavreado import IntentContainer, IntentCreator

container = IntentContainer()
container.add_intent(
    IntentCreator("lights_off")
    .require("off", ["close", "off", "disable", "shutdown"])
    .require("light", ["light", "lights"])
)

result = container.calc_intent("turn off the lights and close the door")
print(result["name"])
print(result["conf"])
print(result["keywords"])
print(result["utterance_remainder"])
```

```text
lights_off
0.9438
{'off': ['off', 'close'], 'light': ['light']}
turn the and the door
```

## Documentation

| Page | What you get there |
|---|---|
| [What it matches](docs/matching.md) | Slots, normalisation, the score and the best match. |
| [Use from Python](docs/library.md) | The builder, the containers, context rules and excluded words. |
| [OpenVoiceOS pipeline plugins](docs/ovos-plugin.md) | Configuration, languages, differences from Adapt, the hierarchical plugin. |
| [Bus messages](docs/bus-messages.md) | The messages that the plugins read and send. |
| [Comparison with Adapt](docs/benchmark.md) | How to run the comparison scripts and how to read the numbers. |
| [OVOS technical manual: Palavreado](https://openvoiceos.github.io/beta-technical-manual/palavreado/) | palavreado in the OpenVoiceOS pipeline. |

## Credits

Originally an experimental research project by
[**TigreGóticoLda**](https://tigregotico.pt), polished and donated to
[OpenVoiceOS](https://openvoiceos.org). Its modernization, integration into
OpenVoiceOS, and intent benchmarking were funded by the NGI0 Commons Fund.

[![NGI0 Commons Fund](./ngi.png)](https://nlnet.nl/project/OpenVoiceOS)

This project was funded through the [NGI0 Commons Fund](https://nlnet.nl/commonsfund),
a fund established by [NLnet](https://nlnet.nl) with financial support from the
European Commission's [Next Generation Internet](https://ngi.eu) programme, under
the aegis of [DG Communications Networks, Content and Technology](https://commission.europa.eu/about-european-commission/departments-and-executive-agencies/communications-networks-content-and-technology_en)
under grant agreement No [101135429](https://cordis.europa.eu/project/id/101135429).

## License

[Apache 2.0](LICENSE.md)

"""The core library imports with its core dependencies only."""
import importlib
import sys
from unittest import mock

import pytest

from palavreado.bracket_expansion import expand_parentheses

# the packages that only the `ovos` extra installs
OVOS_EXTRA = ["ovos_bus_client", "ovos_config", "ovos_plugin_manager",
              "ovos_utils", "ovos_workshop"]


def test_core_works_without_the_ovos_extra():
    outside = {name: module for name, module in sys.modules.items()
               if name.split(".")[0] not in ["palavreado", *OVOS_EXTRA]}
    # None makes an import raise ModuleNotFoundError, as in a bare install
    blocked = dict.fromkeys(OVOS_EXTRA)
    with mock.patch.dict(sys.modules, {**outside, **blocked}, clear=True):
        palavreado = importlib.import_module("palavreado")
        container = palavreado.IntentContainer()
        container.add_intent(palavreado.IntentCreator("greet").require(
            "hello", ["(hello|hi) world"]))
        assert container.calc_intent("hi world")["name"] == "greet"


def test_deprecation_warning_points_at_the_caller():
    with pytest.warns(DeprecationWarning, match="ovos_spec_tools.expand") as caught:
        assert expand_parentheses("(a|b) c") == ["a c", "b c"]
    assert [warning.filename for warning in caught] == [__file__]

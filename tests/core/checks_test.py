"""Unit tests for core/checks.py — require()."""

import pytest

from ojhunt.core.checks import require


@pytest.mark.parametrize("cond", [False, "", [], 0, None])
def test_require_raises_value_error_for_falsy(cond):
    with pytest.raises(ValueError, match="^bad input$"):
        require(cond, "bad input")


@pytest.mark.parametrize("cond", [True, "x", [0], 1])
def test_require_passes_for_truthy(cond):
    assert require(cond, "bad input") is None

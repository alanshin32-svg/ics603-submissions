"""Literal cost/rate oracles from TESTING.md's required Step 5 rows."""

from decimal import Decimal

import pytest

from pharmaphriend.rules import estimate_standard_cost


@pytest.mark.parametrize(
    ("model", "input_tokens", "output_tokens", "expected"),
    [
        ("gpt-6-luna", 1000, 2000, "0.001100"),
        ("claude-haiku-4.5", 1000, 2000, "0.011000"),
        ("gemini-3.5-flash-lite", 1000, 2000, "0.005300"),
        ("gemini-3.5-flash-lite", 454, 762, "0.0020412"),
        ("gemini-3.5-flash-lite", 683, 96, "0.0004449"),
        ("gpt-6-luna", 272000, 0, "0.0272"),
        ("gpt-6-luna", 272001, 0, "0.0544002"),
    ],
    ids=[
        "luna-standard",
        "claude-standard",
        "gemini-standard",
        "recorded-gemini-first",
        "recorded-gemini-second",
        "luna-threshold-zero-output",
        "luna-above-threshold-zero-output",
    ],
)
def test_cost_matches_recorded_oracle(model, input_tokens, output_tokens, expected):
    cost, _, _, _ = estimate_standard_cost(model, input_tokens, output_tokens)
    assert cost == Decimal(expected)


@pytest.mark.parametrize(
    ("input_tokens", "expected_input_rate", "expected_output_rate"),
    [
        (271999, "0.10", "0.50"),
        (272000, "0.10", "0.50"),
        (272001, "0.20", "0.75"),
    ],
    ids=["below-tier", "at-tier", "above-tier"],
)
def test_luna_tier_applies_both_recorded_rates(
    input_tokens, expected_input_rate, expected_output_rate
):
    _, input_rate, output_rate, _ = estimate_standard_cost(
        "gpt-6-luna", input_tokens, 2000
    )
    assert input_rate == Decimal(expected_input_rate)
    assert output_rate == Decimal(expected_output_rate)

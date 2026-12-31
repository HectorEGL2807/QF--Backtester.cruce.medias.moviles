import numpy as np
import pytest

from conftest import make_df, prices
from returns import calculate_simple_returns
from signals import calculate_moving_average, calculate_state
from backtest import calculate_position, calculate_strategy_returns, calculate_net_returns


def build():
    """DataFrame with returns, state & position, with Short MA = 2, Long MA = 3"""
    df = make_df(prices).set_index("Date")
    df = calculate_simple_returns(df)
    df["Returns"] = df["Returns"].fillna(0)
    df = calculate_state(calculate_moving_average(df, 2, 3))
    return calculate_position(df)


def test_position_calculation():
    df = build()

    assert df["Target Position"].tolist() == [0, 0, 1, 1, 0, 0, 1, 1]
    assert df["Position"].tolist() == [0, 0, 0, 1, 1, 0, 0, 1]


def test_position_is_target_shifted_one_day():
    df = build()

    assert df["Position"].iloc[1:].tolist() == df["Target Position"].iloc[:-1].tolist()


def test_strategy_and_buy_and_hold_total_return():
    df = calculate_strategy_returns(build())

    assert df["Strategy Equity"].iloc[-1] - 1 == pytest.approx(39 / 44 - 1)
    assert df["Buy and Hold Equity"].iloc[-1] - 1 == pytest.approx(13 / 12 - 1)


def test_lookahead_would_inflate_the_result():
    df = build()

    cheat_return = df["Target Position"] * df["Returns"]

    assert (1 + cheat_return).prod() - 1 == pytest.approx(0.625)


def test_always_invested_after_start_equals_buy_and_hold():
    df = build()
    start = df["State"].first_valid_index()
    df["Position"] = (df.index > start).astype(int)

    result = calculate_strategy_returns(df)

    np.testing.assert_allclose(result["Strategy Equity"], result["Buy and Hold Equity"])


def test_never_invested_earns_nothing():
    df = build()
    df["Position"] = 0

    result = calculate_strategy_returns(df)

    assert (result["Strategy Equity"] == 1).all()

def test_strategy_returns_zero_cost_per_trade():
    df = build()
    df = calculate_strategy_returns(df)
    df = calculate_net_returns(df, cost_per_trade=0)

    np.testing.assert_allclose(df["Net Strategy Return"], df["Strategy Return"])
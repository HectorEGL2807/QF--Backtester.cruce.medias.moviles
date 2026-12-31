import numpy as np
import pandas as pd
import pytest

from conftest import make_df, prices
from returns import calculate_simple_returns
from signals import calculate_moving_average, calculate_state
from backtest import calculate_position, calculate_strategy_returns
from metrics import (
    calculate_total_return,
    calculate_cagr,
    calculate_annualized_volatility,
    calculate_sharpe_ratio,
    calculate_max_drawdown,
    build_performance_table,
)


def test_total_return():
    assert calculate_total_return(pd.Series([0.10, -0.10])) == pytest.approx(-0.01)


def test_cagr_one_year_and_two_years():
    one_year = pd.Series(np.full(252, 2 ** (1 / 252) - 1))     # el capital se duplica en 252 días
    two_years = pd.Series(np.full(504, 2 ** (1 / 504) - 1))    # se duplica en 504 días

    assert calculate_cagr(one_year) == pytest.approx(1.0)
    assert calculate_cagr(two_years) == pytest.approx(2 ** 0.5 - 1)


def test_annualized_volatility():
    returns = pd.Series([0.01, -0.01, 0.01, -0.01])

    # desviación diaria (n-1) = 0.01 * sqrt(4/3); anual = diaria * sqrt(252)
    assert calculate_annualized_volatility(returns) == pytest.approx(0.18330302779823363)


def test_sharpe_ratio_is_annualized():
    returns = pd.Series([0.01, 0.02, 0.03])    # media 0.02, desviación 0.01 -> Sharpe diario 2

    assert calculate_sharpe_ratio(returns) == pytest.approx(2 * np.sqrt(252))


def test_sharpe_ratio_without_volatility_is_nan():
    assert np.isnan(calculate_sharpe_ratio(pd.Series([0.01, 0.01, 0.01])))


def test_max_drawdown_from_equity_curve():
    equity = pd.Series([1.0, 1.2, 0.9, 1.1, 1.3, 1.04])
    returns = equity.pct_change().dropna()

    assert calculate_max_drawdown(returns) == pytest.approx(-0.25)


def test_max_drawdown_counts_initial_capital():
    # La caída inicial de 10% debe contarse desde el capital inicial (1.0)
    assert calculate_max_drawdown(pd.Series([-0.10, 0.05])) == pytest.approx(-0.10)


def test_max_drawdown_is_zero_when_only_gains():
    assert calculate_max_drawdown(pd.Series([0.01, 0.02, 0.03])) == pytest.approx(0.0)


def build_example(cost=0.01):
    """Ejemplo de 8 precios, ventanas 2 y 3, con costos armados a mano en el test."""
    df = make_df(prices).set_index("Date")
    df = calculate_simple_returns(df)
    df["Returns"] = df["Returns"].fillna(0)
    df = calculate_state(calculate_moving_average(df, 2, 3))
    df = calculate_strategy_returns(calculate_position(df))
    df["Trades"] = df["Position"].diff().abs().fillna(0)
    df["Net Strategy Return"] = df["Strategy Return"] - df["Trades"] * cost
    return df


def test_performance_table_on_example():
    table = build_performance_table(build_example(cost=0.01))

    assert table.loc["Retorno total", "Estrategia (bruta)"] == pytest.approx(39 / 44 - 1)
    assert table.loc["Retorno total", "Estrategia (neta)"] == pytest.approx(-0.139417, abs=1e-6)
    assert table.loc["Retorno total", "Comprar y mantener"] == pytest.approx(13 / 12 - 1)

    assert table.loc["Máximo drawdown", "Estrategia (bruta)"] == pytest.approx(-0.25)
    assert table.loc["Máximo drawdown", "Comprar y mantener"] == pytest.approx(-1 / 3)

    assert table.loc["% tiempo en el mercado", "Estrategia (bruta)"] == pytest.approx(0.6)
    assert table.loc["Operaciones", "Estrategia (neta)"] == 3
    assert table.loc["Operaciones", "Comprar y mantener"] == 1


def test_costs_never_improve_the_result():
    table = build_performance_table(build_example(cost=0.01))

    assert table.loc["Retorno total", "Estrategia (neta)"] < table.loc["Retorno total", "Estrategia (bruta)"] 
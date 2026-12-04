import numpy as np
import pandas as pd
from returns import calculate_simple_returns, calculate_log_returns, calculate_cumulative_returns

def make_df(prices):
    return pd.DataFrame({"Adj Close": prices})

def test_case_1():
    df = make_df([100, 110, 99])
    df = calculate_simple_returns(df)
    df = calculate_log_returns(df)
    df = calculate_cumulative_returns(df)

    np.testing.assert_allclose(df["Returns"].iloc[1:], [0.10, -0.10])
    np.testing.assert_allclose(df["Log Returns"].iloc[1:], [0.0953102, -0.1053605], atol=1e-7)
    assert np.isclose(df["Cumulative Simple Returns"].iloc[-1], -0.01)
    assert np.isclose(df["Cumulative Log Returns"].iloc[-1], -0.01)
    assert np.isclose(df["Returns"].sum(), 0.0)

def test_case_2():
    df = make_df([100, 110, 121])
    df = calculate_simple_returns(df)
    df = calculate_log_returns(df)
    df = calculate_cumulative_returns(df)

    np.testing.assert_allclose(df["Returns"].iloc[1:], [0.10, 0.10])
    np.testing.assert_allclose(df["Log Returns"].iloc[1:], [0.0953102, 0.0953102], atol=1e-7)
    assert np.isclose(df["Cumulative Simple Returns"].iloc[-1], 0.21, atol=1e-7)
    assert np.isclose(df["Cumulative Log Returns"].iloc[-1], 0.21)
    assert np.isclose(df["Returns"].sum(), 0.20)

def test_case_3():
    df = make_df([100, 200, 100])
    df = calculate_simple_returns(df)
    df = calculate_log_returns(df)
    df = calculate_cumulative_returns(df)

    np.testing.assert_allclose(df["Returns"].iloc[1:], [1.00, -0.50])
    np.testing.assert_allclose(df["Log Returns"].iloc[1:], [0.6931472, -0.6931472], atol=1e-7)
    assert np.isclose(df["Cumulative Simple Returns"].iloc[-1], 0.0)
    assert np.isclose(df["Cumulative Log Returns"].iloc[-1], 0.0)
    assert np.isclose(df["Returns"].sum(), 0.50)
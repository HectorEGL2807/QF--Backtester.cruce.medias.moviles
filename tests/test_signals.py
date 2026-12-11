import numpy as np
import pandas as pd
from conftest import make_df
from signals import calculate_moving_average, calculate_state, detect_crossovers
from analysis import crossover_durations

prices = [10, 11, 12, 11, 9, 8, 11, 13]

def test_MA():
    df = make_df(prices)
    df = calculate_moving_average(df, short_window=2, long_window=3)

    np.testing.assert_allclose(df["Short Moving Average"],
        [np.nan, 10.5, 11.5, 11.5, 10.0, 8.5, 9.5, 12.0])
    np.testing.assert_allclose(df["Long Moving Average"],
        [np.nan, np.nan, 11, 34/3, 32/3, 28/3, 28/3, 32/3])

def test_state():
    df = make_df(prices)
    df = calculate_state(calculate_moving_average(df, 2, 3))

    np.testing.assert_allclose(df["State"],
        [np.nan, np.nan, 1, 1, -1, -1, 1, 1])

def test_crossover():
    df = make_df(prices)
    df = calculate_state(calculate_moving_average(df, 2, 3))

    df = detect_crossovers(df)

    np.testing.assert_allclose(df["Crossover"],
        [0, 0, 0, 0, -1, 0, 1, 0])

def test_crossovers_alternate():
    rng = np.random.default_rng(0)
    prices = 100 * np.exp(np.cumsum(rng.normal(0, 0.02, 600)))
    df = make_df(prices)
    df = detect_crossovers(calculate_state(calculate_moving_average(df)))

    crossovers = df["Crossover"][df["Crossover"] != 0].to_numpy()

    assert len(crossovers) >= 5                      
    assert (crossovers[1:] == -crossovers[:-1]).all()

def test_crossover_durations():
    df = pd.DataFrame({"Crossover": [0, 0, 1, 0, 0, 0, -1, 0, 1, 0, 0]})
    result = crossover_durations(df)

    assert result["Duration"].tolist() == [4, 2]
    assert result["Type"].tolist() == [1, -1]
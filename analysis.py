import numpy as np
import pandas as pd
from config import WHIPSAW_DAYS

def crossover_durations(df):
    """Duración (en días de mercado) de cada tramo completo entre dos cruces."""
    values = df["Crossover"].to_numpy()
    positions = np.flatnonzero(values != 0)
    return pd.DataFrame({
        "Type": values[positions][:-1],
        "Duration": np.diff(positions),
    })

def summarize_durations(durations, whipsaw_days=WHIPSAW_DAYS):
    is_whipsaw = durations["Duration"] < whipsaw_days

    summary = durations.groupby("Type")["Duration"].describe()
    summary["Whipsaws"] = is_whipsaw.groupby(durations["Type"]).sum()
    summary["Whipsaw %"] = is_whipsaw.groupby(durations["Type"]).mean() * 100
    summary.index = summary.index.map({-1: "Bajista", 1: "Alcista"})

    total = durations["Duration"].describe()
    total["Whipsaws"] = is_whipsaw.sum()
    total["Whipsaw %"] = is_whipsaw.mean() * 100
    summary.loc["Total"] = total

    return summary

def show_crossover_context(df, date, days=2):
    pos = df.index.get_loc(date)
    cols = ["Adj Close", "Short Moving Average", "Long Moving Average", "State", "Crossover"]
    print(df.iloc[max(pos - days, 0): pos + days + 1][cols])
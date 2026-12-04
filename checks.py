import numpy as np

def verify_total_return(df, rtol=1e-9, atol=1e-12):
    total_a = df["Adj Close"].iloc[-1] / df["Adj Close"].iloc[0] - 1
    total_b = df["Cumulative Simple Returns"].iloc[-1]
    total_c = df["Cumulative Log Returns"].iloc[-1]
    total_d = df["Returns"].sum()

    match = bool(
        np.isclose(total_b, total_a, rtol=rtol, atol=atol)
        and np.isclose(total_c, total_a, rtol=rtol, atol=atol)
    )

    return {"A": total_a, "B": total_b, "C": total_c, "D": total_d,
            "match": match, "diff_d_a": total_d - total_a}
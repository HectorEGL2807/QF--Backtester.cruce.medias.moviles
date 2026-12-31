import numpy as np
import pandas as pd

TRADING_DAYS = 252


def calculate_total_return(returns):
    """Total compound return of a daily simple returns serie."""
    return (1 + returns).prod() - 1


def calculate_cagr(returns, periods_per_year=TRADING_DAYS):
    """Compound annual growth rate (CAGR). `returns` are the daily simple returns."""
    return (1 + returns).prod() ** (periods_per_year / len(returns)) - 1


def calculate_annualized_volatility(returns, periods_per_year=TRADING_DAYS):
    """Daily standard deviation (n-1) annualized with square root of 252."""
    return returns.std() * np.sqrt(periods_per_year)


def calculate_sharpe_ratio(returns, periods_per_year=TRADING_DAYS):
    """Annualized sharpe ratio with free risk rate = 0. Returns NaN if theres no volatility."""
    std = returns.std()
    if np.isnan(std) or std == 0:
        return np.nan
    return returns.mean() / std * np.sqrt(periods_per_year)


def calculate_max_drawdown(returns):
    """Worst drawdown since a previous maximum, counting the starting capital (1.0)."""
    equity = np.concatenate([[1.0], (1 + returns).cumprod().to_numpy()])
    peak = np.maximum.accumulate(equity)
    return (equity / peak - 1).min()


def build_performance_table(df, start=None):
    """Comparison table from `start`.

    Required columns: Strategy Return, Net Strategy Return, Buy and Hold Return,
    Position y Trades.
    """
    if start is None:
        start = df["State"].first_valid_index()
    window = df[df.index > start]

    series = {
        "Estrategia (bruta)": window["Strategy Return"],
        "Estrategia (neta)": window["Net Strategy Return"],
        "Comprar y mantener": window["Buy and Hold Return"],
    }
    time_in_market = {
        "Estrategia (bruta)": window["Position"].mean(),
        "Estrategia (neta)": window["Position"].mean(),
        "Comprar y mantener": 1.0,
    }
    trades = {
        "Estrategia (bruta)": window["Trades"].sum(),
        "Estrategia (neta)": window["Trades"].sum(),
        "Comprar y mantener": 1,
    }

    table = pd.DataFrame({
        name: {
            "Retorno total": calculate_total_return(r),
            "CAGR": calculate_cagr(r),
            "Volatilidad anualizada": calculate_annualized_volatility(r),
            "Sharpe": calculate_sharpe_ratio(r),
            "Máximo drawdown": calculate_max_drawdown(r),
            "% tiempo en el mercado": time_in_market[name],
            "Operaciones": trades[name],
        }
        for name, r in series.items()
    })
    return table


def format_performance_table(table):
    """Copy of the table with percentages, Sharpe & operations ready to print."""
    shown = table.astype(object)
    for row in ["Retorno total", "CAGR", "Volatilidad anualizada",
                "Máximo drawdown", "% tiempo en el mercado"]:
        shown.loc[row] = table.loc[row].map(lambda v: f"{v * 100:,.2f}%")
    shown.loc["Sharpe"] = table.loc["Sharpe"].map(lambda v: f"{v:.2f}")
    shown.loc["Operaciones"] = table.loc["Operaciones"].map(lambda v: f"{v:.0f}")
    return shown
import matplotlib.pyplot as plt
from config import BASE_DIR
import pathlib
import pandas as pd

def plot_returns(df, save=True, ticker_name=None):

    pathlib.Path(BASE_DIR / "figures").mkdir(parents=True, exist_ok=True)
    file_path = BASE_DIR / "figures" / f"{ticker_name}_returns_plot.png" if ticker_name else None
    plt.figure(figsize=(12, 6))
    equity_simple = 1 + df["Cumulative Simple Returns"]
    equity_log = 1 + df["Cumulative Log Returns"]

    plt.plot(df.index, equity_simple, label="Simple (compuesto)", color="blue", linewidth=3)
    plt.plot(df.index, equity_log, label="Logarítmico", color="orange", linestyle="--")
    plt.title('Stock Returns Over Time')
    plt.xlabel('Date')
    plt.ylabel('Returns')
    plt.yscale('log')
    plt.legend()
    plt.grid(True)

    if save and ticker_name:
        plt.savefig(file_path)

    plt.show()
    plt.close()

def plot_prices(df, save=True, ticker_name=None):

    pathlib.Path(BASE_DIR / "figures").mkdir(parents=True, exist_ok=True)
    file_path = BASE_DIR / "figures" / f"{ticker_name}_prices_plot.png" if ticker_name else None
    plt.figure(figsize=(12, 6))
    plt.plot(df.index, df["Adj Close"], label="Adjusted Price", color="blue", linewidth=3)
    plt.yscale('log')
    plt.plot(df.index, df["Short Moving Average"], label="Short Moving Average", color="orange", linestyle="--")
    plt.plot(df.index, df["Long Moving Average"], label="Long Moving Average", color="green", linestyle="--")
    plt.title('Stock Prices Over Time')
    plt.xlabel('Date')
    plt.ylabel('Price')
    plt.legend()
    plt.scatter(df.index[df["Crossover"] == 1], df["Long Moving Average"][df["Crossover"] == 1], color='green', label='Bullish Crossover', marker='^', s=100)
    plt.scatter(df.index[df["Crossover"] == -1], df["Long Moving Average"][df["Crossover"] == -1], color='red', label='Bearish Crossover', marker='v', s=100)
    plt.legend()
    plt.grid(True)

    if save and ticker_name:
        plt.savefig(file_path)

    plt.show()
    plt.close()

def plot_one_year(df, save=True, ticker_name=None):

    pathlib.Path(BASE_DIR / "figures").mkdir(parents=True, exist_ok=True)
    file_path = BASE_DIR / "figures" / f"{ticker_name}_one_year_plot.png" if ticker_name else None
    plt.figure(figsize=(12, 6))
    one_year_df = df.loc[df.index >= (df.index.max() - pd.DateOffset(years=1))]
    plt.plot(one_year_df.index, one_year_df["Adj Close"], label="Adjusted Price", color="blue", linewidth=3)
    plt.plot(one_year_df.index, one_year_df["Short Moving Average"], label="Short Moving Average", color="orange", linestyle="--")
    plt.plot(one_year_df.index, one_year_df["Long Moving Average"], label="Long Moving Average", color="green", linestyle="--")
    plt.scatter(one_year_df.index[one_year_df["Crossover"] == 1], one_year_df["Long Moving Average"][one_year_df["Crossover"] == 1], color='green', label='Bullish Crossover', marker='^', s=100)
    plt.scatter(one_year_df.index[one_year_df["Crossover"] == -1], one_year_df["Long Moving Average"][one_year_df["Crossover"] == -1], color='red', label='Bearish Crossover', marker='v', s=100)
    plt.title('Stock Prices Over the Last Year')
    plt.xlabel('Date')
    plt.ylabel('Price')
    plt.legend()
    plt.grid(True)

    if save and ticker_name:
        plt.savefig(file_path)

    plt.show()
    plt.close()

def plot_equity_curves(df, save=True, ticker_name=None, start=None):
    data = df.loc[start:] if start is not None else df

    strategy = data["Strategy Equity"] / data["Strategy Equity"].iloc[0]
    buy_hold = data["Buy and Hold Equity"] / data["Buy and Hold Equity"].iloc[0]

    pathlib.Path(BASE_DIR / "figures").mkdir(parents=True, exist_ok=True)
    file_path = BASE_DIR / "figures" / f"{ticker_name}_equity_curves_plot.png" if ticker_name else None
    plt.figure(figsize=(12, 6))
    plt.plot(data.index, strategy, label="Strategy Equity", color="green", linewidth=3)
    plt.plot(data.index, buy_hold, label="Buy and Hold Equity", color="red", linestyle="--")
    plt.title('Equity Curve Over Time')
    plt.yscale('log')
    plt.xlabel('Date')
    plt.ylabel('Equity Value')
    plt.legend()
    plt.grid(True)

    if save and ticker_name:
        plt.savefig(file_path)

    plt.show()
    plt.close()

def plot_worst_drawdown(df, save=True, ticker_name=None):
    equity = df["Strategy Equity"]
    peak = equity.cummax()
    drawdown = (equity - peak) / peak

    worst_drawdown_end = drawdown.idxmin()
    worst_drawdown_start = equity.loc[:worst_drawdown_end].idxmax()

    plt.figure(figsize=(12, 6))
    plt.plot(equity.index, equity, label="Strategy Equity", color="blue", linewidth=3)
    plt.fill_between(drawdown.index, equity.min(), equity.max(), where=(drawdown < 0), color='red', alpha=0.3, label='Drawdown')
    plt.axvline(worst_drawdown_start, color='orange', linestyle='--', label='Worst Drawdown Start')
    plt.axvline(worst_drawdown_end, color='purple', linestyle='--', label='Worst Drawdown End')
    plt.title('Worst Drawdown Period')
    plt.xlabel('Date')
    plt.ylabel('Equity Value')
    plt.legend()
    plt.grid(True)

    pathlib.Path(BASE_DIR / "figures").mkdir(parents=True, exist_ok=True)
    file_path = BASE_DIR / "figures" / f"{ticker_name}_worst_drawdown_plot.png" if ticker_name else None
    if save and ticker_name:
        plt.savefig(file_path)

    plt.show()
    plt.close()
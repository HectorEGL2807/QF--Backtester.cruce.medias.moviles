from config import SHORT_WINDOW, LONG_WINDOW
import numpy as np

def calculate_moving_average(df, short_window=SHORT_WINDOW, long_window=LONG_WINDOW):

    new_df = df.copy()

    new_df["Short Moving Average"] = df["Adj Close"].rolling(window=short_window).mean()
    new_df["Long Moving Average"] = df["Adj Close"].rolling(window=long_window).mean()

    return new_df

def calculate_state(df):
    new_df = df.copy()

    state = np.sign(new_df["Short Moving Average"] - new_df["Long Moving Average"])
    new_df["State"] = state.replace(0, np.nan).ffill()

    return new_df

def detect_crossovers(df):
    new_df = df.copy()
    diff = new_df["State"].diff()

    new_df["Crossover"] = (diff == 2).astype(int) - (diff == -2).astype(int)

    return new_df
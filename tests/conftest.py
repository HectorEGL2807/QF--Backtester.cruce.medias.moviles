import pandas as pd

prices = [10, 11, 12, 11, 9, 8, 11, 13]

def make_df(adj_close, dates=None):

    if dates is None:
        dates = pd.date_range(start="2020-01-01", periods=len(adj_close), freq="D")
    
    df = pd.DataFrame({"Date": pd.to_datetime(dates), "Adj Close": adj_close})
    for col in ["Open", "High", "Low", "Close", "Volume"]:
        df[col] = 1.0
        
    return df
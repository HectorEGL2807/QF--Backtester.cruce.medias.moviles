from config import COST_PER_TRADE

def calculate_position(df):
    """Operates at the close of the day, without any cost of transaction. No benefit when the strategy is out."""
    new_df = df.copy()

    new_df["Target Position"] = (new_df["State"] == 1).astype(int)
    new_df["Position"] = new_df["Target Position"].shift(1).fillna(0).astype(int)

    return new_df

def calculate_strategy_returns(df):
    new_df = df.copy()
    start = df["State"].first_valid_index()

    new_df["Strategy Return"] = new_df["Position"] * new_df["Returns"]
    new_df["Buy and Hold Return"] = new_df["Returns"].where(new_df.index > start, 0)
    
    new_df["Strategy Equity"] = (1 + new_df["Strategy Return"]).cumprod()
    new_df["Buy and Hold Equity"] = (1 + new_df["Buy and Hold Return"]).cumprod()

    return new_df

def calculate_net_returns(df, cost_per_trade=COST_PER_TRADE):
    new_df = df.copy()

    trades = new_df["Position"].diff().abs().fillna(0)
    new_df["Trades"] = trades
    new_df["Net Strategy Return"] = new_df["Strategy Return"] - trades * cost_per_trade
    new_df["Net Strategy Equity"] = (1 + new_df["Net Strategy Return"]).cumprod()

    return new_df
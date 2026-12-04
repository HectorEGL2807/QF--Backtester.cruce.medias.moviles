import pandas as pd
from data_loader import valid_csv_data, clean_csv_data

def make_df(dates, adj_close):
    df = pd.DataFrame({"Date": pd.to_datetime(dates), "Adj Close": adj_close})
    for col in ["Open", "High", "Low", "Close", "Volume"]:
        df[col] = 1.0
    return df

def test_valid_data():
    df = make_df(["2020-01-02", "2020-01-03"], [100.0, 101.0])
    assert valid_csv_data(df) is True

def test_duplicates_are_fixed_by_cleaning():
    df = make_df(["2020-01-02", "2020-01-02", "2020-01-03"], [100.0, 100.0, 101.0])
    assert valid_csv_data(df) is False
    cleaned = clean_csv_data(df)
    assert valid_csv_data(cleaned) is True
    assert list(cleaned.columns) == list(df.columns)

def test_unordered_dates_are_fixed_by_cleaning():
    df = make_df(["2020-01-03", "2020-01-02"], [101.0, 100.0])
    assert valid_csv_data(df) is False
    cleaned = clean_csv_data(df)
    assert valid_csv_data(cleaned) is True
    assert list(cleaned.columns) == list(df.columns)

def test_non_positive_adj_close_not_fixed_by_cleaning():
    df = make_df(["2020-01-02", "2020-01-03"], [100.0, -101.0])
    assert valid_csv_data(df) is False
    cleaned = clean_csv_data(df)
    assert valid_csv_data(cleaned) is False
    assert list(cleaned.columns) == list(df.columns)

def test_missing_columns():
    df = make_df(["2020-01-02", "2020-01-03"], [100.0, 101.0])
    df = df.drop(columns=["Open"])
    assert valid_csv_data(df) is False

def test_non_numeric_adj_close():
    df = make_df(["2020-01-02", "2020-01-03"], [100.0, 101.0])
    df["Adj Close"] = df["Adj Close"].astype(str)
    assert valid_csv_data(df) is False
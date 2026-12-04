import numpy as np

def calculate_simple_returns(df):
    """
    Calcula los retornos simples a partir de un DataFrame de precios de algun ticker.
    Args:
        df (pd.DataFrame): DataFrame que contiene los precios de cierre ajustados del ticker.
    """

    df["Returns"] = df["Adj Close"].pct_change()

    return df

def calculate_log_returns(df):
    """
    Calcula los retornos logarítmicos a partir de un DataFrame de precios de algun ticker.
    Args:
        df (pd.DataFrame): DataFrame que contiene los precios de cierre ajustados del ticker.
    """

    df["Log Returns"] = np.log(df["Adj Close"]).diff()

    return df

def calculate_cumulative_returns(df):
    """
    Calcula los retornos totales a partir de un DataFrame de precios de algun ticker.
    Args:
        df (pd.DataFrame): DataFrame que contiene los precios de cierre ajustados del ticker.
    """
    df["Cumulative Simple Returns"] = (1 + df["Returns"]).cumprod() - 1
    df["Cumulative Log Returns"] = np.exp(df["Log Returns"].cumsum()) - 1

    return df
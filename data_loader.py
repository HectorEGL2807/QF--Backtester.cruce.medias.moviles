import pandas as pd
from config import DATA_DIR

def load_csv_data(ticker_name):
    """
    Carga los datos de un archivo CSV para un ticker en especifico utilizando un nombre de archivo basado en el ticker.
    Args:
        ticker_name (str): Nombre del ticker para el cual se desea cargar los datos."""

    ticker_file_path = DATA_DIR / 'clean' / f"{ticker_name}_data_processed.csv"

    try:
        data = pd.read_csv(ticker_file_path, parse_dates=["Date"])
    except FileNotFoundError:
        print(f"Archivo no encontrado: {ticker_file_path}")
        return None

    if not valid_csv_data(data):
        data = clean_csv_data(data)
        if not valid_csv_data(data):
            print("❌ Los datos del archivo CSV no son válidos después de la limpieza.")
            return None

    return data.set_index("Date")


def valid_csv_data(df):
    """
    Valida los datos cargados desde un archivo CSV.
    Args:
        df (pd.DataFrame): DataFrame que contiene los datos cargados desde el archivo CSV.
    Returns:
        bool: True si los datos son válidos, False en caso contrario.
    """
    if df is None:
        return False

    if df.empty:
        print("❌ El DataFrame está vacío.")
        return False

    if pd.api.types.is_numeric_dtype(df["Adj Close"]) == False:
        print("❌ La columna 'Adj Close' no es de tipo numérico.")
        return False

    expected_columns = ['Date', 'Adj Close', 'Open', 'High', 'Low', 'Close', 'Volume']
    for column in expected_columns:
        if column not in df.columns:
            print(f"❕ Columna faltante: {column}")
            return False

    if df.isnull().values.any():
        print("❌ El DataFrame contiene valores nulos.")
        return False

    n = df["Date"].duplicated().sum()

    if n > 0:
        print(f"❕ El DataFrame contiene {n} filas duplicadas.")
        return False

    if (df["Adj Close"] <= 0).any():
        print("❕ La columna 'Adj Close' contiene valores no positivos.")
        return False

    if not df["Date"].is_monotonic_increasing:
        print("❕ La columna 'Date' no está ordenada de manera ascendente.")
        return False

    return True

def clean_csv_data(df):
    """
    Limpia los datos cargados desde un archivo CSV.
    Args:
        df (pd.DataFrame): DataFrame que contiene los datos cargados desde el archivo CSV.
    Returns:
        pd.DataFrame: DataFrame limpio.
    """
    df = df.drop_duplicates(subset="Date")
    df = df.sort_values(by="Date")
    return df.reset_index(drop=True)
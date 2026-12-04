from data_loader import load_csv_data
from returns import calculate_simple_returns, calculate_log_returns, calculate_cumulative_returns
from utils import fmt_pct
from checks import verify_total_return

def main():
    ticker_name = input("Ingrese el nombre del ticker: ").upper()

    df = load_csv_data(ticker_name)

    if df is None:
        return
    else:
        print("✅ Archivo CSV cargado y validado correctamente.")
        print(f"📊 Datos cargados para el ticker: {ticker_name}")
        print(f"📊 Rango de fechas: {df.index.min().date()} - {df.index.max().date()}")
        print(f"📊 Número de dias: {len(df)}")

        print(df.head())

        df = calculate_simple_returns(df)
        df = calculate_log_returns(df)
        df[["Returns", "Log Returns"]] = df[["Returns", "Log Returns"]].fillna(0)
        df = calculate_cumulative_returns(df)

        max_return = df['Returns'].idxmax()
        min_return = df['Returns'].idxmin()

        print(f"Mejor día: {max_return.date()} ({fmt_pct(df.loc[max_return, 'Returns'])})")
        print(f"Peor día: {min_return.date()} ({fmt_pct(df.loc[min_return, 'Returns'])})")
        result = verify_total_return(df)
        status = "✅" if result["match"] else "❌"
        print(f"{status} A = B = C: {fmt_pct(result['A'])}")
        print(f"📊 Suma de retornos simples (D): {fmt_pct(result['D'])}")
        print(f"📊 D - A: {result['diff_d_a'] * 100:,.2f} puntos porcentuales")

if __name__ == "__main__":
    main()
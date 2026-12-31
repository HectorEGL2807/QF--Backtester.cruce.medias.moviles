from data_loader import load_csv_data
from returns import calculate_simple_returns, calculate_log_returns, calculate_cumulative_returns
from utils import fmt_pct
from checks import verify_total_return
from signals import calculate_moving_average, calculate_state, detect_crossovers
from plots import plot_returns, plot_prices, plot_one_year, plot_equity_curves, plot_worst_drawdown
from analysis import crossover_durations, summarize_durations
from backtest import calculate_position, calculate_strategy_returns, calculate_net_returns
from metrics import build_performance_table, format_performance_table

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

        df = calculate_moving_average(df)
        df = calculate_state(df)
        df = detect_crossovers(df)
        df = calculate_position(df)
        df = calculate_strategy_returns(df)
        df = calculate_net_returns(df)

        durations = crossover_durations(df)
        summary = summarize_durations(durations)
        table = build_performance_table(df)
        print(summary.round(2))

        print("🟢Retornos acumulados de la estrategia: ", fmt_pct(df["Strategy Equity"].iloc[-1] - 1))
        print("🟢Retornos acumulados de Buy and Hold: ", fmt_pct(df["Buy and Hold Equity"].iloc[-1] - 1))
        print("🟢Retorno neto de la estrategia(Con costos de operacion): ", fmt_pct(df["Net Strategy Equity"].iloc[-1] - 1))
        print("% de dias con posición activa: ", fmt_pct(df["Position"].mean()))
        print("Cambios de posición: ", df["Position"].diff().abs().sum())
        print("Estrategia en mejor dia: ", df.loc[df["Returns"].idxmax(), "Position"])
        print("Estrategia en peor dia: ", df.loc[df["Returns"].idxmin(), "Position"])
        print(format_performance_table(table))

        

        #plot_returns(df, save=True, ticker_name=ticker_name)
        #plot_prices(df, save=True, ticker_name=ticker_name)        
        #plot_one_year(df, save=True, ticker_name=ticker_name)
        plot_worst_drawdown(df, save=True, ticker_name=ticker_name)


        plot_equity_curves(df, save=True, ticker_name=ticker_name, start=df["State"].first_valid_index())

if __name__ == "__main__":
    main()
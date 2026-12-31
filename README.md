# Backtester de cruce de medias móviles

Segundo proyecto de una serie de proyectos de *Quantitative Finance*. Es un backtester para una estrategia clásica de seguimiento de tendencia: **cruce de medias móviles**. El objetivo de este proyecto no es encontrar una estrategia rentable, sino construir una herramienta honesta que la evalúe, que reconozca sus propios sesgos y que sirva de base para los proyectos siguientes.

> **Estado:** fases 1 a 4 terminadas (retornos, medias móviles y cruces, posición y ejecución, costos y métricas). La fase 5 (sensibilidad a los parámetros, separación de datos de desarrollo y prueba, y otros activos) está pendiente, por lo que **los resultados de abajo son de un solo activo y un solo periodo, y no permiten generalizar**.

## La estrategia

- **Media móvil simple (SMA):** promedio de los últimos *N* precios de cierre ajustado, incluyendo el día actual.
- Se usan dos medias: una **rápida** (20 días) y una **lenta** (50 días).
- **Cruce alcista:** la rápida pasa de estar por debajo de la lenta a estar por encima. **Cruce bajista:** el caso contrario.
- **Regla de inversión (solo compra, *long-only*):** se invierte cuando la rápida está por encima de la lenta; en caso contrario se está fuera del mercado.

## Qué hace

1. **Carga y valida** los datos (columnas, tipos, nulos, fechas duplicadas o desordenadas, precios no positivos). Si hay duplicados o desorden, los corrige **en memoria** sin modificar el archivo original.
2. **Calcula retornos** simples y logarítmicos, y verifica que el retorno total salga igual de tres formas distintas.
3. **Calcula las medias móviles**, el estado de tendencia y detecta los cruces. Mide la duración de las tendencias y cuántos cruces son *whipsaws* (se revierten en menos de 10 días de mercado).
4. **Convierte el estado en posición con un desfase de un día** y calcula el retorno diario de la estrategia y su curva de capital.
5. **Descuenta costos de transacción** y calcula métricas (retorno total, CAGR, volatilidad, Sharpe, máximo *drawdown*, tiempo en el mercado) para la estrategia y para comprar y mantener.
6. **Genera gráficas** de precio con medias y cruces, y de curvas de capital.

## Supuestos y decisiones de diseño

- **Sin *look-ahead bias*:** la señal se conoce al cierre del día *t* y la posición cambia el día *t + 1*. La posición del día es la posición objetivo del día anterior.
- **Operación al precio de cierre**, sin deslizamiento (*slippage*) ni diferencial entre compra y venta, más allá del costo fijo.
- **Costo de 0.1% por operación**, parámetro `COST_PER_TRADE` en `config.py`. Se carga el día en que empieza la nueva posición.
- **El efectivo no rinde nada** cuando la estrategia está fuera del mercado.
- **Tasa libre de riesgo = 0** en el Sharpe. Con tasas de interés positivas, el Sharpe de todas las columnas sería menor.
- **Comparación justa:** las métricas y las curvas se miden desde el primer día con estado de tendencia (≈ febrero de 2012), el mismo punto de partida para la estrategia y para comprar y mantener.
- **Solo precios ajustados** (`Adj Close`), que incorporan splits y dividendos.
- Las medias no existen hasta tener la ventana completa: los primeros días no se rellenan ni se calculan con ventanas parciales.
- Si las dos medias valen exactamente lo mismo, la tendencia se mantiene en el estado del día anterior.
- El backtester **no escribe en la carpeta de datos**: solo consume el archivo que produce el pipeline.

## Datos de entrada

Un CSV por ticker en `data/clean/<TICKER>_data_processed.csv`, generado por el [pipeline de datos](#https://github.com/HectorEGL2807/QF--Pipeline.de.datos.historicos) (proyecto 1), con las columnas:

`Date, Adj Close, Close, High, Low, Open, Volume`

La carpeta `data/` no se versiona.

## Estructura

```
├── main.py            # flujo completo
├── config.py          # rutas y parámetros (ventanas, umbral de whipsaw, costo por operación)
├── data_loader.py     # carga, validación y limpieza del CSV
├── returns.py         # retornos simples, logarítmicos y acumulados
├── checks.py          # verificación del retorno total (A = B = C)
├── signals.py         # medias móviles, estado y cruces
├── analysis.py        # duración de tendencias y whipsaws
├── backtest.py        # posición, retornos de la estrategia y costos
├── metrics.py         # CAGR, volatilidad, Sharpe, drawdown y tabla comparativa
├── plots.py           # gráficas (se guardan en figures/)
├── utils.py           # formato de porcentajes
├── tests/             # pruebas con pytest
└── environment.yml    # entorno de conda
```

## Cómo correrlo

```bash
conda env create -f environment.yml
conda activate quant
python main.py          # pide el ticker
python -m pytest -v     # corre las pruebas
```

## Resultados con AAPL (datos del 2011-12-02 al 2026-11-25)

**Retornos y cruces** (periodo completo de datos)

| Concepto | Valor |
|---|---|
| Retorno total (A = B = C) | 2,952.99% |
| Suma de retornos simples diarios (D) | 401.49% |
| Mejor día / peor día | 2025-04-09 (+15.33%) / 2020-03-16 (−12.86%) |
| Cruces de medias 20 / 50 | 88 (44 alcistas y 44 bajistas) |

**Duración de las tendencias** (días de mercado; whipsaw = menos de 10 días)

| Tipo | Tramos | Media | Mediana | Mín. | Máx. | Whipsaws |
|---|---|---|---|---|---|---|
| Bajista | 44 | 30.2 | 24.5 | 1 | 144 | 11 (25.0%) |
| Alcista | 43 | 53.0 | 42.0 | 2 | 172 | 6 (14.0%) |
| Total | 87 | 41.5 | 32.0 | 1 | 172 | 17 (19.5%) |

**Estrategia contra comprar y mantener** (desde el primer día con estado, costo de 0.1% por operación)

| Métrica | Estrategia (bruta) | Estrategia (neta) | Comprar y mantener |
|---|---|---|---|
| Retorno total | 563.88% | 507.38% | 2,235.32% |
| CAGR | 13.69% | 13.01% | 23.81% |
| Volatilidad anualizada | 19.76% | 19.76% | 28.28% |
| Sharpe (tasa libre de riesgo 0) | 0.75 | 0.72 | 0.90 |
| Máximo drawdown | −29.09% | −29.80% | −43.80% |
| % del tiempo en el mercado | 64.25% | 64.25% | 100% |
| Operaciones | 89 | 89 | 1 |

![AAPL: curvas de capital de la estrategia y de comprar y mantener](docs/AAPL_equity_curves_plot.png)

**Lectura**

- **En retorno, la estrategia pierde por mucho** contra comprar y mantener: 13.0% anual neto contra 23.8%.
- **A cambio reduce el riesgo:** volatilidad cerca de 30% menor y una peor caída unos 15 puntos más suave. Pero buena parte de esa reducción se explica por estar invertida solo el 64% del tiempo, y el Sharpe sigue siendo menor (0.72 contra 0.90).
- **Los costos no son el problema principal.** Las 89 operaciones cuestan unos 56 puntos de retorno total (de 564% a 507%); la diferencia con comprar y mantener se debe sobre todo a las subidas que la estrategia no captura.
- Casi 1 de cada 5 cambios de tendencia (19.5%) se revierte en menos de dos semanas: son las señales falsas típicas de esta estrategia.
- El mejor día de la muestra (2025-04-09) ocurrió con la estrategia fuera del mercado.

## Pruebas

Las pruebas usan datos inventados que se pueden resolver a mano, no precios reales. Cubren retornos y su verificación (incluido un caso que reproduce un error real ya corregido), validación y limpieza de datos, medias móviles, estado, cruces (con una propiedad de alternancia), duración de tendencias, posiciones, retorno de la estrategia (incluido un test que documenta cuánto inflaría el resultado el *look-ahead bias*), costos y métricas.

## Limitaciones

- **Un solo activo y un solo periodo.** AAPL tuvo un desempeño excepcional en estos años, y elegir un activo que ya se sabe que subió es una forma de sesgo de supervivencia. Cualquier estrategia que no esté siempre invertida sale en desventaja.
- **La muestra empieza en 2011** y no incluye crisis largas como 2000–2002 o 2008, donde las estrategias de tendencia suelen justificar su existencia.
- **Ventanas 20 / 50 fijas y sin justificación formal.** No se optimizaron (lo que evita sobreajuste), pero tampoco se sabe qué tan sensibles son los resultados.
- Costos simplificados, efectivo sin rendimiento y tasa libre de riesgo en 0 (ver supuestos).
- Todavía no hay separación entre datos de desarrollo y de prueba.

## Siguientes pasos (fase 5)

1. **Sensibilidad a las ventanas:** una cuadrícula de combinaciones y de costos, buscando zonas estables en vez del mejor punto.
2. **Separación cronológica 70 / 30:** elegir parámetros con el primer 70% de los datos y evaluar una sola vez en el 30% restante.
3. **Otros activos:** un índice amplio, una acción volátil, una acción con mal desempeño y activos de otras clases, definidos antes de ver los resultados.
4. **Historial más largo** para incluir crisis.
5. **Conclusión escrita** sobre qué muestra y qué no el estudio.

## Lecturas

- Brock, Lakonishok y LeBaron (1992), *Simple Technical Trading Rules and the Stochastic Properties of Stock Returns*, Journal of Finance.
- Moskowitz, Ooi y Pedersen (2012), *Time Series Momentum*, Journal of Financial Economics.
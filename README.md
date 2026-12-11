# Backtester de cruce de medias móviles

Segundo proyecto de una serie de proyectos de *Quantitative Finance*. Es un backtester para una estrategia clásica de seguimiento de tendencia: **cruce de medias móviles**. El objetivo no es encontrar una estrategia rentable, sino construir una herramienta honesta que la evalúe y que sirva de base para los proyectos siguientes.

> **Estado:** fases 1 y 2 terminadas (retornos, medias móviles, cruces y estadísticas de tendencias). La fase 3 (posiciones, ejecución y retorno de la estrategia) está en desarrollo, por lo que **este repositorio todavía no reporta resultados de la estrategia**.

## La estrategia

- **Media móvil simple (SMA):** promedio de los últimos *N* precios de cierre ajustado, incluyendo el día actual.
- Se usan dos medias: una **rápida** (20 días) y una **lenta** (50 días).
- **Cruce alcista:** la rápida pasa de estar por debajo de la lenta a estar por encima.
- **Cruce bajista:** la rápida pasa de estar por encima de la lenta a estar por debajo.

## Qué hace hasta ahora

1. **Carga y valida** los datos (columnas, tipos, nulos, fechas duplicadas o desordenadas, precios no positivos). Si hay duplicados o desorden, los corrige **en memoria** sin modificar el archivo original.
2. **Calcula retornos** simples y logarítmicos, y sus acumulados.
3. **Verifica** que el retorno total calculado de tres formas distintas coincida: precio final / precio inicial (A), composición de retornos simples (B) y exponencial de la suma de retornos logarítmicos (C).
4. **Calcula las medias móviles**, el **estado** de tendencia (+1 / −1) y detecta los **cruces** (+1 alcista, −1 bajista).
5. **Mide la duración** de cada tendencia y cuántos cruces son *whipsaws* (señales que se revierten en menos de 10 días de mercado).
6. **Genera gráficas** de retornos acumulados y de precio con medias y cruces.

## Decisiones de diseño

- **Solo precios ajustados:** todos los cálculos usan `Adj Close`, que incorpora splits y dividendos.
- **Las medias no existen hasta tener la ventana completa:** los primeros 49 días de la media lenta son `NaN`. No se rellenan ni se calculan con ventanas parciales.
- **Un cruce solo cuenta si hay estado válido hoy y ayer**, lo que evita un cruce falso el primer día en que existe la media lenta.
- **Empate entre medias:** si las dos medias valen exactamente lo mismo, la tendencia se mantiene en el estado del día anterior.
- **El backtester no escribe en la carpeta de datos:** solo consume el archivo que produce el pipeline.

## Datos de entrada

El backtester espera un CSV por ticker en `data/clean/<TICKER>_data_processed.csv`, generado por el [pipeline de datos](https://github.com/HectorEGL2807/QF--Pipeline.de.datos.historicos) (proyecto 1), con las columnas:

`Date, Adj Close, Close, High, Low, Open, Volume`

La carpeta `data/` no se versiona.

## Estructura

```
├── main.py            # flujo completo
├── config.py          # rutas y parámetros (ventanas de las medias, umbral de whipsaw)
├── data_loader.py     # carga, validación y limpieza del CSV
├── returns.py         # retornos simples, logarítmicos y acumulados
├── checks.py          # verificación A = B = C del retorno total
├── signals.py         # medias móviles, estado y cruces
├── analysis.py        # duración de tendencias y whipsaws
├── plots.py           # gráficas (se guardan en figures/)
├── utils.py           # formato de porcentajes
├── tests/             # pruebas con pytest
└── environment.yml    # entorno de conda
```

## Cómo correrlo

```bash
conda env create -f environment.yml
conda activate quant
python main.py          # pide el ticker, por ejemplo AAPL
python -m pytest -v     # corre las pruebas
```

## Resultados con AAPL (2011-12-02 a 2026-11-25, 3,767 días)

**Retornos**

| Concepto | Valor |
|---|---|
| Retorno total (A = B = C) | 2,952.99% |
| Suma de retornos simples diarios (D) | 401.49% |
| Mejor día | 2025-04-09 (+15.33%) |
| Peor día | 2020-03-16 (−12.86%) |

La suma de retornos simples subestima por mucho el retorno real: sumar ignora la composición.

**Cruces de medias móviles (20 / 50):** 88 cruces, 44 alcistas y 44 bajistas.

**Duración de las tendencias** (días de mercado; whipsaw = menos de 10 días):

| Tipo | Tramos | Media | Mediana | Mín. | Máx. | Whipsaws |
|---|---|---|---|---|---|---|
| Bajista | 44 | 30.2 | 24.5 | 1 | 144 | 11 (25.0%) |
| Alcista | 43 | 53.0 | 42.0 | 2 | 172 | 6 (14.0%) |
| Total | 87 | 41.5 | 32.0 | 1 | 172 | 17 (19.5%) |

![AAPL: precio, medias móviles y cruces](docs/AAPL_prices_plot.png)

**Observaciones**

- Las tendencias alcistas duran más que las bajistas, y representan cerca del 63% del tiempo de los tramos completos.
- Casi 1 de cada 5 cambios de tendencia se revierte en menos de dos semanas: son las señales falsas típicas de esta estrategia.
- El mejor día de la muestra (2025-04-09) ocurrió con la media rápida por debajo de la lenta. Una estrategia que solo compre en tendencia alcista habría estado fuera del mercado ese día; esto se evaluará en la fase 3.

## Pruebas

Las pruebas usan datos inventados que se pueden resolver a mano, no precios reales. Cubren retornos, la verificación del retorno total (incluido un caso que reproduce un error real que ya se corrigió), validación y limpieza de datos, medias móviles, estado, cruces (con una propiedad de alternancia) y duraciones de tendencias.

## Limitaciones

- Un solo activo (AAPL) y un solo periodo, en el que la acción tuvo un desempeño excepcional. Elegir una acción que ya se sabe que subió es una forma de sesgo de supervivencia.
- Por ahora no hay posiciones, costos de transacción ni métricas de la estrategia.
- Todavía no hay separación entre datos de desarrollo y de prueba.

## Siguientes pasos

1. **Fase 3:** convertir el estado en posición y calcular el retorno de la estrategia. La posición del día *t* se decide con la información del cierre del día *t − 1* (desfase de un día) para evitar *look-ahead bias*.
2. **Fase 4:** costos de transacción y métricas (Sharpe, drawdown, retorno anualizado) frente a comprar y mantener.
3. **Fase 5:** sensibilidad a los parámetros, separación de datos de desarrollo y prueba, y pruebas con otros activos.
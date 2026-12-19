# Resultados de la Fase VIII

Se aceptaron en la biblioteca local 8/10 candidatos iniciales. Adquisición inicial de 57.17 s incluyendo generación y comprobación pública. Los tiempos son locales, incluyen pausas internas del motor y excluyen esperas de enfriamiento entre tareas, arranque, escritura del catálogo y corrección independiente.

## Versión 10.8.0

| Política | Funciones | Pruebas | Reúsos | Regresiones | Recuperadas | Entrada | Salida | Ahorro tokens | Revalidar (s) | Marginal (s) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| FRESH | 6/10 | 28/34 | 0 | 0 | 0 | 3560 | 670 | 0.0% | 0.00 | 75.52 |
| BLIND | 5/10 | 27/34 | 8 | 1 | 0 | 966 | 337 | 69.2% | 0.00 | 28.11 |
| STRICT | 6/10 | 28/34 | 5 | 0 | 0 | 1989 | 459 | 42.1% | 0.59 | 47.16 |
| CHECKED | 6/10 | 28/34 | 7 | 0 | 0 | 1300 | 356 | 60.9% | 0.94 | 34.24 |

## Contrato estable

| Política | Funciones | Pruebas | Reúsos | Regresiones | Recuperadas | Entrada | Salida | Ahorro tokens | Revalidar (s) | Marginal (s) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| FRESH | 3/5 | 21/23 | 0 | 0 | 0 | 1571 | 211 | 0.0% | 0.00 | 28.94 |
| BLIND | 3/5 | 21/23 | 5 | 0 | 0 | 0 | 0 | 100.0% | 0.00 | 0.00 |
| STRICT | 3/5 | 21/23 | 5 | 0 | 0 | 0 | 0 | 100.0% | 0.59 | 0.59 |
| CHECKED | 3/5 | 21/23 | 5 | 0 | 0 | 0 | 0 | 100.0% | 0.59 | 0.59 |

## Firma o documentación modificada

| Política | Funciones | Pruebas | Reúsos | Regresiones | Recuperadas | Entrada | Salida | Ahorro tokens | Revalidar (s) | Marginal (s) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| FRESH | 3/5 | 7/11 | 0 | 0 | 0 | 1989 | 459 | 0.0% | 0.00 | 46.58 |
| BLIND | 2/5 | 6/11 | 3 | 1 | 0 | 966 | 337 | 46.8% | 0.00 | 28.11 |
| STRICT | 3/5 | 7/11 | 0 | 0 | 0 | 1989 | 459 | 0.0% | 0.00 | 46.58 |
| CHECKED | 3/5 | 7/11 | 2 | 0 | 0 | 1300 | 356 | 32.4% | 0.35 | 33.65 |

## Amortización

Si se necesitaba resolver también la primera versión, ambas alternativas pagan esa inferencia. Si se adquirió solo para alimentar memoria, se carga el coste inicial completo. Proyección a lotes idénticos con el mismo coste y tasa de reuso, sin asumir calidad equivalente.

* BLIND suma 85.27 s con adquisición. Recuperaría el coste inicial en 2 lotes.
* STRICT suma 104.33 s con adquisición. Recuperaría el coste inicial en 3 lotes.
* CHECKED suma 91.41 s con adquisición. Recuperaría el coste inicial en 2 lotes.

## Evidencia por función

| Símbolo | Ejemplos 10.5 | Suite 10.5 | Revalidación pública | FRESH 10.8 | Reúso forzado 10.8 |
|---|---|---|---|---|---|
| tail | 2/2 | 6/6 | 2/2 | 6/6 | 6/6 |
| nth | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| all_equal | 4/4 | 6/7 | 4/4 | 6/7 | 6/7 |
| first_true | 3/3 | 4/4 | 3/3 | 4/4 | 4/4 |
| sliding_window | 2/2 | 2/3 | 2/2 | 2/3 | 2/3 |
| take | 2/2 | 4/4 | 2/2 | 4/4 | 4/4 |
| dotproduct | 1/1 | 1/1 | 1/2 | 1/1 | 0/1 |
| reshape | 2/3 | 0/3 | — | 1/4 | — |
| polynomial_eval | 2/3 | 0/1 | — | 0/1 | — |
| totient | 2/2 | 1/1 | 5/5 | 1/1 | 1/1 |

La suite 10.5 se ejecutó después de congelar decisiones. El guion indica que la política omitió esa prueba. El coste de revalidar solo incluye ejemplos ejecutados. El cálculo marginal imputa a cada política las mismas llamadas congeladas cuando corresponden. Las comparaciones de tiempo pueden verse afectadas por temperatura y orden.

* Máximo cpu_temp_peak_c de 98.0
* Máximo gpu_temp_peak_c de 80.0
* Máximo vram_peak_mib de 3354.0
* Máximo engine_rss_peak_mib de 17404.9

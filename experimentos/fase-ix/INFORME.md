# Fase IX · Resultados

27 propuestas locales distintas, incluidas 11 reparaciones. Se congelaron 48 decisiones emparejadas. Hubo 186 sondeos adicionales de adquisición y 175 de destino. Los grupos solo se comparan dentro de la misma versión.

Pasaron los 16 controles de referencia y máscara.

## Total

| Política | Funciones | Pruebas | Reúsos | Abstenciones | Pérdidas | Ganancias | Sondeos nuevos | Tokens destino | Ahorro destino | Tokens origen | Tokens totales |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| FRESH | 3/8 | 60/87 | 0 | 0 | 0 | 0 | 132/175 | 4091 | 0.0% | 0 | 4091 |
| BLIND | 3/8 | 60/87 | 4 | 0 | 0 | 0 | 128/175 | 2180 | 46.7% | 4055 | 6235 |
| DOC0 | 3/8 | 60/87 | 4 | 0 | 0 | 0 | 128/175 | 2180 | 46.7% | 4055 | 6235 |
| DIFF0 | 3/8 | 60/87 | 1 | 0 | 0 | 0 | 132/175 | 3677 | 10.1% | 4055 | 7732 |
| DOC | 3/8 | 65/87 | 4 | 0 | 0 | 0 | 132/175 | 2580 | 36.9% | 7404 | 9984 |
| DIFF | 3/8 | 60/87 | 1 | 0 | 0 | 0 | 132/175 | 3677 | 10.1% | 11101 | 14778 |

## boltons

| Política | Funciones | Pruebas | Reúsos | Abstenciones | Pérdidas | Ganancias | Sondeos nuevos | Tokens destino | Ahorro destino | Tokens origen | Tokens totales |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| FRESH | 3/4 | 3/4 | 0 | 0 | 0 | 0 | 60/79 | 1870 | 0.0% | 0 | 1870 |
| BLIND | 3/4 | 3/4 | 2 | 0 | 0 | 0 | 60/79 | 952 | 49.1% | 1745 | 2697 |
| DOC0 | 3/4 | 3/4 | 2 | 0 | 0 | 0 | 60/79 | 952 | 49.1% | 1745 | 2697 |
| DIFF0 | 3/4 | 3/4 | 0 | 0 | 0 | 0 | 60/79 | 1870 | 0.0% | 1745 | 3615 |
| DOC | 3/4 | 3/4 | 2 | 0 | 0 | 0 | 60/79 | 952 | 49.1% | 3098 | 4050 |
| DIFF | 3/4 | 3/4 | 0 | 0 | 0 | 0 | 60/79 | 1870 | 0.0% | 5800 | 7670 |

## humanize

| Política | Funciones | Pruebas | Reúsos | Abstenciones | Pérdidas | Ganancias | Sondeos nuevos | Tokens destino | Ahorro destino | Tokens origen | Tokens totales |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| FRESH | 0/4 | 57/83 | 0 | 0 | 0 | 0 | 72/96 | 2221 | 0.0% | 0 | 2221 |
| BLIND | 0/4 | 57/83 | 2 | 0 | 0 | 0 | 68/96 | 1228 | 44.7% | 2310 | 3538 |
| DOC0 | 0/4 | 57/83 | 2 | 0 | 0 | 0 | 68/96 | 1228 | 44.7% | 2310 | 3538 |
| DIFF0 | 0/4 | 57/83 | 1 | 0 | 0 | 0 | 72/96 | 1807 | 18.6% | 2310 | 4117 |
| DOC | 0/4 | 62/83 | 2 | 0 | 0 | 0 | 72/96 | 1628 | 26.7% | 4306 | 5934 |
| DIFF | 0/4 | 57/83 | 1 | 0 | 0 | 0 | 72/96 | 1807 | 18.6% | 5301 | 7108 |

## Publicación y reparación en origen

| Política | Iniciales admitidos | Intentos de reparación | Pasan validación tras reparación | Mejoras de suite | Regresiones de suite | Admitidos finales | Admitidos que fallan la suite |
|---|---:|---:|---:|---:|---:|---:|---:|
| DOC | 4 | 4 | 1 | 0 | 0 | 5 | 4 |
| DIFF | 1 | 7 | 0 | 0 | 0 | 1 | 1 |

El mismo intento puede compartirse entre DOC y DIFF. La mejora compara la suite antes y después del parche aun si el validador lo rechaza. Las abstenciones puntúan cero. Los sondeos son casos anidados dentro de funciones, sin independencia estadística.

## Detalle de destino

| Función | FRESH | BLIND | DOC0 | DIFF0 | DOC | DIFF |
|---|---|---|---|---|---|---|
| strip_ansi | fresh 1/1 | reuse 1/1 | reuse 1/1 | fresh 1/1 | reuse 1/1 | fresh 1/1 |
| ordinal | fresh 13/18 | reuse 13/18 | reuse 13/18 | fresh 13/18 | reuse 13/18 | fresh 13/18 |
| is_uuid | fresh 1/1 | fresh 1/1 | fresh 1/1 | fresh 1/1 | fresh 1/1 | fresh 1/1 |
| intcomma | fresh 28/34 | fresh 28/34 | fresh 28/34 | fresh 28/34 | fresh 28/34 | fresh 28/34 |
| parse_int_list | fresh 0/1 | reuse 0/1 | reuse 0/1 | fresh 0/1 | reuse 0/1 | fresh 0/1 |
| apnumber | fresh 9/14 | reuse 9/14 | reuse 9/14 | reuse 9/14 | reuse 9/14 | reuse 9/14 |
| format_int_list | fresh 1/1 | fresh 1/1 | fresh 1/1 | fresh 1/1 | fresh 1/1 | fresh 1/1 |
| fractional | fresh 7/17 | fresh 7/17 | fresh 7/17 | fresh 7/17 | repair 12/17 | fresh 7/17 |

## Costes y amortización

| Política | Tokens de reparación en origen | Inferencia origen (s) | Validación origen (s) | Inferencia destino (s) | Validación destino (s) | Lotes para amortizar |
|---|---:|---:|---:|---:|---:|---:|
| FRESH | 0 | 0.00 | 0.00 | 88.57 | 0.00 | — |
| BLIND | 0 | 88.73 | 0.57 | 47.78 | 0.00 | 3 |
| DOC0 | 0 | 88.73 | 0.57 | 47.78 | 0.24 | 3 |
| DIFF0 | 0 | 88.73 | 1.09 | 79.84 | 0.07 | 10 |
| DOC | 3349 | 153.75 | 0.84 | 57.48 | 0.35 | 5 |
| DIFF | 7046 | 209.71 | 1.51 | 79.84 | 0.07 | 27 |

Proyección aritmética en tokens contra lotes FRESH idénticos, cargando toda la adquisición a la memoria. No ajusta por calidad. Se excluyen arranque, pausas térmicas, escritura, selección y corrector. Las validaciones incluyen arranque de los procesos aislados y, en DIFF, consultas de adquisición a la referencia. Las consultas al modelo y sus tiempos se imputan a cada política que las necesita.

## Motor

* cpu_temp_peak_c máximo de 97.0
* gpu_temp_peak_c máximo de 74.0
* engine_rss_peak_mib máximo de 17445.03515625
* vram_peak_mib máximo de 3332.0
* Llamadas con aumento del contador térmico de CPU 17
* Finalizaciones por límite de tokens 0

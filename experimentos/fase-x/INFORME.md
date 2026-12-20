# Resultados de la investigación dirigida

| Política | Recuperadas / 5 | Controles correctos / 3 | Pruebas / 54 | Entrada | Salida | Tokens | Inferencia (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| REUSE | 0 | 3 | 41 | 0 | 0 | 0 | 0.00 |
| RETRY | 0 | 3 | 28 | 3401 | 2020 | 5421 | 152.41 |
| PROP | 1 | 3 | 29 | 3942 | 1607 | 5549 | 140.99 |
| SEARCH | 2 | 2 | 26 | 5080 | 1745 | 6825 | 153.55 |
| ECON 1000 | 0 | 3 | 41 | 0 | 0 | 0 | 0.00 |
| ECON 5000 | 1 | 3 | 31 | 2246 | 435 | 2681 | 50.13 |
| ECON 10000 | 1 | 3 | 31 | 2246 | 435 | 2681 | 50.13 |

## Diagnósticos posteriores

Se conservan los costes de las llamadas descartadas. La protección restaura la memoria original al detectar sintaxis inválida o pérdida de una propiedad previamente superada. GUARD introduce la guarda compartida solo cuando existe y conserva la memoria en las demás funciones.

| Política | Recuperadas / 5 | Controles correctos / 3 | Pruebas / 54 | Entrada | Salida | Tokens | Inferencia (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| RETRY protegida | 0 | 3 | 41 | 3401 | 2020 | 5421 | 152.41 |
| PROP protegida | 1 | 3 | 42 | 3942 | 1607 | 5549 | 140.99 |
| SEARCH protegida | 2 | 3 | 43 | 5080 | 1745 | 6825 | 153.55 |
| GUARD | 0 | 3 | 47 | 0 | 0 | 0 | 0.00 |

## Pruebas por función

| Función | Reúso | Reintento | Propiedades | Investigación | Guarda | ECON 5000 |
|---|---:|---:|---:|---:|---:|---|
| all_equal | 6/7 | 6/7 | 6/7 | 6/7 | — | REUSE |
| apnumber | 9/14 | 9/14 | 9/14 | 9/14 | 12/14 | SEARCH |
| parse_int_list | 0/1 | 0/1 | 1/1 | 1/1 | — | SEARCH |
| tail (control) | 6/6 | 6/6 | 6/6 | 0/6 | — | REUSE |
| ordinal | 13/18 | 0/18 | 0/18 | 2/18 | 16/18 | SEARCH |
| sliding_window | 2/3 | 2/3 | 2/3 | 3/3 | — | REUSE |
| strip_ansi (control) | 1/1 | 1/1 | 1/1 | 1/1 | — | REUSE |
| first_true (control) | 4/4 | 4/4 | 4/4 | 4/4 | — | REUSE |

Los tokens son de llamadas marginales. Se excluyen adquisición histórica, carga, sondeos, recuperación y evaluación. Los tiempos de inferencia proceden de las respuestas congeladas. El coste en segundos de los sondeos y la extracción para ECON se desglosa en economia.csv. Los correctores cuentan métodos unittest o casos pytest según proyecto. Una función completa requiere que pase toda su suite. Una propuesta sin código compilable recibe cero pruebas aprobadas.

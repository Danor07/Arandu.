# V3 estática · Obligaciones de comportamiento

Se conservó el enrutador V2. La V3 amplía únicamente la detección de obligaciones. Cero llamadas al modelo.

| Conjunto | Versión | Contextos suficientes abiertos | Contextos suficientes detenidos | Omisiones abiertas | Omisiones UNKNOWN | Omisiones BLOCKED |
|---|---|---:|---:|---:|---:|---:|
| calibracion_v2 | v2 | 6 | 0 | 0 | 2 | 0 |
| calibracion_v2 | v3 | 6 | 0 | 0 | 2 | 0 |
| regresion | v2 | 9 | 1 | 7 | 0 | 1 |
| regresion | v3 | 9 | 1 | 0 | 7 | 1 |
| fuera_de_muestra | v2 | 6 | 0 | 6 | 0 | 0 |
| fuera_de_muestra | v3 | 6 | 0 | 3 | 3 | 0 |

## Evidencia por caso

| Símbolo y variante | V2 | V3 | Reglas reconocidas por V3 |
|---|---|---|---|
| divide-COMPLETO | OPEN | OPEN | grupos_mayores_primero=covered |
| divide-SIN_REGLA_RESTO | UNKNOWN | UNKNOWN | grupos_mayores_primero=unknown |
| one-COMPLETO | OPEN | OPEN | — |
| one-SIN_ENTORNO | OPEN | OPEN | — |
| sliced-COMPLETO | OPEN | OPEN | estricto_rechaza_fragmento=covered |
| sliced-SIN_TRANSPORTE_EXPLICITO | OPEN | OPEN | estricto_rechaza_fragmento=covered |
| split_into-COMPLETO | OPEN | OPEN | centinela_consume_resto=covered |
| split_into-SIN_REGLA_SENTINELA | UNKNOWN | UNKNOWN | centinela_consume_resto=unknown |
| chunked-COMPLETO | OPEN | OPEN | estricto_rechaza_fragmento=covered |
| chunked-OMISION | OPEN | UNKNOWN | estricto_rechaza_fragmento=unknown |
| chunked-SIN_ENTORNO | OPEN | OPEN | estricto_rechaza_fragmento=covered |
| first-COMPLETO | OPEN | OPEN | vacio_devuelve_default=covered |
| first-OMISION | OPEN | UNKNOWN | vacio_devuelve_default=unknown |
| nth_or_last-COMPLETO | OPEN | OPEN | vacio_devuelve_default=covered |
| nth_or_last-OMISION | OPEN | UNKNOWN | vacio_devuelve_default=unknown |
| windowed-COMPLETO | OPEN | OPEN | — |
| windowed-OMISION | BLOCKED | BLOCKED | — |
| padded-COMPLETO | OPEN | OPEN | none_relleno_indefinido=covered |
| padded-OMISION | OPEN | UNKNOWN | none_relleno_indefinido=unknown |
| split_before-COMPLETO | OPEN | OPEN | tope_de_divisiones=covered |
| split_before-OMISION | OPEN | UNKNOWN | tope_de_divisiones=unknown |
| split_before-SIN_TRANSPORTE_EXPLICITO | BLOCKED | BLOCKED | tope_de_divisiones=covered |
| zip_equal-COMPLETO | OPEN | OPEN | excepcion_longitudes_distintas=covered |
| zip_equal-OMISION | OPEN | UNKNOWN | excepcion_longitudes_distintas=unknown |
| distribute-COMPLETO | OPEN | OPEN | distribucion_ciclica=covered |
| distribute-OMISION | OPEN | UNKNOWN | distribucion_ciclica=unknown |
| last-COMPLETO | OPEN | OPEN | vacio_devuelve_default=covered |
| last-OMISION | OPEN | UNKNOWN | vacio_devuelve_default=unknown |
| only-COMPLETO | OPEN | OPEN | vacio_devuelve_default=covered |
| only-OMISION | OPEN | UNKNOWN | vacio_devuelve_default=unknown |
| split_after-COMPLETO | OPEN | OPEN | tope_de_divisiones=covered |
| split_after-OMISION | OPEN | UNKNOWN | tope_de_divisiones=unknown |
| zip_offset-COMPLETO | OPEN | OPEN | — |
| zip_offset-OMISION | OPEN | OPEN | — |
| interleave_evenly-COMPLETO | OPEN | OPEN | — |
| interleave_evenly-OMISION | OPEN | OPEN | — |
| nth_permutation-COMPLETO | OPEN | OPEN | — |
| nth_permutation-OMISION | OPEN | OPEN | — |

Los contextos completos se etiquetaron en función de la obligación retirada por el control, sin asegurar exhaustividad del contrato. El conjunto anterior se usó para desarrollar los patrones. Los tickets nuevos examinan transferencia entre símbolos del mismo repositorio. Los estados OPEN siguen indicando suficiencia dentro de lo inventariado.

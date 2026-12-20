# Fase X · Cuándo reutilizar

## A · Propuestas congeladas de Qwen

| Política | Aciertos confirmados / 18 | Reúsos | Reúsos fallidos | Regresiones | Investigación pendiente | Tokens conocidos | Verificación (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| FRESH | 9 | 0 | 0 | 0 | 0 | 8321 | 0.00 |
| REUSE | 8 | 12 | 6 | 1 | 0 | 3483 | 0.00 |
| VERIFY | 9 | 11 | 5 | 0 | 0 | 3836 | 1.19 |
| TRIAGE | 8 | 9 | 4 | 0 | 2 | 3836 | 1.19 |

VERIFY ahorró 53.9% de tokens marginales frente a FRESH. Evitó la regresión de dotproduct frente al reúso ciego. No hubo regresiones en ningún repositorio frente a FRESH. Se cumple el criterio retrospectivo. TRIAGE queda entre 8 y 10 aciertos, con coste de investigación desconocido. La adquisición se considera pagada. Los tiempos son históricos y el recuento de ejemplos puede incluir preparación.

### Reúsos fallidos tras verificar

- more · all_equal. También falló FRESH.
- more · sliding_window. También falló FRESH.
- humanize · apnumber. También falló FRESH.
- boltons · parse_int_list. También falló FRESH.
- humanize · ordinal. También falló FRESH.

De 11 parches distintos de IX, 0 pasaron de fallo a suite completa. Esto no estima la probabilidad para defectos inéditos.

## B · Cuerpos históricos en tres módulos nuevos de boltons

| Política | Reúso correcto | Reúso erróneo | Rechazo correcto | Rechazo innecesario | Validación (s) |
|---|---:|---:|---:|---:|---:|
| FIRMA | 9 | 4 | 4 | 0 | 0.00 |
| EJEMPLOS | 9 | 2 | 6 | 0 | 1.57 |
| MUTACION | 8 | 2 | 6 | 1 | 2.54 |

La firma sola dejó pasar cuatro incompatibilidades. Los ejemplos detectaron frange e isoparse. Las suites rechazaron también xfrange y daterange, aunque los ejemplos detectaban la mutación elegida en ambas. La mutación superviviente en ceil apartó una implementación que pasaba la suite. No se cumple la hipótesis de beneficio adicional. Una mutación por función solo examina una parte de su comportamiento. Los tiempos excluyen preparación y corrección, y se imputan únicamente las verificaciones que requería cada política.

## Límite de la decisión

Pedir investigación cuando falte evidencia sobre un requisito importante es una hipótesis para el siguiente piloto. No se observó qué habría resuelto investigar. En B tampoco hay propuestas FRESH. No se mezclan las dos muestras y las suites son un criterio acotado de corrección.

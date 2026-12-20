# Arandu XI · Matrices de incidencia

[Mapa interactivo](mapa.html) · [Matriz](matriz.csv) · [Pares y testigos](testigos.jsonl) · [Protocolo](../PROTOCOLO.md) · [Extensión](../EXTENSION.md)

**Decisión experimental.** Probar la matriz como ayuda para elegir la próxima comprobación. Exigir evidencia directa antes de autorizar el reemplazo de una función. Conservar el artefacto anterior si el candidato pierde cobertura.

## Qué se recuperó

Se conservaron 338 registros de seis evaluaciones de V a X en [historico.csv](historico.csv) y JSONL, con una matriz por fase. Hay prácticas, controles y políticas que comparten llamadas. Los tiempos designan medidas distintas según la fase. No se suman como ejecuciones independientes. La [matriz de X](propiedades-X.csv) normaliza el nombre de la función en cada expresión pública. De 63 observaciones, 59 tenían respuesta esperada. En las otras cuatro queda una incógnita. Las suites históricas se leen como etiquetas posteriores.

En X, apnumber y ordinal comparten dos fallos de conversión con infinitos. La guarda previa mejoró de 9/14 a 12/14 y de 13/18 a 16/18 respectivamente, sin completar ninguna suite. La coincidencia identifica un subproblema reparable y deja pendientes otros requisitos.

## Qué se midió de nuevo

Se eligieron por interfaz 33 de 54 funciones históricas elegibles y 25 de toolz. Se ejecutaron las implementaciones públicas de destino en aislamiento. No se atribuyen esos resultados a Qwen. De 754 celdas, 357 positivas, 285 negativas, 110 no aplicables y 2 inciertas. Hay 39 [conjuntos cerrados](grupos.csv) de propiedades positivas con al menos tres funciones de desarrollo. Pueden solaparse. Por ejemplo, grouper, sliding_window y triplewise comparten salidas anidadas por iterador y consumo parcial. Esto también aparece en tres funciones de toolz.

**Colisiones.** En 30 pares coincidían las trece celdas. Las dos primeras listas ya distinguían 21 pares por su salida concreta. El desafío separó otros 3 y las entradas suplementarias otros 4. Con [None, 1, 2], lstrip devolvió [1, 2] y rstrip conservó la lista. La abstracción pierde información incluso con la evidencia disponible. Los dos pares restantes, pairwise/windowed y unique_everseen/unique, siguen sin certificarse. Los pares comparten funciones y no representan ensayos independientes. Las diferencias se refieren a los adaptadores fijados.

## Predicción de familias completas

Se ocultó una familia por vez. La predicción externa excluye siete filas de desarrollo con nombres repetidos en toolz. Menor Brier es mejor. El promedio da igual peso a cada función. La exactitud balanceada se calcula por celda, con medio acierto en empate.

| lote | metodo | funciones | celdas | brier | balanceada |
|---|---|---|---|---|---|
| desarrollo | uniforme | 33 | 370 | 0.2500 | 0.5000 |
| desarrollo | frecuencia | 33 | 370 | 0.1645 | 0.7870 |
| desarrollo | texto | 33 | 370 | 0.1606 | 0.7668 |
| desarrollo | incidencia | 33 | 370 | 0.1772 | 0.7214 |
| desarrollo | combinado | 33 | 370 | 0.1598 | 0.7688 |
| externo | uniforme | 25 | 272 | 0.2500 | 0.5000 |
| externo | frecuencia | 25 | 272 | 0.1939 | 0.7264 |
| externo | texto | 25 | 272 | 0.1984 | 0.7127 |
| externo | incidencia | 25 | 272 | 0.1747 | 0.7613 |
| externo | combinado | 25 | 272 | 0.1783 | 0.7659 |

Diferencia de Brier entre incidencia y cada referencia. Percentiles de 2000 remuestreos por función. Un valor negativo favorece la matriz.

| lote | contra | delta | p025 | p975 |
|---|---|---|---|---|
| desarrollo | frecuencia | 0.0127 | -0.0057 | 0.0322 |
| desarrollo | texto | 0.0166 | -0.0048 | 0.0365 |
| externo | frecuencia | -0.0192 | -0.0384 | 0.0032 |
| externo | texto | -0.0237 | -0.0496 | 0.0001 |

Se cumple el criterio puntual de ampliación en toolz. Ambos intervalos externos incluyen cero y la dirección se invierte en desarrollo. En toolz, la mayor ventaja aparece al predecir consumo (0,1468 frente a 0,2063 por frecuencia). Para fronteras, la frecuencia gana (0,1482 frente a 0,1593). Análisis exploratorio con familias correlacionadas y una sola biblioteca externa. La forma de salida puede anticipar el consumo por construcción. Ver [desglose](metricas.csv) y [diferencias](diferencias.csv).

## Desafío posterior

[Predicciones congeladas](predicciones.jsonl), otras entradas con signos y extremos repetidos. Comparación limitada a las mismas celdas binarias en ambas baterías. Cambiaron 12 celdas, tres de signo. Las entradas con extremos iguales pueden hacer que first y last parezcan invariantes ante inversión. Solo un par se separó por cambio de signo del perfil. Los controles fijos de frontera se repiten. Esto mide sensibilidad y no aporta una segunda biblioteca independiente.

| bateria | metodo | celdas | brier |
|---|---|---|---|
| original | uniforme | 268 | 0.2500 |
| original | frecuencia | 268 | 0.1986 |
| original | texto | 268 | 0.2020 |
| original | incidencia | 268 | 0.1777 |
| original | combinado | 268 | 0.1816 |
| desafio | uniforme | 268 | 0.2500 |
| desafio | frecuencia | 268 | 0.2037 |
| desafio | texto | 268 | 0.2073 |
| desafio | incidencia | 268 | 0.1762 |
| desafio | combinado | 268 | 0.1835 |

## Qué revisar primero

Estimación retrospectiva de fallos entre versiones. Se ajustaron tasas en 37 cuerpos de VIII y se aplicaron a 17 de X con ocho fallos. La falta de ejemplos se considera falta de evidencia favorable. Se reparte el presupuesto entre empates. La columna final mide fallos esperados entre cuatro inspecciones, sin presumir reparaciones.

| metodo | brier | fallos_en_cuatro |
|---|---|---|
| global | 0.2950 | 1.8824 |
| firma_sola | 0.1929 | 4.0000 |
| ejemplos_solos | 0.1679 | 4.0000 |
| ambos | 0.1460 | 4.0000 |

La combinación mejora el error probabilístico pero empata con las reglas sencillas en las cuatro revisiones. xfrange y daterange superaron firma y ejemplos sin superar la suite. La probabilidad no constituye una autorización.

## Decisión retrospectiva en los ocho casos de X

La regla **incognitas** elige PROP con contraejemplos, SEARCH con observaciones sin criterio de aceptación y REUSE en el resto. **contraejemplos** omite la segunda condición. Se reutilizan respuestas archivadas, con costes marginales históricos y adquisición ya pagada. La tabla excluye corrección posterior, diseño manual y coste de construir la matriz. [Detalle por caso](replay.csv).

| regla | correctas | llamadas | tokens | inferencia_s | sondeo_s | busqueda_s |
|---|---|---|---|---|---|---|
| REUSE | 3 | 0 | 0 | 0 | 0 | 0 |
| RETRY | 3 | 8 | 5421 | 152.4078 | 0 | 0 |
| PROP | 4 | 8 | 5549 | 140.9939 | 0.4957 | 0 |
| SEARCH | 4 | 8 | 6825 | 153.5544 | 0.4957 | 0.0269 |
| contraejemplos | 4 | 3 | 2540 | 70.3196 | 0.4957 | 0 |
| incognitas | 5 | 4 | 3609 | 98.7721 | 0.4957 | 0.0038 |

La ventaja de 5/8 frente a 4/8 de investigar siempre depende de conservar tail. La diferencia frente a reparar solo ante contraejemplos depende de investigar sliding_window. Permanecen fallos en all_equal, apnumber y ordinal. En ordinal, PROP cae de 13/18 a 0/18. La política fue diseñada viendo estos casos. El ahorro calculado no estima el rendimiento futuro.

## Próximo contraste

Congelar la regla y comparar en funciones inéditas una prueba elegida por capacidad de separar candidatos frente a una prueba al azar y a investigar siempre. Igualar presupuesto, contar consultas y rechazos innecesarios, preservar la solución anterior ante regresiones públicas y reservar el corrector final para medir. Un testigo descubre una diferencia. Para aceptar una alternativa hace falta además saber qué resultado exige el contrato.

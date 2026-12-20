# Arandu XIII · Defectos y condiciones de aparición

**Conclusión.** Conviene conservar la información sobre cómo reproducir una incompatibilidad de una función conocida. Ante una función inédita no encontramos evidencia suficiente para dar prioridad a la matriz frente a la diversidad o el azar. Una prueba superada nunca certifica por sí sola que sea seguro reutilizar.

[Mapa interactivo](mapa.html) · [Matriz con recuentos](final/matriz.csv) · [Protocolos y reproducción](README.md)

## Qué se comparó

Los datos de XII aportan 79 comparaciones en 30 funciones. Hay 30 comparaciones entre versiones, 19 cambios explícitos de parámetros y 30 transformaciones de la entrada. Una diferencia indica que las llamadas dejaron de ser intercambiables en ese ejemplo. No implica necesariamente que una función tenga un defecto. La matriz de 79 filas por 17 condiciones de entrada conserva los recuentos con y sin cada condición. Cada fila usó 16 ejemplos públicos previos y 96 generados para ajustar el modelo. No se leyeron las suites ni las auditorías reservadas de XII.

En la prueba externa se usaron 16 programas de [QuixBugs](https://github.com/jkoppel/QuixBugs/tree/4257f44b0ff1181dedaedee6a447e133219fcebf), cada uno con una versión defectuosa y una corregida. La comparación se hizo con entradas propias. Antes de medir se congelaron los órdenes para todos los métodos. El corrector de referencia se contrastó con implementaciones independientes en las 3.328 llamadas de referencia del estudio principal. Los desacuerdos incluyen resultados incorrectos, excepciones y superar el límite de líneas. Una detección significa que se encontró al menos una discrepancia. No se reparó código.

## 1. ¿Cuándo se vuelve a manifestar un fallo?

En 42 filas se encontró al menos una diferencia durante el ajuste. Para predecir el desacuerdo en 128 entradas reservadas se comparó una tasa constante por fila con árboles de decisión de una y dos preguntas por ruta. Cada fila tiene el mismo peso. El error de Brier mide la distancia cuadrática entre la probabilidad asignada y el resultado binario. Más bajo es mejor.

| Grupo con señal previa | Filas | Frecuencia | Una pregunta | Dos preguntas |
|---|---:|---:|---:|---:|
| Consultas sobre listas | 10 | 0,1395 | 0,0827 | 0,0742 |
| Agrupación de listas | 20 | 0,1123 | 0,0201 | 0,0101 |
| Texto | 12 | 0,1753 | 0,0805 | 0,0747 |
| Total con señal | 42 | 0,1368 | 0,0523 | 0,0438 |
| Todas las filas | 79 | 0,0730 | 0,0280 | 0,0235 |

La reducción relativa respecto a frecuencia fue de aproximadamente 68 % en las 42 filas. Hubo 35 mejoras, cinco deterioros y dos empates. Solo dos filas con señal correspondían a cambios entre versiones sin intervención experimental. En ellas, dos preguntas empeoraron ligeramente frente a una (0,0725 frente a 0,0709). El conjunto está dominado por cambios simulados. Entre las 37 filas inicialmente sin señal, singularize difirió en dos entradas reservadas. No observar un fallo es evidencia limitada. [Errores individuales](final/prediccion.csv).

**Caso concreto.** Al comparar is_sorted ordinario con su variante estricta, la combinación de dos condiciones explicó las 14 discrepancias entre 128 entradas de reserva. La lista nunca disminuye y hay dos elementos iguales consecutivos. El perfil coincidió con las otras 114 observaciones de igualdad. Esta regla describe los datos del contraste y no es una prueba universal.

### Dos diagnósticos de XII

- **Selección.** all_unique e is_sorted estricto discreparon en dos de las 16 entradas originales, por ejemplo [2, 1]. La diferencia también apareció en 12 de las 64 generadas y 33 de las 128 reservadas. El banco inicial ya permitía descubrirla.
- **Cobertura.** En unwrap_text el cambio del separador era invisible en las 16 entradas originales. Hubo 11 diferencias en las 64 adicionales y 25 en las 128 de reserva. Con dos saltos entre las letras a y z y una tabulación final, una versión conservó los saltos entre párrafos y la otra los sustituyó por un espacio. La gramática incluyó saltos dobles deliberadamente a partir del diagnóstico de XII. Es reproducción dirigida.

## 2. ¿La experiencia se transfiere a otros programas?

Se midió detección con tope de tres pruebas por programa sobre un banco de 80 entradas por dominio. Se detuvo cada recorrido en el primer desacuerdo. AZAR es la esperanza exacta sobre muestreo sin reemplazo. La matriz prioriza entradas según su capacidad estimada para revelar diferencias ya observadas en otros programas. DIVERSA cubre pares de estados de las condiciones sin usar antecedentes. LARGA toma primero las entradas más largas. SIMPLE usa el mismo método de la matriz con solo una pregunta por ruta.

| Política | Listas / 12 | Texto / 4 | Total / 16 | Comprobaciones |
|---|---:|---:|---:|---:|
| AZAR | 10,14 | 3,07 | 13,21 | 26,23 |
| LARGA | 8 | 3 | 11 | 28 |
| DIVERSA | 10 | 3 | 13 | 34 |
| SIMPLE | 7 | 4 | 11 | 28 |
| MATRIZ | 9 | 4 | 13 | 25 |

**No se cumple el criterio principal de transferencia.** Con tres pruebas la matriz omitió lis, max_sublist_sum y kth. DIVERSA omitió max_sublist_sum, find_in_sorted e is_valid_parenthesization. Con cinco pruebas DIVERSA alcanzó 16 en este primer banco y MATRIZ siguió en 13. Al excluir la función y todas sus variantes en XII, el orden de la matriz halló 36 diferencias entre las 79 comparaciones, frente a 38 de DIVERSA y 31,59 esperadas al azar.

**Generar amplió la cobertura posible.** Las 16 entradas originales podían descubrir 14 programas de 16. Entre las 64 entradas añadidas aparecieron testigos para max_sublist_sum y find_in_sorted, llegando a 16 de 16. En el histórico la cobertura pasó de 40 a 42 de 79. Disponer de una prueba útil no garantiza seleccionarla dentro del presupuesto. [Cobertura](final/cobertura.csv) · [Resultados por programa](final/resultados.csv) · [Topes de 1, 3 y 5](final/resumen.csv).

## 3. ¿Ayuda comenzar por la matriz y después diversificar?

Extensión exploratoria posterior. Se repitieron las mismas 16 funciones con ocho bancos de 80 entradas crudas nuevas por dominio. Se congelaron los planes antes de consultar las respuestas. Los bancos comparten programas, y al no repetirse entradas crudas van quedando menos casos cortos. Algunos adaptadores convierten entradas crudas diferentes en llamadas iguales. Los promedios no representan 128 programas independientes.

| Orden | Detectados a 1 | A 3 | A 5 | Consultas a 3 |
|---|---:|---:|---:|---:|
| Azar | 10,12 | 13,43 | 14,68 | 25,65 |
| Largas primero | 10,50 | 12,25 | 13,75 | 25,75 |
| Diversidad | 9,88 | 13,50 | 14,75 | 25,63 |
| Diversidad con inicio aleatorio, esperanza | 10,12 | 13,64 | 14,59 | 25,24 |
| Matriz | 8,38 | 13,25 | 14,25 | 27,13 |
| Matriz primero y después diversidad | 8,38 | 12,88 | 13,88 | 27,63 |

La ventaja inicial de la matriz en número de consultas no se sostuvo. Tampoco se sostuvo el 16/16 de DIVERSA con cinco pruebas. Las pequeñas diferencias entre diversidad y azar no justifican una conclusión general. [Sensibilidad](contraste/resumen.csv) · [Resultados por banco](contraste/por_banco.csv).

## 4. ¿Qué antecedente vale la pena conservar?

Último contraste exploratorio. Se reutilizaron las entradas de los ocho bancos, ahora para las 42 comparaciones conocidas de XII con señal durante el ajuste. No se había consultado la respuesta de esas funciones a estas entradas nuevas. Se permitió que reapareciera el mismo cambio. Ningún ejemplo anterior se podía volver a elegir. En tres filas la única diferencia requería una entrada vacía, ausente de los ocho bancos nuevos. Quedaron 39 diferencias observables en cada banco.

| Información usada | Detecciones medias a 3 / 39 observables | Comprobaciones para las 42 |
|---|---:|---:|
| Azar | 32,34 | 71,50 |
| Diversidad | 35,13 | 71,25 |
| Global del dominio, incluye el antecedente | 37,38 | 57,88 |
| Misma función, incluye el antecedente | 38,25 | 54,25 |
| Riesgo exacto conocido | 38,13 | 53,00 |
| Retirar el antecedente exacto | 32,88 | 70,00 |

La comparación principal de esta sección es incluir o excluir el riesgo ya visto. OTRA conserva los demás riesgos de la función o recurre a otras funciones si faltan. En las 36 filas con dos riesgos observados por función, se pasó de 33,38 a 28,38 al conservar solo el otro riesgo. No hace falta inferir que conocer el tipo exacto sea imprescindible. Tenerlo entre los antecedentes funcionó tan bien como indicárselo al selector en este banco.

El historial sirvió para volver a encontrar la misma clase de discrepancia en datos nuevos. Esto no demuestra que permita diagnosticar automáticamente la causa. Si se permite repetir el testigo original, esa comprobación directa sería un control indispensable. [Recurrencia](recurrencia/resumen.csv) · [Detalle](recurrencia/casos.csv).

## Alcance económico y decisión

Los recuentos son comprobaciones lógicas hasta el primer desacuerdo. El banco ejecuta los ejemplos completos para comparar políticas en igualdad de condiciones. La adquisición complementaria de los perfiles históricos evaluó 96 entradas por comparación además de las 16 públicas previas, con reutilización de respuestas. Se precalcularon 49 respuestas de destino y 30 de origen por entrada, además de ejecutar ambas versiones sobre la entrada transformada para reproducir el banco. Son 15.168 llamadas a funciones durante esa adquisición. Los costes marginales de las tablas excluyen ese trabajo. No se ha demostrado amortización, ahorro de tokens ni ganancias de tiempo de extremo a extremo.

Las listas de enteros y los textos de prueba son acotados. La gramática puede ocultar casos, y varios adaptadores transforman el dominio antes de llamar a la función. Los defectos de QuixBugs son ejercicios de programación, no incidentes de producción. Hace falta un resultado esperado independiente. No se midió la frecuencia de rechazar software correcto en producción.

Para una futura integración, conservar junto a cada incompatibilidad un ejemplo mínimo que la reproduce, versión, condición, respuesta exigida y procedencia de la expectativa. Repetir primero ese ejemplo si sigue siendo válido. Usar el perfil para buscar variaciones cuando el mismo riesgo sea plausible. En ausencia de antecedentes pertinentes, mantener diversidad y azar como controles. No autorizar automáticamente la reutilización por haber pasado unos pocos ejemplos. HYBRID sigue intacto.

## Referencias que orientaron el diseño

El uso de rasgos de entrada para caracterizar fallos se inspira en [Alhazen, de Kampmann y colaboradores](https://cispa.de/en/research/publications/77549-when-does-my-program-do-this-learning-circumstances-of-software-behavior). La comparación de interacciones sigue la motivación de [las pruebas combinatorias de NIST](https://csrc.nist.gov/Projects/automated-combinatorial-testing-for-software/faqs). La estrategia de cobertura del laboratorio es voraz y acotada. Se separan perturbaciones y programas defectuosos siguiendo la pregunta de [Just y colaboradores sobre fallos artificiales y reales](https://homes.cs.washington.edu/~rjust/publ/mutants_real_faults_tr_2014.pdf). Los resultados numéricos proceden únicamente del laboratorio.

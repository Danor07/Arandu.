# Arandu XIII · Defectos y condiciones de aparición

Última exploración de laboratorio previa a integrar. Congelar decisiones antes de ejecutar QuixBugs o construir las etiquetas de evaluación. Sin cambios en HYBRID o en el núcleo. El criterio operativo sigue siendo abstenerse cuando falte evidencia.

## Matriz y alcance

Una fila representa una posible incompatibilidad observada como desacuerdo con una referencia, sin atribuir culpa a una versión. De XII se reutilizan los 16 ejemplos públicos, 30 comparaciones entre versiones, 19 cambios de parámetro y 30 transformaciones antes de la llamada. Añadir 96 entradas generadas por dominio para aprender perfiles. No leer las auditorías reservadas de XII. Añadir aparte dos diagnósticos motivados por XII, que no cuentan para transferencia. El primero enfrenta all_unique con is_sorted estricto y el segundo examina el cambio de párrafos de unwrap_text. No usar los diagnósticos para ajustar políticas.

Condiciones booleanas sobre la entrada original. Guardar exposiciones, discrepancias con y sin condición y diferencia de proporciones. Sin observaciones dejar el campo vacío. Son asociaciones. Para cada fila con al menos una diferencia ajustar un árbol de profundidad uno o dos, partición por reducción de impureza Gini, mínimo tres ejemplos por hoja y tasas de Laplace. Comparar en 128 entradas disjuntas contra la tasa marginal suavizada de esa misma fila. Promediar Brier por fila. Mantener las filas sin señal aparte. Cuantificar también cuántas filas pasan inadvertidas para los 16 ejemplos y se revelan con generación.

## Transferencia y selección

Dos bancos por tipo de entrada. En el primero solo están las 16 entradas de XII. El segundo agrega 64 entradas nuevas con semillas congeladas, sin repetir las 96 de ajuste ni las 128 reservadas. Dentro de XII ocultar la función entera del aprendizaje del selector, incluidas todas sus variantes. Estos resultados son retrospectivos. Para el contraste externo usar todos los perfiles históricos. Las puntuaciones solo reciben el tipo de entrada y las características de los candidatos. Seleccionar antes de ver las respuestas. La unidad de coste es una comprobación, comparar con topes 1, 3 y 5, deteniéndose al primer desacuerdo.

- AZAR calcula la esperanza exacta sin reemplazo.
- LARGA elige mayor longitud.
- DIVERSA cubre el mayor número de pares de condiciones y sus estados aún no observados.
- SIMPLE y MATRIZ usan respectivamente profundidad uno y dos. En cada paso escoger la entrada con mayor probabilidad agregada de revelar diferencias históricas. Multiplicar el peso por uno menos la probabilidad estimada para las entradas ya elegidas, como heurística. Empates por orden de banco. El orden de los ejemplos públicos se preserva.

## Prueba externa

Usar 16 programas Python de secuencias y texto de QuixBugs a una revisión fija. Se conocen las interfaces y se inspeccionaron las referencias para adaptar argumentos. Ninguna ejecución previa del banco ni consulta a las pruebas de QuixBugs. Los adaptadores de caja.py son comunes a todas las políticas. Se comparan retornos, excepciones y agotamiento del límite de líneas ejecutadas. Para respuestas múltiples se admite cualquier índice correcto de búsqueda ordinaria, cualquier subsecuencia común de longitud óptima y cualquier orden de los subconjuntos. La referencia se mide también con validaciones independientes. Ante una referencia inválida interrumpir y registrar el problema. Usar el mismo tope de líneas en ambas versiones. Una discrepancia en cualquier entrada del banco detecta el defecto. Las 128 entradas reservadas permiten localizar defectos sin testigo en el banco. No equivalen a nuevas tareas. No estimar falsos positivos en producción a partir de un conjunto construido con fallos conocidos.

## Criterios fijados

1. Para describir diferencias históricas, reducir Brier frente a la marginal en la reserva. Comparar profundidad dos frente a uno.
2. Para recomendar la matriz como selector, a tres comprobaciones en el banco ampliado externo superar estrictamente a AZAR, LARGA y DIVERSA en programas detectados. Informar por dominio, coste y pérdidas individuales. El resultado es exploratorio incluso si se cumple.
3. Para recomendar generar candidatos, incrementar la cobertura alcanzable externa frente al banco fijo. Distinguir posible mejora del banco de la realmente conseguida a tres consultas. No cambiar la lista ni el presupuesto después de observar fallos.

## Corrección de ejecución

El primer control independiente rechazó el adaptador de bucketsort con IndexError en la referencia. Se reemplaza la cota fija 12 por máximo de la lista desplazada más uno, en ambas versiones. El selector carece de acceso a este parámetro. Se preservan el piloto y su orden para cotejo antes de volver a evaluar.

El segundo intento completó las comparaciones pero el archivo JSON no admitió un generador anidado devuelto por flatten. Guardar el tipo de los objetos no serializables después de compararlos. No consumirlos ni modificar la igualdad. El primer intento completo se guarda en final.

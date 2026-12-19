# VII · Recuperación localizada

12 tickets sintéticos en tres bloques. Cada acierto exige seis booleanos correctos en JSON estricto. Las abstenciones cuentan como tareas sin resolver. DIRECT usa Draft7Validator sobre el esquema de SELF-REPAIR y se puntúa con comparaciones de límites independientes.

| Estrategia | Aciertos / 12 | Intentos | Reparables / 6 | Completos / 3 | Abstenciones sin fuente / 3 | Bloques sobre 4 | Entrada | Salida | Segundos |
|---|---:|---:|---:|---:|---:|---|---:|---:|---:|
| BASELINE | 3 | 12 | 0 | 3 | 0 | [1, 1, 1] | 1351 | 133 | 27.81891 |
| GRAPHIFY | 5 | 12 | 2 | 2 | 0 | [2, 1, 2] | 1778 | 133 | 31.39479 |
| GATED | 3 | 3 | 0 | 3 | 3 | [1, 1, 1] | 348 | 27 | 6.75811 |
| SELF-REPAIR | 7 | 9 | 4 | 3 | 3 | [2, 2, 3] | 1032 | 91 | 20.63917 |
| DIRECT | 9 | 9 | 6 | 3 | 3 | [3, 3, 3] | 0 | 0 | 0.00200 |

Se suma enrutamiento y ejecución. Índice compartido de Graphify en frío de 0.448 s aparte. Se excluyen carga del motor, preparación del inventario, pausas, escritura de informes y puntuación. Los costes directos son mediciones individuales en caliente. Temperaturas máximas muestreadas de CPU y GPU de 95.0 y 73.0 °C. Razonamiento no reportado se deja vacío.

## Alcance

El índice y el barrido lineal produjeron los mismos prompts o abstenciones en 12/12. Si falta tanto la regla como su huella, 12/12 se admiten indebidamente. El inventario se generó del contrato original antes de corromperlo. Esto mide restauración con referencia fiable. Las etiquetas se derivan del punto central de la cuadrícula de entradas sin consultar el esquema recuperado. La cuadrícula simétrica permite adivinar el límite. Cada familia se repite con otros parámetros, sin independencia estadística.

## Reproducción sin GPU

Con Python 3.11+ y jsonschema 4.19.2 ejecutar `python3 reproducir.py`. Se regeneran los archivos sintéticos y 48 decisiones con la proyección de aristas de Graphify 0.9.106 congelada, se contrastan las huellas de las entradas y se comprueban los 60 resultados, incluidos 12 controles DIRECT. Los tiempos e inferencias son históricos. Qwen4-35B-A3B UD-IQ3_XXS, ventana 8192, temperatura cero, JSON restringido a seis booleanos.

El control posterior de integridad se documenta en TRANSFERENCIA.md. Su script requiere las dos fuentes locales exactas cuyas rutas y huellas declara. No forma parte de la reproducción principal.

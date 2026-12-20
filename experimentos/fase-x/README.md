# Arandu · Fase X

**La investigación dirigida recuperó dos de los cinco casos elegidos. Solo una recuperación fue adicional frente a dar a Qwen los resultados de propiedades.** También rompió un control y redujo el total de pruebas aprobadas respecto a reutilizar directamente. El filtro posterior de preservación evitó esa regresión en esta muestra.

## Lectura por caso

| Función | Resultado | Lectura |
|---|---|---|
| parse_int_list | PROP y SEARCH pasan 1/1 | Los sondeos comparan extremos aleatorios en ambos órdenes. Ambas propuestas normalizaron el rango descendente. Es un único método con varias aserciones. |
| sliding_window | Solo SEARCH pasa 3/3 | El buscador encontró dos auxiliares vecinos. Qwen añadió una excepción para anchos inválidos. La respuesta PROP devolvía un resultado vacío o nulo. |
| all_equal | 6/7 en los tres brazos | Los sondeos funcionales no cubrieron la exigencia de usar internamente groupby. El buscador recuperó notas de versión sin evidencia sobre esa decisión. |
| apnumber | 9/14 en los tres brazos | Se recuperó el formateador compartido, pero Qwen no lo integró. La guarda ejecutable posterior obtuvo 12/14. |
| ordinal | SEARCH pasa 2/18, la memoria anterior 13/18 | El nuevo cuerpo solo intenta convertir el valor y carece de lógica para formar el ordinal. La guarda sobre el cuerpo anterior obtuvo 16/18. |

[Informe cuantitativo](INFORME.md) · [Resultados individuales](resultados.csv) · [Selección económica](economia.csv) · [Protocolo](PROTOCOLO.md)

## Decisión económica y preservación

La simulación central eligió SEARCH para apnumber, ordinal y parse_int_list y reutilizó los otros cinco cuerpos. Gastó 2681 tokens frente a los 6825 de investigar siempre y obtuvo cuatro funciones completas de ocho en ambas políticas. Cumple el umbral agregado, pero resolvió un caso difícil menos y conservó un control más. La política omitió sliding_window porque no penalizaba las observaciones de frontera sin respuesta esperada. Las probabilidades se fijaron a mano, sin calibración. A 1000 tokens por fallo siempre reutilizó y a 10000 tomó las mismas decisiones que a 5000.

Los dos diagnósticos adicionales se presentan aparte, sin elegir el mejor cuerpo según la suite.

* **Preservación.** Tras observar los primeros resultados se simuló mantener el original cuando una propuesta deja de compilar o rompe una propiedad que el original cumplía. Se usaron los mismos sondeos públicos. En SEARCH se descartaron los cambios de ordinal y tail. Este último introducía una referencia a operator sin importar el módulo. Se alcanzaron 43/54 pruebas y cinco funciones completas frente a 26/54 y cuatro sin protección. Se cobraron incluso las llamadas descartadas. No se ha probado en una muestra inédita.
* **Transferencia de guardas.** El [control exploratorio](EXTENSION.md) extrajo una condición idéntica de tres funciones hermanas de humanize y la insertó en dos candidatos históricos. Pasaron de 22/32 a 28/32 pruebas combinadas sin inferencia. Ninguna de ambas funciones pasó toda su suite.

## Alcance

Los [antecedentes](antecedentes/INFORME.md) recogen el análisis de 18 tareas previas y el traslado de 17 cuerpos históricos de boltons. La carpeta incluye las tablas y las reglas de ese piloto. La reproducción de abajo comprende el nuevo contraste sobre los cinco fallos comunes y tres controles.

Se ejecutaron 24 llamadas de Qwen4-35B-A3B UD-IQ3_XXS local, con contexto 8192, temperatura cero, semilla 71231, sin caché reportada y máximo 384 tokens generados. Se alternó el orden de los brazos. No se igualó el tamaño del contexto adicional. Las diferencias son descriptivas con una generación por celda. La CPU alcanzó 100 °C, hubo incrementos del contador térmico en 17 llamadas y la GPU alcanzó 76 °C. Interpretar los tiempos con cautela.

El operador conocía las dificultades históricas al proponer propiedades. El agente no recibió suites ni implementaciones objetivo. Las expresiones se ejecutaron en los candidatos anteriores y la búsqueda leyó funciones públicas vecinas, privadas del módulo y notas del repositorio. Las propiedades se diseñaron por familia. Por ello estos casos no demuestran descubrimiento autónomo de requisitos desconocidos. Una única recuperación incremental tampoco demuestra causalidad general. No se cambió el núcleo.

Cuatro salidas llegaron al límite. Dos de ordinal dejaron código incompleto y puntuaron cero. Las otras dos conservaron un bloque ejecutable. Se corrigieron un parámetro del complemento pytest y el reconocimiento de bloques Markdown anidados en docstrings, conservando las 24 respuestas originales. Las suites se ejecutaron después de congelar los mensajes y propuestas.

## Reproducción sin GPU

En Ubuntu se usó Python 3.14.4, Git, Bubblewrap con espacios de nombres disponibles, prlimit y pytest en un entorno virtual. Usar las mismas versiones y ejecutar Python sin optimizaciones. Desde esta carpeta, con rutas nuevas:

```bash
uv venv --no-project --python /usr/bin/python3 /tmp/ax-env-local
uv pip install --python /tmp/ax-env-local/bin/python -r requisitos.txt
source /tmp/ax-env-local/bin/activate
bash fuentes.sh /tmp/ax-fuentes
bash reproducir.sh /tmp/ax-fuentes /tmp/ax-resultados
```

Se comprueban los commits, se reconstruyen mensajes y decisiones, se contrastan huellas y se recalifican las propuestas congeladas sin repetir inferencias. El programa compara los registros salvo tiempos. Los proyectos se copian a árboles temporales de solo lectura sin red. El corrector exige original aprobado y máscara rechazada por símbolo. Las suites seleccionadas se montan solo al evaluar, donde el código candidato corre en el proceso de pruebas. El aislamiento presupone candidatos cooperativos.

Fuentes de los contratos y ejemplos que aparecen en las respuestas, con [licencias](licencias/): [More Itertools](https://github.com/more-itertools/more-itertools/tree/8c1a6ef241b51ff055e89219f050ccf4f15f37f6), [boltons](https://github.com/mahmoud/boltons/tree/4332b35a278d694f30c99881faa61cde695c7a96) y [humanize](https://github.com/python-humanize/humanize/tree/fedf432b5bd7751b3417447b647e43aa2ac7507d).

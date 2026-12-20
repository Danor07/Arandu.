# Fase VIII · Adquirir y mantener capacidades de programación

**Revalidar antes de reutilizar conservó las mismas seis funciones resueltas con un 60,9 % menos de tokens marginales.** Dos de los siete cuerpos reutilizados seguían fallando en la suite. En este piloto el ahorro procede de evitar inferencias repetidas, con el mismo límite de calidad que la generación inicial.

## Piloto Qwen

Se enmascararon diez funciones reales de [more-itertools 10.5.0](https://github.com/more-itertools/more-itertools/tree/4998a257373f36e91edef7324572ed8df10f39d1) y las mismas en [10.8.0](https://github.com/more-itertools/more-itertools/tree/8c1a6ef241b51ff055e89219f050ccf4f15f37f6). El extractor leyó firmas, imports y documentación. Los ejemplos ejecutables de cada docstring sirvieron de criterios públicos sin enumerar reglas por función. La biblioteca conserva por separado las propuestas aceptadas de cada versión. El enrutador compara solo la versión anterior congelada con la evidencia pública vigente. Los tests del proyecto se usan como corrector después de fijar las decisiones.

| Política | Funciones completas | Métodos aprobados | Reutilizaciones | Tokens marginales |
|---|---:|---:|---:|---:|
| FRESH · regenerar | 6/10 | 28/34 | 0 | 4230 |
| BLIND · reutilizar sin revisar | 5/10 | 27/34 | 8 | 1303 |
| STRICT · exigir firma y documentación idénticas y ejemplos verdes | 6/10 | 28/34 | 5 | 2448 |
| CHECKED · exigir firma compatible y ejemplos verdes | 6/10 | 28/34 | 7 | 1656 |

CHECKED cumplió el criterio previo en los dos grupos, con un ahorro del 100 % en los cinco contratos estables y del 32,4 % en los modificados. BLIND perdió dotproduct al desaparecer la vinculación de operator. Los ejemplos tampoco cubrían el comportamiento con ventana de tamaño cero de sliding_window ni la prueba de llamadas internas a groupby de all_equal. Esta última exige una implementación particular y puede rechazar alternativas funcionalmente válidas.

La adquisición inicial consumió 2983 tokens. Si se hizo únicamente para alimentar la biblioteca, el primer lote con CHECKED suma 4639 tokens frente a 4230 de FRESH. Si ambas versiones se necesitaban de todas maneras, el coste común deja 2574 tokens de ahorro en destino.

Se hicieron 20 llamadas locales, una por símbolo y versión. Las políticas comparten las propuestas. No hay 40 llamadas independientes. Modelo Qwen4-35B-A3B UD-IQ3_XXS, llama-server CUDA, ventana 8192, semilla 71231, temperatura 0, máximo 384 tokens, razonamiento desactivado y cero tokens de caché reportados. El contador de limitación térmica de CPU aumentó en las diez llamadas de destino y en ninguna de origen. Los tiempos del [informe](INFORME.md) son orientativos. Con adquisición completa imputada a memoria se gastaron 91,41 s frente a 75,52 s de una generación nueva. La amortización en dos lotes es una proyección sin validación longitudinal.

## Contraste histórico independiente de la inferencia

Se trasplantaron cuerpos públicos reales de 10.5 a 10.8. De 39 funciones comunes se pudieron evaluar 37. Las máscaras de iter_index y sieve provocaron errores de importación antes de iniciar sus pruebas. Se conservan ambas exclusiones en [el registro](historico.jsonl).

| Política | Compatibles aceptadas | Incompatibles aceptadas | Incompatibles rechazadas | Compatibles rechazadas |
|---|---:|---:|---:|---:|
| BLIND | 28 | 9 | 0 | 0 |
| STRICT | 20 | 0 | 9 | 8 |
| CHECKED | 28 | 0 | 9 | 0 |
| CHECKED más inspección estática | 28 | 0 | 9 | 0 |

Entre las 27 funciones evaluables ajenas al piloto, CHECKED admitió 21 compatibles y rechazó seis incompatibles. El análisis estático no mejoró el recuento, aunque señaló los nombres ausentes. Los resultados miden compatibilidad según estas suites en un único módulo, con muchos cambios de importación relacionados.

### Reparación exploratoria posterior

Sobre los rechazos se recuperaron automáticamente los imports estándar ausentes si el origen proporcionaba una única declaración y la firma coincidía. La herramienta inserta esos imports localmente y comprueba los ejemplos antes de la corrección. Se abstuvo en reshape por cambio de firma. Ocho reparaciones evaluables pasaron los ejemplos y seis pasaron también las suites. En factor se excedió el límite de memoria de 384 MiB y en polynomial_from_roots se alcanzó el límite de recursión. Sieve permaneció excluida. Los [datos de reparación](reparacion.jsonl) separan esta prueba posterior de las políticas originales. Las propuestas reparadas no se promueven al núcleo.

## Reproducción

Usamos Ubuntu, Python 3.14.4, Git, Bubblewrap con espacios de nombres disponibles y prlimit. Se necesitan las dos copias limpias. Desde esta carpeta, con un directorio de salida nuevo, ejecutar

```bash
git clone --depth 1 --branch v10.5.0 https://github.com/more-itertools/more-itertools.git /tmp/mi105
git clone --depth 1 --branch v10.8.0 https://github.com/more-itertools/more-itertools.git /tmp/mi108
bash reproducir.sh /tmp/mi105 /tmp/mi108 /tmp/arandu-viii-salida
```

La reproducción usa [las respuestas congeladas](propuestas.json) sin llamar a un proveedor. El script verifica los commits y huellas de mensajes, ejecuta cinco pruebas del banco, reconstruye las decisiones y compara 40 filas del piloto, 39 históricas y 10 de reparación. Los tiempos históricos de inferencia se conservan y los tiempos de validación se vuelven a medir. En versiones distintas de Python pueden variar el código que genera AST y las pruebas de la biblioteca. Se requiere ejecutar sin optimización de Python para conservar las comprobaciones assert.

Los candidatos y sus ejemplos se ejecutan en copias temporales de solo lectura, sin red ni montaje de las suites durante la adquisición. La evaluación posterior monta la clase de pruebas dentro de su módulo. Los controles originales y enmascarados comprueban que la suite puede detectar el cuerpo ausente. Las pruebas públicas pueden estar en el entrenamiento del modelo. Este diseño mide restauración entre versiones, sin demostrar resolución de tickets inéditos en otros proyectos.

Ver [protocolo inicial](PROTOCOLO.md), [protocolo complementario](HISTORICO.md), [CSV](resultados.csv) y [JSONL](resultados.jsonl).
La primera corrección de pruebas restaba los fallos de subcasos al número de métodos. Esto produjo recuentos negativos en reshape y polynomial_eval. Se sustituyó por el contador de addSuccess de unittest y se calificaron las mismas propuestas, sin nueva inferencia. Se preservó la primera corrección como diagnóstico local. El recuento válido es por método.

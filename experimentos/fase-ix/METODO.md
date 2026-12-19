# Cómo reproducir la Fase IX

Se usaron Ubuntu, Python 3.14.4, Git, Bubblewrap con espacios de nombres habilitados y `prlimit`. El ensayo se ejecuta en copias temporales. Desde esta carpeta, con directorios nuevos, preparar el entorno y los cuatro checkouts.

```bash
uv venv --no-project --python /usr/bin/python3 /tmp/ix-env
uv pip install --python /tmp/ix-env/bin/python -r requisitos.txt
source /tmp/ix-env/bin/activate
bash fuentes.sh /tmp/ix-src
bash reproducir.sh /tmp/ix-src /tmp/ix-replay
```

La reproducción usa respuestas congeladas. No requiere GPU ni red una vez preparados los checkouts y el entorno. Verifica revisiones, mensajes y selecciones, reconstruye la biblioteca, ejecuta las suites y contrasta las filas sin exigir igualdad de duraciones. Usar Python sin optimizaciones, con la misma versión para conservar la representación que construye AST. El banco no instala paquetes dentro de las copias de los proyectos.

## Procedencia

| Código | Proyecto | Versión |
|---|---|---|
| b0 | boltons | [23.0.0](https://github.com/mahmoud/boltons/tree/2adf15c735396b10e5050072babba0c319766726) |
| b1 | boltons | [26.2.0](https://github.com/mahmoud/boltons/tree/4332b35a278d694f30c99881faa61cde695c7a96) |
| h0 | humanize | [4.6.0](https://github.com/python-humanize/humanize/tree/a759dd9ca8fbd6366eff09ab7a45d3104a8e548c) |
| h1 | humanize | [4.14.0](https://github.com/python-humanize/humanize/tree/fedf432b5bd7751b3417447b647e43aa2ac7507d) |

Se eligieron funciones con ejemplos ejecutables y tests con nombres identificables. Se inspeccionaron nombres y cabeceras de archivos para montar el banco. El modelo solo recibió el mensaje reconstruido por base.py. La generación inicial alternó repositorios y se invirtió el orden en destino. Las propuestas FRESH de destino ya estaban registradas al aprender, pero la adquisición solo lee las de origen, con contexto vacío en cada llamada. Las llamadas de reparación se agruparon por huella para evitar repetir solicitudes idénticas.

## Adquisición y validación

1. Extraer expresiones y resultados públicos mediante doctest. Evaluar en el módulo de la versión correspondiente, sin montar los tests. La igualdad compara representaciones de Python. El módulo elegido para cada candidato contiene la función reemplazada.
2. DIFF altera el primer argumento literal mediante cambios de signo, cadenas, duplicaciones, permutaciones y entradas aleatorias según el tipo. Toma hasta 24 expresiones diferentes por función, con semilla 71231, omitiendo las que lanzan una excepción en la versión antigua de referencia. Puede haber casos fuera del dominio documentado. Esta política depende de acceso a esa versión ejecutable.
3. Para reparar se entrega a Qwen el cuerpo rechazado y hasta cuatro divergencias públicas, truncadas a 1400 caracteres. Cada validador dispone de un intento por etapa. Se conservan tanto intentos rechazados como aceptados. Los aceptados se guardan por versión, nombre y huella de contenido.
4. Congelar las decisiones de origen antes de seleccionar en destino. Repetir los ejemplos públicos vigentes y comparar las firmas sin anotaciones. Los sondeos antiguos no se imponen a la nueva versión.
5. Sellar todas las decisiones y recién entonces ejecutar las suites. El corrector usa el archivo de pruebas correspondiente mediante pytest y el filtro `-k test_<nombre>`. Incluye pruebas parametrizadas. Verificar referencia y máscara por función. Un candidato sin respuesta válida no cuenta como aprobado.
6. Generar sondeos de destino con semilla 15817. Excluir las expresiones exactas de adquisición y los ejemplos visibles. Distintas expresiones pueden tener semántica equivalente. El código nuevo de referencia solo se consulta en esta evaluación posterior. Una aserción por sondeo no constituye una tarea independiente.

Para humanize se simulan los metadatos de instalación de cada versión. Se usan únicamente los archivos de pruebas seleccionados, sin configuración general ni complementos externos. Bubblewrap monta un árbol de trabajo de solo lectura sin red, con CPU limitada a cinco segundos por proceso y 512 MiB de espacio de direcciones. Las suites están fuera del alcance del modelo y del selector. El candidato evaluado se ejecuta en el proceso de pytest. Esto presupone código cooperativo, no resistencia a candidatos hostiles.

## Repetición con inferencia nueva

El motor original del laboratorio usó llama-server CUDA, Qwen4-35B-A3B-UD-IQ3_XXS, una ranura de 8192 tokens, razonamiento desactivado, semilla 71231, temperatura cero y límite de 384 tokens. Se registraron trazas SSE y telemetría en el laboratorio. Las propuestas compartidas guardan solo resultados, métricas y huellas de los mensajes.

El adaptador opcional local.py requiere una instancia exclusiva de llama-server compatible en 127.0.0.1 con alias qwen4-local y gestión de slots activa. Borra el contenido del slot 0 antes de cada llamada. No usarlo con una sesión compartida. El adaptador aplica una pausa fija de cinco segundos y no muestrea temperatura. El motor original usó cuatro segundos, ampliados a veinte tras 96 °C de CPU u 82 °C de GPU. Para ejecutar con un servidor propio dedicado en el puerto 18791 y la misma preparación de fuentes:

```bash
python3 -B local.py /tmp/ix-src /tmp/ix-nuevo 18791
python3 -B enlaces.py /tmp/ix-src /tmp/ix-nuevo plan
python3 -B calificar.py /tmp/ix-src /tmp/ix-nuevo
python3 -B enlaces.py /tmp/ix-src /tmp/ix-nuevo grade
python3 -B informe.py /tmp/ix-nuevo
```

El adaptador es una opción para nuevas mediciones. Los tiempos de las propuestas congeladas corresponden al motor original. No comparar directamente latencias entre equipos o estados térmicos.

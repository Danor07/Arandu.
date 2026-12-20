# Cuándo reutilizar una solución

En 15 tareas sintéticas, la política DISCRETA igualó los 13 aciertos de generar siempre con Qwen. Usó 5862 tokens frente a 8629 y resolvió cuatro tareas sin llamar al modelo. HYBRID resolvió cinco sin inferencia y falló otras cinco de forma autónoma. **Ninguna política cumplió todos los criterios para reemplazar a HYBRID.** Las decisiones de este laboratorio quedan fuera del producto.

| Fase | Pregunta | Evidencia | Resultado que limita el reúso |
|---|---|---|---|
| [XI](arandu-xi/resultados/INFORME.md) | ¿Basta con compartir propiedades? | [58 funciones por 13 propiedades](arandu-xi/resultados/matriz.csv) | 28 de 30 pares con perfil coincidente dieron salidas diferentes en alguna entrada. |
| [XII](arandu-xii/INFORME.md) | ¿Qué ejemplo distingue a los candidatos? | [Selección por consultas](arandu-xii/resultados/resumen.csv) | Con dos consultas, ACTIVA acertó 25 de 30 con la biblioteca completa. Aceptó sustitutos incorrectos en 14 de 19 cambios de parámetros. |
| [XIII](arandu-xiii/INFORME.md) | ¿En qué entradas reaparece una incompatibilidad? | [79 comparaciones por 17 condiciones](arandu-xiii/final/matriz.csv) | La recurrencia ayudó en funciones conocidas. La ventaja frente al azar no se sostuvo en programas nuevos de QuixBugs. |
| [XIV](arandu-xiv/INFORME.md) | ¿Cuándo verificar o investigar? | [75 decisiones de cinco políticas](arandu-xiv/evaluacion/resultados.csv) | Con el mismo índice de 83 puntos hubo un acierto y un error. El índice no es una probabilidad. |

## Comprobación sin modelos

Desde la raíz del repositorio, con Python 3.14 en Linux. La ejecución completa usa Bubblewrap con espacios de nombres de usuario habilitados y prlimit. Se probó en Ubuntu con Python 3.14.4. El script trabaja en un directorio temporal y conserva las mediciones originales.

```bash
python3 -B experimentos/fases-xi-xiv/verificar.py
```

Para comprobar solo XI a XIII sin ejecutar los candidatos generados, agregar `--sin-xiv`. Los mapas HTML se abren localmente desde la copia descargada.

- **XI** recalcula 642 predicciones y sus métricas desde las trazas normalizadas. La huella histórica del test corresponde a la versión que tenía acceso a los archivos de V a X. La versión pública verifica las filas derivadas y el sello de las predicciones.
- **XII** reproduce el orden original de candidatos con las respuestas guardadas, vuelve a decidir, comprueba la huella del registro de rutas y compara los casos y los totales. La auditoría reservada se carga después de decidir. También controla la separación de las muestras de la extensión.
- **XIII** verifica los sellos, denominadores, selección, separación y el oráculo alternativo en 3328 ejemplos. Las revisiones de los proyectos fuente constan en los manifiestos. Descargar las bibliotecas y medirlas desde cero queda fuera de esta comprobación.
- **XIV** vuelve a ejecutar capacidades sintéticas y soluciones guardadas en procesos aislados, recompone las matrices, sella las decisiones y regenera las entradas reservadas. Las pruebas comparan los resultados individuales salvo los tiempos de cómputo local. La inferencia se contabiliza con las mediciones originales. El análisis posterior usa las duraciones históricas.

Los protocolos se conservaron junto a los resultados, incluidos errores y abstenciones. Los datos de evaluación publicados sirven para replicar el análisis. Una nueva evaluación requiere tareas y entradas inéditas. Las fases tienen muestras y criterios distintos. No corresponde sumar sus aciertos ni tratar las 75 decisiones como 75 generaciones independientes.

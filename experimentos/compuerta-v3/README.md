# Compuerta de evidencia · Piloto V3

Experimento de Arandu para inspeccionar el contexto de una tarea antes de invocar un modelo. Cada decisión distingue evidencia presente, requisitos faltantes y cobertura desconocida. El extractor usa firmas, docstrings y ejemplos literales de código público. `OPEN` describe el alcance auditado, cuya exhaustividad sigue siendo desconocida.

## Resultados

| Conjunto | Omisiones admitidas por V2 | Omisiones admitidas por V3 |
|---|---:|---:|
| Casos de desarrollo | 7/8 | 0/8 |
| Funciones nuevas de More Itertools | 6/6 | 3/6 |

El conjunto nuevo contiene seis pares. La V3 abrió los seis contextos completos y marcó tres omisiones como `UNKNOWN`. Las otras tres quedaron abiertas. El ensayo fue estático. Las etiquetas son controles de diseño y la muestra queda limitada a un solo repositorio. [Resultados por contexto](RESULTADOS.md)

## Reproducción

Se requiere Git y Python 3.10 o posterior. El runner verifica el commit, el archivo fuente y las huellas del código experimental. Evalúa 38 contextos con V2 y V3.

```bash
git clone --branch v10.5.0 --depth 1 https://github.com/more-itertools/more-itertools.git
python3 experimentos/compuerta-v3/reproducir.py more-itertools
```

## Próximo experimento

Congelar V3 y elegir tickets de otro repositorio público antes de conocer sus resultados. Incluir contexto suficiente, omisiones y evidencia contradictoria con etiquetas independientes de la compuerta. Medir por separado las omisiones admitidas, los contextos suficientes detenidos y el coste de construir el inventario. Después se puede cruzar esa matriz con Qwen en una comparación acotada de corrección, tokens y latencia.

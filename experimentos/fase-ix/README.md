# Fase IX · Adquisición, validación y reparación autónoma

**Las seis políticas resolvieron las mismas 3 de 8 funciones.** Hubo ahorro marginal y una reparación parcial. La validación automática admitió implementaciones incompletas en ambos repositorios.

| Política | Funciones | Pruebas de destino | Sondeos de destino | Tokens de destino | Tokens con adquisición |
|---|---:|---:|---:|---:|---:|
| FRESH | 3/8 | 60/87 | 132/175 | 4091 | 4091 |
| BLIND | 3/8 | 60/87 | 128/175 | 2180 | 6235 |
| DOC0 | 3/8 | 60/87 | 128/175 | 2180 | 6235 |
| DIFF0 | 3/8 | 60/87 | 132/175 | 3677 | 7732 |
| DOC | 3/8 | 65/87 | 132/175 | 2580 | 9984 |
| DIFF | 3/8 | 60/87 | 132/175 | 3677 | 14778 |

DOC redujo un 49,1 % los tokens de destino en boltons y un 26,7 % en humanize. Se alcanzó el umbral de ahorro con las mismas funciones correctas. En humanize todas las políticas quedaron en 0/4, así que aquí la ausencia de regresiones aporta poca evidencia. Ninguna estrategia con memoria amortizó la inversión inicial en este único lote. La telemetría registró aumentos del contador térmico de CPU en 17 de 27 llamadas.

## Qué aprendió el sistema

- **Adquisición.** DOC aceptó cinco cuerpos en origen, pero cuatro no superaron sus suites. DIFF aceptó uno, que también falló. Sus sondeos rechazaron incluso strip_ansi, que aprobaba la suite. En destino DOC reutilizó cuatro y solo uno pasó todos sus tests.
- **Reparación con Qwen.** Hubo diez intentos distintos de adquisición y uno de destino. El CSV contiene doce imputaciones porque dos estrategias compartieron un intento. Ninguno convirtió una función fallida en una que aprobara toda la suite. En fractional la reparación de destino aprobó 12/17 frente a 7/17 al generar de cero.
- **Reparación determinista exploratoria.** En boltons 23.0.0 el nombre str designa bytes. Reponer el tipo incorporado localmente hizo que is_uuid pasara su suite de origen. En destino esa función ya pasaba sin la intervención. En format_int_list se recuperaron los ejemplos y persistieron fallos de suite. El primer detector inspeccionaba la tabla de anotaciones de Python 3.14. Se corrigió para localizar por nombre la tabla de la función antes de evaluar el control.
- **Diagnóstico posterior.** En humanize 20 de los 21 fallos de DOC en destino tenían identificadores de caso con NaN o infinito. El módulo proporciona un helper común para ese comportamiento. El generador de sondeos mutaba valores de los ejemplos sin introducir expresamente entradas numéricas no finitas. Esta observación procede del corrector y se reserva como hipótesis. No se reescribieron respuestas ni reglas con esos datos. Tras reproducir, se puede comprobar con `python3 diagnostico.py /tmp/ix-replay`.

## Qué se mide

En ocho tareas de restauración de funciones de boltons y humanize, el agente intenta reconstruir la implementación en una versión antigua, aprende de los fallos que puede observar y vuelve a usar el resultado en una versión nueva. Los proyectos, las funciones y los presupuestos se eligieron con intervención humana. El banco extrae ejemplos, genera sondeos, decide si pide un parche, guarda los candidatos aceptados y vuelve a validarlos sin intervención entre esos pasos.

| Política | Comportamiento |
|---|---|
| FRESH | Una propuesta nueva por función en destino. |
| BLIND | Reutilizar si la primera propuesta de origen pasó los ejemplos antiguos. |
| DOC0 | Comprobar los ejemplos de origen y destino, sin reparar. |
| DIFF0 | Añadir en origen sondeos derivados de la versión antigua ejecutable, sin reparar. |
| DOC | Como DOC0, permitiendo un parche si falla la validación. |
| DIFF | Como DIFF0, permitiendo un parche si falla la validación. |

En ausencia de capacidad se usa la propuesta FRESH. Si se llega a intentar una adaptación en destino y esta falla la validación, el sistema se abstiene. Los controles sin reparación permiten medir el coste de volver a preguntar. Las respuestas idénticas se comparten entre políticas. Una reutilización ahorra inferencia incluso cuando el resultado termina siendo incorrecto.

## Archivos

- [Protocolo previo](PROTOCOLO.md) y [control exploratorio de alcance](ALCANCE.md).
- [Resultados por política y función](INFORME.md), [CSV](resultados.csv) y [JSONL](resultados.jsonl).
- [Registro de parches](reparaciones.jsonl), [biblioteca congelada por identificadores](congelado.json) y [respuestas del modelo](respuestas.json).
- [Método, fuentes y reproducción](METODO.md). Se pueden recalcular las decisiones y pruebas sin GPU.

Las muestras se limitan a dos módulos de Python y las mismas funciones entre versiones. No miden transferencia entre modelos ni tareas inéditas en producción. Los ejemplos públicos y el código pueden haber formado parte del entrenamiento del modelo. La comparación de políticas es emparejada y los sondeos adicionales comparten familias de entradas.

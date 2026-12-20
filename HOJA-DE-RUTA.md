# Hoja de ruta

## Disponible

- La [CLI](codigo/COMANDOS.md) gestiona proyectos, sesiones, memorias y modos de captura. El plugin de Claude Code usa el binario `msp`.
- El [núcleo](codigo/README.md) conserva eventos en SQLite, recupera antecedentes por texto, registra episodios y permite comparar secuencias para un tipo de objetivo. También permite revisar vínculos de fallos tardíos, archivar alternativas y consultar sus evidencias.
- Los canales, las reglas y los roles permiten coordinar sesiones. La CLI confía en los identificadores que recibe. Consultá los [límites de seguridad](SECURITY.md).

## Preguntas abiertas

| Pregunta | Qué falta comprobar |
|---|---|
| ¿Cuándo conviene revisar una solución? | Repetir en tareas inéditas la comparación de tres y seis sondeos de XIV, con una referencia que solo use la vigencia. Medir falsos positivos, abstenciones, calidad final y coste acumulado. |
| ¿La memoria ayuda en el uso cotidiano? | Comparar sesiones emparejadas con memoria apagada, solo registro y memoria activa. Registrar tiempo hasta una solución válida, regresiones y coste de adquisición. |
| ¿El camino vigente se refuerza por haber sido ofrecido? | Separar exposición, seguimiento y éxito comprobado. Evaluar con datos de uso las reglas de selección y archivo. |
| ¿Qué garantías dan los adaptadores? | Verificar Codex, OpenCode y el ejemplo de Ollama en sesiones reales. Comprobar la identidad del emisor y los límites de cada integración. |
| ¿Cómo conservar compatibilidad? | Evaluar el coste de migrar el nombre del crate, las variables `MSP_*` y los hooks existentes antes de cambiar esas interfaces. |

Los [informes de investigación](experimentos/README.md) describen prototipos y resultados negativos. La transferencia entre modelos queda pendiente. Las pruebas y controles de integración se documentan en [CONTRIBUTING](CONTRIBUTING.md).

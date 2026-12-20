# Arandu XIV · ¿Cuándo conviene confiar?

**La política discreta fue la opción más conservadora que igualó los 13 aciertos de Qwen.** Gastó 32,1 % menos tokens y 36,9 % menos tiempo marginal. Resolvió cuatro tareas sin consultar al modelo. HYBRID logró cinco aciertos autónomos, pero también cinco errores autónomos. Ningún brazo cumple todas las condiciones fijadas para reemplazarlo.

[Mapa por tarea](mapa.html) · [Comparación en CSV](evaluacion/resumen.csv) · [Todas las decisiones en JSONL](evaluacion/resultados.jsonl) · [Protocolo previo](PROTOCOLO.md) · [Reproducción](README.md)

## Comparación principal

Se probaron 15 tickets sintéticos de seis familias de programación, con datos nuevos y la biblioteca congelada de 13 artefactos de la Fase V. Cambiaron las reglas de seis tickets. Se incluyeron dos rutas ambiguas, una contradicción explícita y una operación ausente. Se conocen de antemano la familia y los metadatos del despacho. No se dejó que las condiciones aprendieran durante la evaluación.

| Política | Correctas / 15 | Aciertos autónomos / intentos | Reúsos sin generar | Llamadas | Entrada | Salida | Tiempo marginal |
|---|---:|---:|---:|---:|---:|---:|---:|
| STATELESS | 13 | Sin intentos | 0 | 17 | 5795 | 2834 | 259,90 s |
| HYBRID | 8 | 5/10 | 12 | 7 | 2126 | 1197 | 106,75 s |
| MATRICES | 11 | 5/7 | 9 | 10 | 3225 | 1386 | 132,15 s |
| DISCRETA | 13 | 4/4 | 6 | 13 | 4129 | 1733 | 163,95 s |
| CONTINUA | 12 | 5/6 | 8 | 11 | 3415 | 1504 | 140,77 s |

Reúso incluye una elección de ruta por Qwen en las tareas 6 y 7. Autonomía exige cero llamadas. Una revisión significa derivar una capacidad disponible a generación. Las tareas sin ruta se contabilizan aparte. En estas cinco políticas las decisiones y generaciones idénticas se miden una vez y se imputan a cada política que las necesita.

| Política | Pruebas reservadas / 360 | Tickets con reserva completa | Revisiones | Evitables | Rescates | Regresiones frente a HYBRID |
|---|---:|---:|---:|---:|---:|---:|
| STATELESS | 312 | 13 | — | — | — | 0 |
| HYBRID | 264 | 9 | 1 | 0 | 0 | 0 |
| MATRICES | 300 | 12 | 4 | 0 | 3 | 0 |
| DISCRETA | 312 | 13 | 7 | 1 | 5 | 0 |
| CONTINUA | 300 | 12 | 5 | 0 | 4 | 0 |

La primera tabla exige el contrato completo. La segunda separa 24 entradas reservadas por ticket, 12 ordinarias y 12 de contraste, del control adicional de ventana vacía de la tarea 13. Su única entrada ya estaba en el banco público. HYBRID y MATRICES pasan las 24 entradas nuevas de esa tarea pero devuelven un resultado incorrecto en la vacía. Esta diferencia explica por qué pierden un acierto al exigir el contrato completo. Se informa el resultado con y sin ese control por separado.

## Qué cambió al integrar

1. HYBRID usa el plan, la selección estructurada y el ensamblador de V. Se aplican controles públicos idénticos a todos los candidatos y el mismo límite total de esta fase. En los siete primeros tickets logró siete aciertos. Entre los seis contratos alterados no logró ninguno. No es una réplica del currículo de V.
2. MATRICES aplica las técnicas de XI–XIII a las capacidades de V. Registra sus salidas, identifica qué entradas distinguen alternativas y construye perfiles de desacuerdo de profundidad dos. La selección de tres pruebas por familia combina diversidad, separación y riesgo. Detectó problemas de normalización de nombres, desempate y límite de cantidades en los tickets 10, 11 y 12. Qwen resolvió los tres. Los perfiles son diferencias entre versiones o políticas, no defectos demostrados. El banco se diseñó con conocimiento de las familias y riesgos públicos. En ranking se incluyó manualmente la versión inversa como contraste.
3. DISCRETA veta cambios declarados, investiga si no confirma la versión y pide tres comprobaciones adicionales en estado medio. Recuperó también 13 y 14. Derivó innecesariamente el saldo de la tarea 2. La publicación se mantuvo congelada.
4. CONTINUA asigna un máximo de 35 puntos por vigencia, 20 por cobertura de rasgos, 25 por refutación y 20 por publicación previa verificada. Aplica un descuento de diez por ambigüedad y conserva vetos. El índice no representa una probabilidad. La cobertura dio 100 % en los 13 candidatos disponibles y todos procedían de publicaciones verificadas. Esos dos factores no discriminaron nada aquí. Ningún caso llegó al intervalo intermedio de 55 a menos de 80. Por ello, la rama continua de verificación adicional solo se ejercitó en pruebas de código.

## ¿Cuánta confianza merece el índice?

**Con 83 puntos hubo un acierto y un error.** El saldo de la tarea 2 seguía siendo compatible. El grafo de la 14 debía ignorar aristas con destino negativo, aunque el identificador de la capacidad seguía indicando un grafo dirigido. La propuesta antigua superó los tres sondeos prioritarios. La quinta entrada del orden congelado habría detectado la incompatibilidad. El índice no distinguió ambos casos.

| Corte del índice | Reúsos correctos / admitidos | Autónomas correctas / admitidas | Cobertura autónoma | Error autónomo observado |
|---|---:|---:|---:|---:|
| 80, fijado antes de medir | 7/8 | 5/6 | 40,0 % | 16,7 % |
| 84 a 90, sensibilidad | 6/6 | 4/4 | 26,7 % | 0 % |
| 95 a 100, sensibilidad | 4/4 | 4/4 | 26,7 % | 0 % |

Con el umbral original no se cumplieron las tolerancias de 0, 5 ni 10 % de error autónomo. Entre los cortes ensayados, la máxima cobertura observada que satisface cualquiera de las tres fue 4/15. Con cero errores en cuatro casos el límite superior ilustrativo de Wilson al 95 % es aproximadamente 49 %. Son tareas seleccionadas y relacionadas, sin garantía estadística de seguridad. Los cortes alternativos filtran las propuestas ya medidas y no estiman el coste de una nueva ejecución. [Bandas](evaluacion/bandas.csv) · [Umbrales](evaluacion/umbrales.csv)

## Dos fallos comunes

- **8 · Ranking con contradicción.** La primera propuesta conservó el desempate ascendente. La segunda invirtió también la clave principal, agotando los 768 tokens. La verificación pública rechazó ambas.
- **15 · Intervalos puntuales.** La propuesta de Qwen aceptó extremos iguales mediante la condición menor o igual. Debía descartar esos intervalos y comprobar que el inicio fuera estrictamente menor que el final. Ambos intentos fueron rechazados. HYBRID también rechazó la capacidad antigua.

Ninguna de las dos propuestas fallidas fue publicada como solución. Las demás respuestas aceptadas de Qwen pasaron la auditoría completa. El criterio exigía recuperar al menos tantos aciertos autónomos como HYBRID, mejorar autonomía o reducir tokens, conservar calidad y no cometer errores autónomos. DISCRETA cedió un acierto autónomo y gastó más tokens que HYBRID. CONTINUA cometió uno de esos errores. **No se recomienda activar automáticamente ninguna variante.**

## Diagnóstico exploratorio posterior

Después de abrir la auditoría se reconstruyeron variantes con las respuestas públicas ya medidas. No constituyen nuevos ensayos independientes. La regla de versión retiene únicamente la versión vigente con propuesta pública válida y conserva el arbitraje de HYBRID. Las variantes de seis usan el orden de pruebas ya congelado. El control azar calcula la esperanza exacta sin reemplazo sobre el banco de la familia.

| Variante | Correctas | Autónomas correctas | Errores autónomos | Tokens |
|---|---:|---:|---:|---:|
| Solo vigencia tras validación común | 13 | 4 | 0 | 5862 |
| Tres sondeos priorizados | 11 | 5 | 2 | 4611 |
| Seis sondeos priorizados | 13 | 5 | 0 | 5492 |
| Veto de cambio y seis solo si la versión es incierta | 13 | 5 | 0 | 5492 |
| Seis sondeos al azar, esperanza | 10,02 | 5 | 2,98 | 4196 |

La regla de vigencia reprodujo la calidad, autonomía y tokens de DISCRETA. No hay evidencia aquí de que sus sondeos adicionales fueran imprescindibles para esa política. En cambio, al completar seis pruebas, la quinta refutó tanto el caso vacío como la arista negativa. Con revisión selectiva habría bastado comprobar las versiones inciertas. Es una hipótesis para una evaluación nueva, no una calibración validada. [Desglose](diagnostico/comparacion.csv) · [Sondeos por tarea](diagnostico/sondeos.csv)

## Instrumentación y límites

Qwen4-35B-A3B UD-IQ3_XXS local a 8192, semilla 71231, temperatura cero, hasta 768 tokens generados, dos propuestas y 100 segundos de inferencia por tarea, incluida la decisión. Se borró el contexto entre peticiones. Se observaron 19 llamadas físicas completas y 8870 tokens en dos sesiones. El intento interrumpido de la tarea 8 conserva su traza parcial, excluida de las cifras. Los contadores de entrada y generación coincidieron con prefill y decode, sin caché reportada. No hubo desglose de razonamiento.

| Sesión | Tareas | Llamadas físicas completas | Inferencia | CPU máxima | GPU máxima |
|---|---|---:|---:|---:|---:|
| Antes del corte | 1–7 | 9 | 121,94 s | 48 °C | 50 °C |
| Reanudación | 8–15 | 10 | 144,72 s | 97 °C | 75 °C |

La RAM residente máxima muestreada del motor fue 17.293 MiB y el pico de VRAM 3.334 MiB. La CPU llegó a 97 °C en la reanudación. Las temperaturas son máximos muestreados durante las llamadas completadas. No prueban estrangulamiento térmico. La sesión y la dificultad de los tickets cambiaron juntas. Evitar interpretar la latencia como una propiedad independiente del hardware.

Los tiempos incluyen selección, validaciones necesarias e inferencia, con pausas, arranque y auditoría excluidos. La construcción compartida de matrices costó 0,87 s y 279 evaluaciones sobre las 13 capacidades, aparte. No se amortizó el entrenamiento previo de V ni el diseño manual de contratos, indicadores y pruebas. La evidencia de versión es metadato experimental suministrado. No hay aún detección automática de todos los cambios a partir de código real. La reserva se creó tras sellar y se comprobó la separación de entradas. Se reprodujeron las matrices, rutas, aciertos, puntuaciones y costes de inferencia reutilizando las respuestas guardadas, sin repetir la generación.

[Telemetría de llamadas](diagnostico/llamadas.csv) · [Instante de aparición de la solución finalmente validada y finalización](diagnostico/tiempos.csv) · [Resumen completo](evaluacion/resumen.csv)

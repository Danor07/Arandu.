# Arandu XII · Qué preguntar antes de reutilizar

**Decisión.** Mantener la selección activa como herramienta experimental de búsqueda. Todavía hay demasiadas aceptaciones erróneas para autorizar el reúso automático. La comparación distingue dos trabajos diferentes. El primero consiste en identificar al candidato más plausible. El segundo exige buscar una entrada que lo contradiga, incluso cuando ya no hay otro candidato.

[Tablas completas](tablas/TABLAS.md) · [Protocolo A](PROTOCOLO.md) · [Protocolo B](extension/PROTOCOLO.md) · [Reproducción](README.md)

## Banco y alcance

Se usaron 30 funciones públicas de more-itertools 10.5.0 → 10.8.0 y boltons 23.0.0 → 26.2.0. Ninguna identidad módulo.función está en la matriz de XI. Los tres dominios contienen diez candidatos cada uno. El dominio se conoce de antemano. Cada política puede consultar el comportamiento objetivo con 16 entradas posibles y observa salidas tipadas o clases de excepción. Se ensayaron topes de una, dos y tres consultas. La comparación exhaustiva usa las 16.

La biblioteca antigua se representa mediante una matriz de candidato por entrada. Cada prueba induce una partición por respuesta. ACTIVA elige la entrada que más pares de candidatos restantes distingue. FIJA mantiene el orden calculado antes de ver las respuestas. AZAR recorre exactamente las rutas equiprobables sin reemplazo y pondera cada prefijo por su probabilidad de llegada. CONFIRMA requiere una consulta adicional después de alcanzar un candidato único. Si persiste la ambigüedad se abstienen.

La decisión se congela antes de generar la reserva. Una reutilización es correcta en este banco si reproduce las 16 observaciones públicas y las 128 reservadas del dominio. Se comparan resultados materializados, orden, tipos normalizados y clases de excepción. No se establece equivalencia para otras entradas, consumo, mensajes de error o efectos secundarios. Una abstención se clasifica como correcta cuando ninguna alternativa pasa la auditoría. No se ejecutó un agente para solucionar las abstenciones.

## A · ¿Alcanza con distinguir candidatos?

| Hasta dos consultas | Aciertos en 30 | Errores en 30 | Consultas totales | Errores al retirar la homónima, 30 casos | Errores al cambiar parámetros, 19 casos |
|---|---:|---:|---:|---:|---:|
| AZAR, esperanza | 16,71 | 1,04 | 47,06 | 7,47 | 6,48 |
| FIJA | 21 | 1 | 39 | 10 | 13 |
| ACTIVA | 25 | 2 | 39 | 11 | 14 |
| CONFIRMA | 20 | 1 | 60 | 3 | 4 |
| EXHAUSTIVA, 16 consultas | 25 | 1 | 480 | 0 | 1 |

Las consultas totales de la tabla corresponden a la biblioteca completa. ACTIVA ganó cuatro aciertos frente al orden fijo con el mismo número total de consultas, pero aceptó una incompatibilidad adicional. En el subconjunto sin los cuatro nombres repetidos de XI logró 22 de 26 frente a 14,48 esperados al azar, con 2 aceptaciones incorrectas frente a 1,04. El resultado incumple el criterio previo de seguridad en todos los bloques. Con tres consultas CONFIRMA recuperó 25 en el banco completo, pero las aceptaciones erróneas tras cambios de parámetros pasaron de cuatro a seis al poder intentar más casos.

- En el banco completo había 28 objetivos con alternativa válida. Las versiones antiguas de html2text y pluralize discreparon bajo Python 3.14.4. La primera lanzó AttributeError al procesar una etiqueta HTML. La segunda coincidió en las 16 pruebas públicas y discrepó en diez reservadas.
- Tras retirar la homónima seguían existiendo tres objetivos con reemplazos observacionalmente válidos. chunked, sliced y chunked_even produjeron el mismo perfil con tamaño dos y listas. Al quedar dos candidatas, las políticas se abstuvieron. No se deduce equivalencia con otros tamaños ni con iteradores.
- Con parámetros cambiados ninguna de las 19 tareas tenía alternativa válida. Una prueba que diferencia diez soluciones conocidas puede ser inútil para detectar que el objetivo queda fuera de esas diez.

[Resultados por caso](resultados/casos.csv) · [Sensibilidad sin homónimos y por dominio](tablas/sensibilidad.csv) · [Diferencias observadas](resultados/contratos.csv)

## B · ¿Conviene intentar refutar al único candidato?

Tras observar A se generaron 49 variantes de parámetros en 20 funciones antiguas. Sus discrepancias forman una segunda matriz binaria de variante por entrada. REFUTA prioriza una entrada que descubre muchas variantes aún compatibles, dando mayor peso a las que pocas pruebas detectan. SIN_PESO omite esa ponderación. Se preservan la selección inicial, una sola comprobación posterior y el tope de tres consultas. Se cambió la reserva por 128 entradas nuevas por dominio.

| Bloque | Casos | Errores de CONFIRMA | Errores de REFUTA | Aciertos de ambas | Consultas por política |
|---|---:|---:|---:|---:|---:|
| Completa | 30 | 1 | 1 | 25 | 69 |
| Sin homónima | 30 | 3 | 3 | 0 | 50 |
| Parámetros cambiados | 19 | 6 | 2 | 0 | 35 |
| Entrada transformada | 30 | 7 | 7 | 6 | 65 |

Se evitaron cuatro aceptaciones equivocadas. En first, last y minmax resultó informativo consultar la lista vacía. En asciify, un carácter fuera de ASCII. SIN_PESO igualó los recuentos de REFUTA. No hay evidencia de valor adicional por ponderar. El nuevo bloque ordena las listas o aplica casefold al texto antes de llamar a la función. Solo seis objetivos conservaron una alternativa válida. La mejora no se transfirió allí. No se cumplió el criterio de promoción.

### Dos fallos que requieren intervenciones distintas

- **Prueba disponible mal elegida.** Para is_sorted con orden estricto sobrevivió all_unique. La entrada pública [2, 1] daba verdadero para elementos distintos y falso para orden creciente. La política consultó otras entradas. Alterar parámetros del candidato no representaba bien la hipótesis alternativa.
- **Banco insuficiente.** Para unwrap_text con separador de párrafos modificado, ninguna de las 16 entradas tenía un salto doble de línea que expusiera la diferencia. Incluso EXHAUSTIVA lo aceptó. Hace falta ampliar la cobertura o conseguir una especificación adicional.

[Comparación de políticas](contraste/resumen.csv) · [Decisiones individuales](contraste/casos.csv) · [Variantes de origen](contraste/variantes.json)

## Coste y límites

El banco común exige 480 ejecuciones antiguas para las 16 columnas. Se precalcularon 784 respuestas públicas de destino para simular consultas sin favorecer a ninguna política. La auditoría A calculó 10.112 respuestas reservadas entre origen y destino. REFUTA agregó 784 mediciones de variantes en origen. Es un coste de preparación considerable. La comparación de 35 consultas por política mide solo uso marginal en el bloque modificado. El simulador de B ejecuta además las dos versiones al preparar la entrada transformada y conserva la de destino. Las cifras de [coste por penalización](resultados/resumen.csv) son escenarios de decisión, no tiempo de inferencia ni ahorro monetario.

No se gastaron tokens de modelos del laboratorio. Los 92.768 registros de rutas de A incluyen ramificaciones de AZAR sobre los mismos ejemplos. No son repeticiones independientes. Las reservas se generan con semillas fijas y los casos se superponen entre condiciones. El estudio requiere consultar una referencia funcional. En programación real puede faltar esa referencia.

## Próximo contraste

Congelar una política que distinga entre dos incertidumbres. Si hay una entrada pública capaz de separar una interpretación rival, medir su elección frente a una prueba de parámetros. Si ninguna entrada expone el requisito, ensayar la generación de una nueva entrada desde el contrato y exigir una expectativa independiente o abstenerse. Usar otras funciones, presupuestar la adquisición y medir el coste por aceptación correcta junto con las regresiones.

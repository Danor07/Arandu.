# Fase X · Decidir antes de inferir

Piloto local sin inferencia. La unidad es la función. No se ajustan umbrales con los resultados. Los resultados históricos ya son conocidos, por lo que el análisis de VIII y IX es descriptivo. No se mezclan propuestas de Qwen con cuerpos históricos de autores humanos.

## A. Retrospectiva emparejada

Tomar las 10 tareas de VIII y 8 de IX con la primera propuesta de origen admitida por ejemplos, antes de reparaciones. FRESH siempre regenera. REUSE reutiliza si hay memoria y si no regenera. VERIFY repite los ejemplos de destino, recurre a FRESH si rechazan. TRIAGE distingue conflicto (regenerar), evidencia escasa (menos de dos ejemplos ejecutados, investigar) y evidencia restante (reutilizar). Es un umbral exploratorio, no una garantía. Si no hay memoria, usa FRESH. Los ejemplos incluyen sentencias auxiliares, así que su recuento es una aproximación. No se imputan éxitos ni costes de investigar. Los costes de adquisición están hundidos en esta comparación.

Separar error de reutilización (falla la suite) de regresión (FRESH sí la resolvía). Registrar dónde fallan ambos. Comparar políticas completas por aciertos, tokens y segundos de validación. Criterio previo de interés para VERIFY frente a REUSE: evitar al menos una regresión sin aumentar los fallos en ningún repositorio y ahorrar al menos 25 % de los tokens agregados frente a FRESH. Para TRIAGE informar intervalo de aciertos y casos pendientes, no declarar victoria por abstenerse. Analizar aparte los parches de IX sin contar dos veces el mismo intento.

## B. Muestra adicional sin modelo

Boltons 23.0.0 → 26.2.0. Funciones públicas comunes de mathutils, iterutils y timeutils con prefijo de test coincidente en destino. Se vieron nombres, firmas y cantidad de ejemplos al seleccionar. Trasplantar solo el cuerpo viejo al módulo destino y ocultar la solución nueva al selector. Conservar la documentación vigente. Congelar decisiones antes de ejecutar pytest. Verificar referencia verde, máscara roja y cantidad de pruebas comparable. Registrar exclusiones. Sin resultados FRESH de estas tareas.

Comparar firma sola, firma más ejemplos ejecutables, y una política que investiga si los ejemplos no detectan una mutación localizada. Primera mutación reproducible por orden de línea: invertir un comparador de frontera o igualdad, o negar un if. Aplicar a los cuerpos con firma compatible y ejemplos aprobados. Una mutación superviviente es señal de incertidumbre, no prueba de defecto. Sin mutación disponible se conserva la ruta de ejemplos. La firma distinta invalida la aplicación directa y remite a investigación; si la firma coincide pero fallan ejemplos se sugiere reparación. Medir falsos positivos y oportunidades perdidas. Hipótesis: el control adicional es útil si evita una reutilización fallida y bloquea como máximo una correcta adicional. No extrapolar de cuerpos históricos a propuestas de un modelo. No decidir en función del corrector.

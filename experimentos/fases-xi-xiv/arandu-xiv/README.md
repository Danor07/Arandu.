# XIV · Integración experimental de HYBRID y las matrices

[Informe](INFORME.md) · [Protocolo](PROTOCOLO.md) · [Resumen](evaluacion/resumen.csv) · [Resultados](evaluacion/resultados.jsonl) · [Mapa local](mapa.html)

Para repetir la evaluación seguí la [guía de verificación](../README.md). El proceso utiliza las 13 [capacidades](capacidades.json) del bloque 5 de la fase V y verifica cada cuerpo por su huella. Incluye los generadores, el ensamblador y el corrector de las fases IV y V necesarios para el piloto.

1. `matrices.py` obtiene perfiles y selecciona sondeos con las reglas de XII y XIII.
2. `decidir.py` lee las respuestas congeladas en `qwen/` y la evidencia pública, y sella las rutas. Se conserva la segunda tentativa de la tarea 8 tras interrumpirse la primera.
3. `auditar.py` comprueba el sello y forma 24 entradas reservadas por tarea. Para la tarea 13 informa también el caso público de ventana vacía.
4. `pruebas.py` contrasta presupuestos, aciertos, errores y separación. `diagnostico.py` reproduce el análisis exploratorio de seis sondeos, posterior a la evaluación principal.

La edición pública sustituye el arranque del motor y el acceso al almacén original por archivos locales. El aislamiento con Bubblewrap es obligatorio. La [configuración de arranque](qwen/configuracion.json) conserva nombres de archivo sin rutas de la máquina. La temperatura de muestreo de cada solicitud fue cero, con semilla 71231. Las 19 llamadas completadas se compartieron cuando coincidieron las solicitudes. Quedan fuera los registros del sistema, la caché y los pesos del modelo.

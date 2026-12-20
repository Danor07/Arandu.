# XIII · Defectos y condiciones

[Informe](INFORME.md) · [Mapa local](mapa.html) · [Sensibilidad](EXTENSION.md) · [Recurrencia](RECURRENCIA.md)

Los controles iniciales se interrumpieron en bucketsort y flatten. Se conservan sus órdenes para compararlos con el definitivo. La copia pública incluye resúmenes de sensibilidad y los datos de recurrencia.

[Cómo verificar los resultados sin conexión](../README.md) · [Protocolo](PROTOCOLO.md)

Los programas de adquisición documentan el entorno original. La verificación pública usa los datos congelados de esta carpeta.

## Lectura de las trazas

- final/matriz.csv tiene exposiciones y recuentos. final/incidencia.csv contiene la diferencia de tasas en escala de −1 a 1. La vista incluye solo las columnas aplicables a cada dominio.
- final/entradas.json organiza por dominio los 16 ejemplos iniciales, los 96 de ajuste, los 64 adicionales y los 128 de reserva. Los índices del selector empiezan en cero sobre los 16 iniciales o la concatenación de 16 y 64. final/orden.json se congela antes de producir final/quix.json y final/evaluacion.json.
- final/modelos.json conserva los árboles por comparación y el conteo de desacuerdos. final/historial.json contiene las etiquetas de ajuste. final/adquisicion.json y final/evaluacion.json guardan respuesta antigua, nueva y nueva tras transformar.
- En caja.py se normalizan dominios, resultados y excepciones. El límite por llamada es de 50.000 líneas ejecutadas. La referencia corregida se comprueba con un segundo oráculo. Una referencia inválida interrumpe el banco.
- contraste usa los mismos programas con entradas nuevas. recurrencia contiene las respuestas comparadas por semilla para los 79 contratos originales y puntúa las 42 filas con señal previa. La columna alcanzable indica si quedaba algún ejemplo capaz de exponer esa diferencia.

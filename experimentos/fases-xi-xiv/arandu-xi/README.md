# XI · Perfiles de comportamiento

[Informe](resultados/INFORME.md) · [Mapa local](resultados/mapa.html) · [Fuentes](resultados/fuentes.json)

[Cómo verificar los resultados sin conexión](../README.md) · [Protocolo](PROTOCOLO.md)

Los programas de adquisición documentan el entorno original. La verificación pública usa los datos congelados de esta carpeta.

## Lectura

- Las matrices politicas-* representan tareas por estrategia. 1 indica éxito completo, −1 fallo y ? brazo ausente o abstención. Los 338 registros proceden de seis bancos seleccionados. No son el inventario completo del laboratorio.
- propiedades-X usa la expresión parametrizada y el valor esperado como identificador de propiedad. observaciones-X distingue casos sin oráculo de casos sin ensayo. La coexistencia de pruebas sobre una fila no garantiza cobertura exhaustiva.
- matriz.csv representa funciones oficiales por observación, bajo parámetros de sondas.py. Los ceros solo indican predicados no aplicables. ? refleja discordancia entre lotes o una segunda llamada no evaluable. Un signo positivo describe estos ejemplos. Trazas y exclusiones explican el dominio y los resultados. Las listas, tuplas e iteradores se normalizan a listas hasta 512 elementos por nivel. Los diccionarios normalizan sus claves a texto. La normalización puede borrar diferencias.
- Forma mide si el resultado original es un iterador, si se materializa como escalar o si contiene secuencias anidadas. Consumo mide aceptación de un iterador instrumentado, cero elementos leídos al retorno y lectura inferior al total tras pedir el primer elemento o al retorno si ya se materializó. No mide tiempo ni memoria. Fronteras comprueba salida materializable al recibir vacío, una unidad y texto. Transformación compara longitud, igualdad tras invertir la entrada, subsecuencia de enteros y estabilidad tras una segunda aplicación. Una excepción se registra, sin afirmar si el contrato la exige.
- El vecino textual usa coseno de conteos de palabras. El vecino por incidencia solo usa signos conocidos fuera de la familia oculta. Las predicciones se suavizan sumando un positivo y un negativo, con frecuencia marginal cuando no hay vecinos usables. La referencia uniforme pronostica 0,5. La selección de grupos cerrados se limita a desarrollo. Se listan miembros externos por separado mediante el prefijo toolz. Los grupos exploran estructura y no alimentan la evaluación.
- Se mantienen separados los resultados de funciones oficiales, la evaluación de cuerpos entre versiones y el análisis retrospectivo de propuestas de Qwen. El contrato público y la corrección de una propuesta nueva siguen requiriendo validación propia.

# Fase VIII · Protocolo previo

Diez funciones reales de more-itertools, módulo recipes. Se enmascara su cuerpo, conservando firma, documentación e imports. Dos versiones públicas fijadas por commit, 10.5.0 para adquirir y 10.8.0 para evaluar. Se eligieron cinco contratos estables y cinco con cambios documentales o de firma tras inspeccionar diferencias. No se pretende una muestra aleatoria ni independencia entre versiones.

## Reglas congeladas

* Extraer automáticamente firma y ejemplos ejecutables de cada docstring con AST y doctest. La evidencia puede estar incompleta. Si faltan ejemplos se rechaza la publicación. Se repiten los ejemplos con la nueva versión antes de reutilizar. La clave incluye el símbolo y la firma. Ante cambio de firma se invalida incluso si algún ejemplo pasa. Se preserva el original.
* Qwen4 local, 8192 de contexto, temperatura cero, semilla del laboratorio, sin caché entre solicitudes, una llamada por ticket y versión, máximo 384 tokens y 100 s. Alternar el orden en la segunda versión. Sin arreglos manuales. Congelar las propuestas antes de ejecutar las suites de evaluación. No usar resultados de estas suites para adquirir, seleccionar, cambiar ni detener.
* FRESH vuelve a generar. BLIND reutiliza cualquier candidato publicado y ante ausencia usa FRESH. STRICT invalida también por cualquier cambio de documentación. CHECKED acepta la misma firma si los ejemplos vigentes pasan. STRICT y CHECKED recurren a FRESH si no pueden reutilizar. Las cuatro políticas comparten exactamente las mismas propuestas congeladas cuando requieren inferencia. Son simulaciones emparejadas con costes registrados, no cuatro ejecuciones independientes.
* Validar en copias aisladas con las clases unittest originales. Verificar original verde y máscara roja. Exigir clase completa sin fallos. Contar por separado aciertos, regresiones respecto a FRESH, aciertos recuperados, reusos, fallos de ejemplos, tokens, adquisición, revalidación y coste marginal. La validación final independiente queda fuera del coste operativo. Los tiempos de adquisición incluyen inferencia y comprobación pública. Informar amortización con y sin el coste de generar la versión anterior.

## Decisión

Una política es prometedora si ahorra al menos 25 % de tokens en evaluación sin perder ningún ticket que resuelve FRESH. Desglosar estables y modificados. Para llamar consistente a la mejora exigir cero regresiones y ahorro en ambos grupos. Los fallos quedan registrados. No ampliar la matriz buscando un ganador. El objetivo es restaurar funciones conocidas entre versiones, sin afirmar transferencia a funciones inéditas. Una prueba adicional de cobertura puede usar mutantes después de congelar las decisiones.

# Control adicional de integridad

Control posterior estático. Dos fuentes locales, todos los fragmentos de propiedades con tipo explícito, deduplicados por fuente. Se comprueba igualdad estructural, no equivalencia semántica. Sobre cada fragmento se omite type y su huella. Contrastamos inventario parcial, huella completa vigente con y sin fuente, y huella antigua que coincide con el fragmento dañado. Criterio fijado antes de ejecutar: restaurar todos con fuente íntegra y abstenerse en todos sin ella si la huella es vigente.

| Fuente | Fragmentos | Aperturas con inventario parcial | Restaurados | Abstenciones sin fuente | Aperturas con huella obsoleta |
|---|---:|---:|---:|---:|---:|
| kpluginmetadata.schema.json | 4 | 4 | 4 | 4 | 4 |
| setuptools.schema.json | 29 | 29 | 29 | 29 | 29 |

La referencia se generó antes de la omisión. Se busca por contenido sobre una colección que contiene el original. La prueba verifica integridad de fragmentos y no resuelve referencias externas ni autentica la vigencia del inventario. No se invocó a Qwen.

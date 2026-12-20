# Arandu

Arandu es una memoria local para agentes de programación. Guarda la actividad de cada sesión en SQLite y permite consultar qué pasos funcionaron, cuáles fallaron y qué evidencia sostiene la solución vigente para un objetivo.

**Estado experimental.** El programa registra y recupera antecedentes. La decisión automática de reutilizar código, verificarlo o pedir una solución nueva sigue en el [laboratorio](experimentos/README.md).

[Comandos](codigo/COMANDOS.md) · [Referencia técnica](codigo/README.md) · [Seguridad](SECURITY.md) · [Hoja de ruta](HOJA-DE-RUTA.md)

## Instalar en Linux

Necesitás Git, Rust estable con Cargo y un compilador C. SQLite se compila con el proyecto. En Ubuntu podés instalar las herramientas de compilación con `sudo apt install build-essential git`. El [instalador de Rust](https://rustup.rs/) incluye Cargo.

```bash
git clone https://github.com/Danor07/Arandu..git arandu
cd arandu
cargo install --path codigo --locked
arandu
command -v msp
```

El nombre del repositorio termina en punto. Por eso aparecen dos puntos antes de `git` en la URL. Se instalan dos binarios. `arandu` ofrece los comandos cortos y los hooks invocan `msp`. Ambos deben estar en el PATH del proceso que los usa.

## Probar con una memoria aislada

Abrí una terminal de prueba. Estos pasos usan dos carpetas temporales, una para los datos y otra para el proyecto. La sesión de ejemplo permite comprobar la configuración sin abrir un agente.

```bash
export MSP_RAIZ="$(mktemp -d)"
cd "$(mktemp -d)"
arandu init
arandu new ejemplo
```

Copiá el valor de `memoria_id` de la última respuesta y reemplazá `ID` en la primera línea.

```bash
arandu use ID --record
arandu start -s demo
arandu status -s demo
```

El campo `modo` debe decir `solo_registro`. El agente necesita un adaptador para enviar eventos. Cerrá la terminal de prueba al terminar para dejar de usar esa raíz temporal. Las carpetas permanecen en disco hasta su limpieza.

## Elegir qué se registra

| Modo | Guarda nuevos eventos del chat | Ofrece antecedentes |
|---|---|---|
| Apagada | No | No |
| Solo registro | Sí | No |
| Memoria activa | Sí | Sí |

**Una sesión nueva hereda el modo predeterminado del proyecto si existe.** Sin predeterminado ni vínculo explícito empieza apagada. Cambiar el predeterminado deja intactas las sesiones existentes. En la terminal, desde la raíz registrada, podés quitarlo con `arandu --control proyecto-predeterminado --raiz . --quitar`.

Los mensajes y resultados de herramientas pueden contener información sensible. Las bases se guardan sin cifrado propio. Revisá [qué puede salir del equipo a través del agente](SECURITY.md) antes de activar una memoria en un proyecto real.

## Usar con Claude Code

Con `msp` en el PATH, desde la raíz de la copia descargada podés cargar el plugin solo para esa sesión con `claude --plugin-dir "$PWD/codigo/claude-plugin"`. Para instalarlo desde el catálogo consultá la [guía de integración](codigo/README.md#instalación).

Con la carpeta registrada como proyecto, enviá cada orden por separado. Si empezás desde cero, usá `arandu init` y luego `arandu new ejemplo` en el chat para obtener un ID en ese entorno.

| Orden en el chat | Efecto |
|---|---|
| `arandu status` | Consulta el modo y la memoria de este chat. |
| `arandu memories` | Lista las memorias disponibles. |
| `arandu record ID` | Enciende una sesión apagada en solo registro. |
| `arandu use ID` | Enciende una sesión apagada con registro y recuperación. |
| `arandu mode record` | Cambia una sesión encendida a solo registro. |
| `arandu mode active` | Habilita la recuperación en una sesión encendida. |
| `arandu off` | Detiene la captura y recuperación futuras en este chat. |

En la **terminal**, `arandu use ID` cambia el predeterminado del proyecto. En el **chat** afecta a la sesión actual. Si ya está encendida, repetir `use` o `record` con el mismo ID conserva su modo. Para cambiarlo usá `mode`. Para vincular otra memoria, abrí un chat nuevo. Apagar la captura conserva los registros anteriores y el contexto ya recibido.

## Resultados y límites

En el [piloto de la fase XIV](experimentos/fases-xi-xiv/arandu-xiv/INFORME.md), la política discreta y Qwen sin memoria resolvieron 13 de 15 tareas sintéticas. La política discreta usó un 32,1 % menos de tokens y resolvió cuatro tareas sin inferencia. Ninguna alternativa cumplió todos los criterios para sustituir a HYBRID. Falta medir el efecto sostenido en proyectos reales.

Podés [comprobar los resultados sin descargar modelos](experimentos/fases-xi-xiv/README.md), consultar el [diseño histórico](docs/diseno/README.md) o [contribuir](CONTRIBUTING.md).

Licencia [Apache-2.0](LICENSE) · [Avisos](NOTICE)

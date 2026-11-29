# Arandu: Memory of Dynamic Solutions

Una memoria local para agentes de programación. Registra lo que el agente hace, reconoce qué secuencias de pasos llegaron a un resultado comprobado y, la próxima vez que aparece el mismo objetivo, le ofrece la que sigue funcionando.

*Arandu* es «sabiduría» en guaraní: el conocimiento que viene de la experiencia.

> **Estado: experimental.** Funciona y tiene más de 300 pruebas, pero todavía no se usó de forma sostenida en proyectos reales. Las reglas que deciden qué solución se ofrece están medidas sólo con datos sintéticos. No lo uses donde un antecedente equivocado tenga consecuencias.

## Qué hace

- **Captura sin filtrar.** Guarda en SQLite, en tu máquina, los eventos que el host expone: prompts, llamadas a herramientas, resultados. Nada sale a la red.
- **Episodios.** Cada objetivo con su secuencia de pasos y su resultado (pasó o falló) es un episodio. De la secuencia queda la versión mínima que llegó al resultado.
- **Solución vigente.** Entre las secuencias que resolvieron un mismo tipo de objetivo, compiten por éxitos y fallos recientes. La que pierde se archiva; nunca se borra.
- **Fallos tardíos.** Si un arreglo posterior señala, con `git blame`, al commit que hizo un episodio, podés confirmarlo y eso le resta evidencia.
- **Varios hosts.** Claude Code está probado. Codex, OpenCode y modelos locales tienen adaptador, sin probar contra el host real.
- **Colaboración entre agentes.** Canales de mensajes, proyectos con varias carpetas y roles con procedimiento escrito.

Cada chat nace **apagado**: instalar Arandu no captura nada hasta que vos vinculás una memoria.

## Inicio rápido

Se desarrolla y se prueba en Linux (la CI corre en Ubuntu). Hace falta Rust estable y un compilador de C: SQLite se compila con el proyecto, no hay que instalar nada más.

```bash
sudo apt install build-essential git curl          # Ubuntu o Debian
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
. "$HOME/.cargo/env"

git clone https://github.com/Danor07/arandu-publico
cd arandu-publico
cargo install --path codigo --locked               # deja arandu y msp en ~/.cargo/bin
arandu                                             # lista las órdenes
```

Son dos binarios del mismo programa: `arandu`, que acepta las órdenes cortas, y `msp`, el nombre anterior, que usan los hooks. Si `arandu` no aparece, `~/.cargo/bin` no está en el `PATH`: abrí una terminal nueva o repetí `. "$HOME/.cargo/env"`.

Los scripts `.ps1` de `codigo/` son demostraciones de las primeras entregas, escritas para PowerShell en Windows. No hacen falta para instalar ni para usar Arandu; en Linux lo mismo se comprueba con `cargo test --locked --all-targets` desde `codigo/`.

## Órdenes cortas

Como git: un verbo, y el proyecto y la memoria salen de la carpeta donde estás.

```bash
cd mi-proyecto
arandu init                  # registra esta carpeta como proyecto
arandu new mi-memoria        # crea una memoria y muestra su ID
arandu use ID --record       # la deja como predeterminada del proyecto, en solo registro
arandu best "compilar el módulo"   # la solución vigente para ese objetivo
arandu goals                 # todos los tipos de objetivo del proyecto
arandu blame                 # rastrea el último commit como arreglo de un error
arandu say "Guion listo" -s mi-chat   # deja un mensaje en el canal del proyecto
arandu inbox -s otro-chat             # lee lo pendiente
```

`arandu` sin argumentos lista todas, y [`codigo/COMANDOS.md`](codigo/COMANDOS.md) las recorre con ejemplos. Las que hablan de un chat necesitan saber cuál: `-s SESION` o la variable `ARANDU_SESSION`.

## Instalarlo en Claude Code

Con el binario ya en el `PATH` (el `cargo install` de arriba; `which msp` tiene que responder), desde un chat:

```text
/plugin marketplace add Danor07/arandu-publico
/plugin install arandu@arandu
```

Abrí una sesión nueva para que cargue. Instalar no activa nada: cada chat nace apagado. Si ya lo tenías instalado, actualizá las dos partes: `cargo install --path codigo --locked`, y en el chat `/plugin marketplace update arandu` seguido de `/plugin update arandu@arandu`.

Claude Code tiene que arrancar con `~/.cargo/bin` en su `PATH`: los hooks llaman a `msp` por su nombre. Lanzado desde una terminal donde `which msp` responde, funciona. Si lo abrís desde otro lado y los hooks dan error, cerrá la sesión del escritorio y volvé a entrar (rustup agrega la ruta en `~/.profile`).

Dentro del chat, las órdenes son las mismas palabras, y sólo valen si las tipeás vos:

```text
arandu new mi-memoria       crea una memoria y muestra su ID
arandu init                 registra la carpeta actual como proyecto
arandu record ID            enciende en «solo registro»: captura, no ofrece nada
arandu use ID               enciende la memoria activa: captura y ofrece antecedentes
arandu status
arandu off
arandu help                 la lista completa
```

El mensaje tiene que ser la orden y nada más: «arandu use me parece bien» es conversación, no una orden. También están como comandos con barra (`/arandu:use ID`, con autocompletado) y con prefijo (`arandu:: use ID`, o el anterior `msp:: usar ID`).

Empezá por `record`: junta datos sin cambiar lo que hace el agente.

## Documentación

| Documento | Para qué |
|---|---|
| [`codigo/COMANDOS.md`](codigo/COMANDOS.md) | Todos los comandos cortos, con ejemplos. |
| [`codigo/README.md`](codigo/README.md) | Referencia técnica completa: contrato de eventos, esquema, reglas y sus límites. Es largo y está ordenado por entrega. |
| [`HOJA-DE-RUTA.md`](HOJA-DE-RUTA.md) | Qué está hecho, qué falta y qué queda por decidir. |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | Cómo proponer cambios y qué pruebas se piden. |
| [`SECURITY.md`](SECURITY.md) | Qué protege, qué no, y cómo avisar de un problema. |
| `erd-y-esquema-fisico.md`, `mecanismo-aprendizaje-v1.md` | Diseño normativo del esquema y del mecanismo. |
| Los demás `.md` de la raíz | Antecedentes de investigación; no rigen la implementación. |

## Lo que todavía no es cierto

- **No está demostrado que mejore los resultados.** Falta la comparación con uso real entre memoria encendida y apagada.
- **«Mismo objetivo» es «mismas palabras».** No hay comprensión semántica, y esa regla no se evalúa.
- **La CLI no autentica a quien la invoca.** Cualquier proceso local con acceso a la carpeta de datos puede actuar como otro chat.
- **La memoria puede reforzarse a sí misma:** ofrece una solución, se la sigue, y eso cuenta como evidencia. Se mide (`urna` en `vigente-consultar`), todavía no se corrige.

## Licencia

Apache-2.0. Ver [`LICENSE`](LICENSE) y [`NOTICE`](NOTICE).

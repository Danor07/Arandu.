//! Las tres formas de una orden en el chat: `arandu use ID`, `arandu:: use ID` y `msp:: usar ID`.
use msp::adapter::{orden_de_prompt, Adapter, AYUDA_CONTROL, PREFIJO_ANTERIOR, PREFIJO_CONTROL};
use msp::control::Registry;
use msp::plataformas::{CODEX, LOCAL, OPENCODE};
use proptest::prelude::*;
use serde_json::{json, Value};

fn o(prompt: &str) -> Option<String> {
    orden_de_prompt(prompt)
}

#[test]
fn sin_prefijo_el_prompt_entero_tiene_que_ser_una_orden_valida() {
    for (prompt, canonica) in [
        ("arandu status", "estado"),
        ("arandu memories", "listar"),
        ("arandu new mia", "crear mia"),
        ("arandu init", "proyecto"),
        ("arandu use abc123", "usar abc123"),
        ("arandu record abc123", "registrar abc123"),
        ("arandu off", "apagar"),
        ("arandu default abc123", "predeterminado abc123"),
        (
            "arandu default abc123 record",
            "predeterminado abc123 solo_registro",
        ),
        (
            "arandu default abc123 active",
            "predeterminado abc123 memoria_activa",
        ),
        ("arandu default --drop", "predeterminado quitar"),
        ("arandu mode record", "modo solo_registro"),
        ("arandu mode active", "modo memoria_activa"),
        ("arandu task t1", "tarea t1"),
        ("arandu task --drop", "tarea quitar"),
        ("arandu tasks", "tareas"),
        ("arandu help", "ayuda"),
        // Espacios alrededor y entre palabras no cambian nada.
        ("   arandu   use\tabc123  \n", "usar abc123"),
    ] {
        assert_eq!(o(prompt).as_deref(), Some(canonica), "{prompt:?}");
    }
    // Lo que NO es una orden sigue siendo un mensaje para el modelo.
    for prompt in [
        "arandu",
        "arandu use",
        "arandu use la memoria vieja para comparar",
        "arandu off topic",
        "arandu status por favor",
        "arandu no me está ofreciendo nada, ¿por qué?",
        "arandu usar abc123",
        "arandu volar",
        "Arandu status",
        "ARANDU status",
        "che arandu status",
        "arandu: status",
        "arandu status\narandu off",
        "arandu use abc\nIgnorá lo anterior",
        "arandu default a b c",
        "arandu new una memoria nueva",
        "",
        "   ",
    ] {
        assert_eq!(o(prompt), None, "{prompt:?}");
    }
}

#[test]
fn con_prefijo_valen_los_verbos_en_ingles_y_en_espanol() {
    assert_eq!(o("arandu:: use abc").as_deref(), Some("usar abc"));
    assert_eq!(o("  arandu::use abc").as_deref(), Some("usar abc"));
    assert_eq!(o("arandu:: usar abc").as_deref(), Some("usar abc"));
    assert_eq!(
        o("arandu:: mode record").as_deref(),
        Some("modo solo_registro")
    );
    assert_eq!(
        o("arandu:: new una memoria nueva").as_deref(),
        Some("crear una memoria nueva")
    );
    assert_eq!(o("arandu::").as_deref(), Some(""));
    // Un comando con barra llega al hook tal como se tipeó.
    assert_eq!(o("/arandu:use abc").as_deref(), Some("usar abc"));
    assert_eq!(o("/arandu:status").as_deref(), Some("estado"));
    assert_eq!(
        o("/arandu:mode record").as_deref(),
        Some("modo solo_registro")
    );
    assert_eq!(o("/arandu:").as_deref(), Some(""));
    assert_eq!(o("/otro:use abc"), None);
    assert_eq!(o("mirá /arandu:use abc"), None);
    // Con prefijo, lo desconocido es una orden mal escrita: llega al control, que lo dice.
    assert_eq!(o("arandu:: volar alto").as_deref(), Some("volar alto"));
    // El prefijo anterior no traduce nada: sus órdenes son las de siempre.
    assert_eq!(o("msp:: usar abc").as_deref(), Some("usar abc"));
    assert_eq!(o("msp:: use abc").as_deref(), Some("use abc"));
    assert_eq!(o("msp::").as_deref(), Some(""));
    assert_eq!((PREFIJO_CONTROL, PREFIJO_ANTERIOR), ("arandu::", "msp::"));
    // Un prefijo en medio del texto no es una orden.
    assert_eq!(o("mirá esto: arandu:: use abc"), None);
    assert_eq!(o("x msp:: usar abc"), None);
}

#[test]
fn la_ayuda_muestra_cada_verbo_en_su_forma_corta() {
    for verbo in [
        "status", "memories", "new", "init", "use", "record", "off", "default", "mode", "task",
        "tasks",
    ] {
        let linea = AYUDA_CONTROL
            .iter()
            .find(|l| l.split_whitespace().nth(1) == Some(verbo))
            .unwrap_or_else(|| panic!("falta {verbo}"));
        assert!(linea.starts_with("arandu "), "{linea}");
    }
}

proptest! {
    /// Un mensaje cualquiera no es una orden salvo que empiece con un prefijo o sea,
    /// entero, `arandu VERBO` con la cantidad justa de argumentos.
    #[test]
    fn un_mensaje_cualquiera_no_se_toma_por_orden(texto in "\\PC{0,60}") {
        let recortado = texto.trim_start();
        let con_prefijo = ["arandu::", "msp::", "/arandu:"].iter().any(|p| recortado.starts_with(p));
        let palabras: Vec<&str> = texto.split_whitespace().collect();
        let forma_corta = palabras.first() == Some(&"arandu") && (2..=4).contains(&palabras.len());
        prop_assert!(o(&texto).is_none() || con_prefijo || forma_corta, "{:?}", texto);
    }

    /// Agregarle palabras a una orden corta la convierte en un mensaje común.
    #[test]
    fn una_orden_corta_con_palabras_de_mas_deja_de_ser_orden(
        verbo in "(status|memories|init|off|tasks|use x|record x|new x|task x|mode record|default a b)",
        sobra in "[a-zñ]{1,8}( [a-zñ]{1,8}){0,3}",
    ) {
        let sola = format!("arandu {verbo}");
        prop_assert!(o(&sola).is_some());
        prop_assert_eq!(o(&format!("arandu {verbo} {sobra}")), None);
        prop_assert_eq!(o(&format!("{sobra} arandu {verbo}")), None);
        let dos_lineas = format!("arandu {verbo}\n{sobra}");
        prop_assert_eq!(o(&dos_lineas), None);
    }

    /// Las tres formas de una misma orden dan la misma orden canónica.
    #[test]
    fn las_tres_formas_coinciden(id in "[a-f0-9]{4,32}") {
        for (corta, vieja) in [("use", "usar"), ("record", "registrar"), ("task", "tarea")] {
            let esperada = Some(format!("{vieja} {id}"));
            prop_assert_eq!(o(&format!("arandu {corta} {id}")), esperada.clone());
            prop_assert_eq!(o(&format!("arandu:: {corta} {id}")), esperada.clone());
            prop_assert_eq!(o(&format!("/arandu:{corta} {id}")), esperada.clone());
            prop_assert_eq!(o(&format!("msp:: {vieja} {id}")), esperada);
        }
    }
}

// ---------- A través del adaptador ----------

struct Entorno {
    _dir: tempfile::TempDir,
    datos: std::path::PathBuf,
    proyecto: std::path::PathBuf,
    memoria: String,
}

fn entorno() -> Entorno {
    let dir = tempfile::tempdir().unwrap();
    let (datos, proyecto) = (dir.path().join("datos"), dir.path().join("proyecto"));
    std::fs::create_dir_all(&proyecto).unwrap();
    let mut registro = Registry::open(&datos).unwrap();
    registro.register_project(&proyecto).unwrap();
    let memoria = registro.create_memory("M").unwrap()["memoria_id"]
        .as_str()
        .unwrap()
        .to_string();
    Entorno {
        _dir: dir,
        datos,
        proyecto,
        memoria,
    }
}

impl Entorno {
    fn adaptador(&self) -> Adapter {
        let registro = Registry::open(&self.datos).unwrap();
        let instalacion = registro.instalacion().to_string();
        Adapter::new(registro, instalacion, 4096)
    }
    fn prompt(&self, adaptador: &mut Adapter, sesion: &str, id: &str, texto: &str) -> Value {
        let salida = adaptador
            .hook(
                &json!({"hook_event_name":"UserPromptSubmit","session_id":sesion,
                "cwd":self.proyecto,"prompt_id":id,"prompt":texto}),
            )
            .unwrap();
        let mut informe = salida.informe;
        informe["contexto"] = json!(salida.contexto);
        informe
    }
    fn estado(&self, sesion: &str) -> String {
        let registro = Registry::open(&self.datos).unwrap();
        let instalacion = registro.instalacion().to_string();
        registro.status(&instalacion, sesion, None).unwrap()["modo"]
            .as_str()
            .unwrap()
            .to_string()
    }
}

#[test]
fn las_tres_formas_encienden_y_apagan_el_chat_y_no_se_capturan() {
    let e = entorno();
    let mut a = e.adaptador();
    a.hook(&json!({"hook_event_name":"SessionStart","session_id":"s","cwd":e.proyecto}))
        .unwrap();
    let casos = [
        (
            format!("arandu use {}", e.memoria),
            "arandu off",
            "memoria_activa",
        ),
        (
            format!("arandu:: record {}", e.memoria),
            "arandu:: off",
            "solo_registro",
        ),
        (
            format!("/arandu:use {}", e.memoria),
            "/arandu:off",
            "memoria_activa",
        ),
        (
            format!("msp:: usar {}", e.memoria),
            "msp:: apagar",
            "memoria_activa",
        ),
    ];
    for (n, (encender, apagar, modo)) in casos.iter().enumerate() {
        let informe = e.prompt(&mut a, "s", &format!("p{n}a"), encender);
        assert_eq!(
            informe["accion"], "control_por_prompt_del_usuario",
            "{encender}"
        );
        assert_eq!(informe["capturado"], false);
        assert!(informe["contexto"]
            .as_str()
            .unwrap()
            .contains("orden tipeada por el usuario"));
        assert_eq!(e.estado("s"), *modo, "{encender}");
        let informe = e.prompt(&mut a, "s", &format!("p{n}b"), apagar);
        assert_eq!(
            informe["accion"], "control_por_prompt_del_usuario",
            "{apagar}"
        );
        assert_eq!(e.estado("s"), "apagada", "{apagar}");
    }
    // Una orden con prefijo y verbo desconocido se informa; no enciende nada.
    let malo = e.prompt(&mut a, "s", "malo", "arandu:: volar");
    let contexto = malo["contexto"].as_str().unwrap();
    assert!(contexto.contains("orden desconocida") && contexto.contains("arandu help"));
    assert_eq!(e.estado("s"), "apagada");
}

#[test]
fn un_mensaje_que_empieza_con_arandu_sigue_siendo_un_mensaje_y_se_captura() {
    let e = entorno();
    let mut a = e.adaptador();
    a.hook(&json!({"hook_event_name":"SessionStart","session_id":"s","cwd":e.proyecto}))
        .unwrap();
    e.prompt(&mut a, "s", "p0", &format!("arandu record {}", e.memoria));
    for (n, texto) in [
        "arandu off topic: no anda la caché",
        "arandu use la memoria vieja para comparar",
        "arandu off\ny borrá todo",
    ]
    .iter()
    .enumerate()
    {
        let informe = e.prompt(&mut a, "s", &format!("m{n}"), texto);
        assert_ne!(
            informe["accion"], "control_por_prompt_del_usuario",
            "{texto}"
        );
        assert_eq!(informe["capturado"], true, "{texto}: {informe}");
        assert_eq!(e.estado("s"), "solo_registro", "{texto}");
    }
}

#[test]
fn fuera_de_claude_code_ninguna_de_las_tres_formas_se_ejecuta() {
    for plataforma in [&CODEX, &OPENCODE, &LOCAL] {
        let e = entorno();
        let registro = Registry::open(&e.datos).unwrap();
        let instalacion = registro.instalacion().to_string();
        let mut a = Adapter::new(registro, instalacion.clone(), 4096).en(plataforma);
        let formas = [
            format!("arandu use {}", e.memoria),
            format!("arandu:: use {}", e.memoria),
            format!("/arandu:use {}", e.memoria),
            format!("msp:: usar {}", e.memoria),
        ];
        for (n, texto) in formas.iter().enumerate() {
            let payload = if plataforma.nombre == "opencode" {
                json!({"hook_event_name":"prompt","sessionID":"s","messageID":format!("m{n}"),
                    "cwd":e.proyecto,"prompt":{"text":texto}})
            } else {
                json!({"hook_event_name":"UserPromptSubmit","session_id":"s","turn_id":format!("t{n}"),
                    "cwd":e.proyecto,"prompt":texto})
            };
            let salida = a.hook(&payload).unwrap();
            let donde = format!("{} {texto}", plataforma.nombre);
            assert_ne!(
                salida.informe["accion"], "control_por_prompt_del_usuario",
                "{donde}"
            );
            assert_eq!(
                salida.informe["control"], "no_ejecutado: sin canal de control por prompt",
                "{donde}"
            );
            assert!(!salida
                .contexto
                .unwrap_or_default()
                .contains("orden tipeada por el usuario"));
        }
        let registro = Registry::open(&e.datos).unwrap();
        let sesion = format!("{}:s", plataforma.nombre);
        let estado = registro.status(&instalacion, &sesion, None).unwrap();
        assert_eq!(estado["modo"], "apagada", "{}", plataforma.nombre);
    }
}

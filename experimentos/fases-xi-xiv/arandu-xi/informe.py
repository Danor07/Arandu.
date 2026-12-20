from collections import Counter
from html import escape
from itertools import groupby

from evaluar import COLS
from sondas import GROUPS


def render(out, rows, witnesses):
    def profile(r):
        return tuple(r["properties"][k] for k in COLS)

    def label(n):
        pkg, mod, name = n.split(".")
        return f"<small>{escape(pkg)}</small> {escape(name)}"

    symbols = {"1": ("p", "+"), "-1": ("n", "−"), "0": ("z", "·"), "?": ("u", "?")}
    by = Counter(w["primera"] for w in witnesses)
    html = [
        """<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Arandu · Fase XI</title>
<style>
body{background:#f6f6f0;color:#152a36;font:16px/1.45 system-ui;margin:auto;max-width:1050px;padding:24px}h1{font: bold 36px Georgia;margin:10px 0}h2{font: bold 25px Georgia}header,small{color:#42637a}header{font-weight:bold;letter-spacing:2px}a{color:#076558}p{max-width:780px}
table{width:100%;background:white;border-spacing:2px;font-size:14px}th{font-weight:500}td{text-align:center;font-weight:bold;min-width:25px}thead{position:sticky;top:0;background:#173644;color:white}thead th{padding:5px}thead span{writing-mode:vertical-rl;transform:rotate(180deg);text-align:left}tbody th{text-align:left;padding:3px 6px;white-space:nowrap}small{display:inline-block;min-width:95px}tr:hover{outline:2px solid #135976}tbody+tbody tr:first-child>*{border-top:3px solid #f6f6f0}.p{background:#b1e3ce;color:#00513e}.n{background:#ffcfac;color:#7b3606}.z{background:#edf1f5}.u{background:#f4df8b}.panel{overflow:auto;max-height:72vh;border:1px solid #d9dfdd}details{border-bottom:1px solid #cfdbd7;padding:9px;background:white}summary{cursor:pointer}pre{overflow:auto;font-size:14px}b{padding:2px 6px}summary small{min-width:auto}
</style><header>ARANDU &nbsp; / &nbsp; XI</header><h1>Qué esconden los perfiles iguales</h1>"""
    ]
    html.append(
        f'<p>{len(rows)} funciones · {len(COLS)} propiedades · {len(set(map(profile, rows)))} perfiles. De {len(witnesses)} pares con igual perfil, {len(witnesses) - by["pendiente"]} produjeron salidas distintas. <a href="#pares">Explorar los pares ↓</a></p>'
    )
    html.append(
        '<p><b class="p">+</b> observado &nbsp; <b class="n">−</b> contradicho &nbsp; <b class="z">·</b> no aplica &nbsp; <b class="u">?</b> incierto</p><div class="panel"><table><thead><tr><th>Perfil</th>'
    )
    for g, cols in GROUPS.items():
        html.append(f'<th colspan="{len(cols)}">{g.capitalize()}</th>')
    html.append(
        "</tr><tr><th>Repositorio y función</th>"
        + "".join(f"<th><span>{c.replace('_', ' ')}</span></th>" for c in COLS)
        + "</tr></thead>"
    )
    for i, (prof, group) in enumerate(
        groupby(sorted(rows, key=profile, reverse=True), profile), 1
    ):
        html.append("<tbody>")
        for r in group:
            html.append(f"<tr><th>{i:02} &nbsp; {label(r['id'])}</th>")
            for c, v in zip(COLS, prof):
                cls, mark = symbols[v]
                html.append(f'<td class="{cls}" title="{r["name"]} · {c}">{mark}</td>')
            html.append("</tr>")
        html.append("</tbody>")
    html.append(
        '</table></div><p>Filas ordenadas por las 13 observaciones. El número solo identifica perfiles. toolz es el conjunto externo. Las llamadas usan los parámetros de la batería.</p><h2 id="pares">Entradas que distinguen los pares</h2><p>Desplegá un par para ver una entrada breve y las dos salidas normalizadas. Las coincidencias pendientes requieren más evidencia.</p>'
    )
    for w in sorted(witnesses, key=lambda v: v["primera"]):
        html.append(
            f"<details><summary>{label(w['a'])} &nbsp; / &nbsp; {label(w['b'])} · {w['primera']}</summary>"
        )
        if w["testigo"]:
            v = w["testigo"]
            lines = [
                (k, escape(str(v[k]))) for k in ["entrada", "salida_a", "salida_b"]
            ]
            html.append("<pre>" + "\n".join(k + "   " + s for k, s in lines) + "</pre>")
        else:
            html.append("<p>Sin diferencia materializada con estas entradas.</p>")
        html.append("</details>")
    html.append("</html>")
    (out / "mapa.html").write_text("\n".join(html))


def report(out, rows, groups, witnesses, s, d, risks, costs, scores):
    render(out, rows, witnesses)

    def table(rs, keys):
        def cell(v):
            return f"{v:.4f}" if type(v) == float else str(v)

        return (
            "| "
            + " | ".join(keys)
            + " |\n|"
            + "---|" * len(keys)
            + "\n"
            + "\n".join("| " + " | ".join(cell(r[k]) for k in keys) + " |" for r in rs)
        )

    hits = Counter(w["primera"] for w in witnesses)
    counts = Counter(v for r in rows for v in r["properties"].values())
    text = f"""# Arandu XI · Matrices de incidencia

[Mapa interactivo](mapa.html) · [Matriz](matriz.csv) · [Pares y testigos](testigos.jsonl) · [Protocolo](../PROTOCOLO.md) · [Extensión](../EXTENSION.md)

**Decisión experimental.** Probar la matriz como ayuda para elegir la próxima comprobación. Exigir evidencia directa antes de autorizar el reemplazo de una función. Conservar el artefacto anterior si el candidato pierde cobertura.

## Qué se recuperó

Se conservaron 338 registros de seis evaluaciones de V a X en [historico.csv](historico.csv) y JSONL, con una matriz por fase. Hay prácticas, controles y políticas que comparten llamadas. Los tiempos designan medidas distintas según la fase. No se suman como ejecuciones independientes. La [matriz de X](propiedades-X.csv) normaliza el nombre de la función en cada expresión pública. De 63 observaciones, 59 tenían respuesta esperada. En las otras cuatro queda una incógnita. Las suites históricas se leen como etiquetas posteriores.

En X, apnumber y ordinal comparten dos fallos de conversión con infinitos. La guarda previa mejoró de 9/14 a 12/14 y de 13/18 a 16/18 respectivamente, sin completar ninguna suite. La coincidencia identifica un subproblema reparable y deja pendientes otros requisitos.

## Qué se midió de nuevo

Se eligieron por interfaz 33 de 54 funciones históricas elegibles y 25 de toolz. Se ejecutaron las implementaciones públicas de destino en aislamiento. No se atribuyen esos resultados a Qwen. De 754 celdas, {counts["1"]} positivas, {counts["-1"]} negativas, {counts["0"]} no aplicables y {counts["?"]} inciertas. Hay {len(groups)} [conjuntos cerrados](grupos.csv) de propiedades positivas con al menos tres funciones de desarrollo. Pueden solaparse. Por ejemplo, grouper, sliding_window y triplewise comparten salidas anidadas por iterador y consumo parcial. Esto también aparece en tres funciones de toolz.

**Colisiones.** En {len(witnesses)} pares coincidían las trece celdas. Las dos primeras listas ya distinguían {hits["original"]} pares por su salida concreta. El desafío separó otros {hits["desafio"]} y las entradas suplementarias otros {hits["adicional"]}. Con [None, 1, 2], lstrip devolvió [1, 2] y rstrip conservó la lista. La abstracción pierde información incluso con la evidencia disponible. Los dos pares restantes, pairwise/windowed y unique_everseen/unique, siguen sin certificarse. Los pares comparten funciones y no representan ensayos independientes. Las diferencias se refieren a los adaptadores fijados.

## Predicción de familias completas

Se ocultó una familia por vez. La predicción externa excluye siete filas de desarrollo con nombres repetidos en toolz. Menor Brier es mejor. El promedio da igual peso a cada función. La exactitud balanceada se calcula por celda, con medio acierto en empate.

{table([r for r in s if r["familia"] == "todas"], ["lote", "metodo", "funciones", "celdas", "brier", "balanceada"])}

Diferencia de Brier entre incidencia y cada referencia. Percentiles de 2000 remuestreos por función. Un valor negativo favorece la matriz.

{table([r for r in d if r["familia"] == "todas"], ["lote", "contra", "delta", "p025", "p975"])}

Se cumple el criterio puntual de ampliación en toolz. Ambos intervalos externos incluyen cero y la dirección se invierte en desarrollo. En toolz, la mayor ventaja aparece al predecir consumo (0,1468 frente a 0,2063 por frecuencia). Para fronteras, la frecuencia gana (0,1482 frente a 0,1593). Análisis exploratorio con familias correlacionadas y una sola biblioteca externa. La forma de salida puede anticipar el consumo por construcción. Ver [desglose](metricas.csv) y [diferencias](diferencias.csv).

## Desafío posterior

[Predicciones congeladas](predicciones.jsonl), otras entradas con signos y extremos repetidos. Comparación limitada a las mismas celdas binarias en ambas baterías. Cambiaron 12 celdas, tres de signo. Las entradas con extremos iguales pueden hacer que first y last parezcan invariantes ante inversión. Solo un par se separó por cambio de signo del perfil. Los controles fijos de frontera se repiten. Esto mide sensibilidad y no aporta una segunda biblioteca independiente.

{table([r for r in scores if r["lote"] == "externo"], ["bateria", "metodo", "celdas", "brier"])}

## Qué revisar primero

Estimación retrospectiva de fallos entre versiones. Se ajustaron tasas en 37 cuerpos de VIII y se aplicaron a 17 de X con ocho fallos. La falta de ejemplos se considera falta de evidencia favorable. Se reparte el presupuesto entre empates. La columna final mide fallos esperados entre cuatro inspecciones, sin presumir reparaciones.

{table(risks, ["metodo", "brier", "fallos_en_cuatro"])}

La combinación mejora el error probabilístico pero empata con las reglas sencillas en las cuatro revisiones. xfrange y daterange superaron firma y ejemplos sin superar la suite. La probabilidad no constituye una autorización.

## Decisión retrospectiva en los ocho casos de X

La regla **incognitas** elige PROP con contraejemplos, SEARCH con observaciones sin criterio de aceptación y REUSE en el resto. **contraejemplos** omite la segunda condición. Se reutilizan respuestas archivadas, con costes marginales históricos y adquisición ya pagada. La tabla excluye corrección posterior, diseño manual y coste de construir la matriz. [Detalle por caso](replay.csv).

{table(costs, ["regla", "correctas", "llamadas", "tokens", "inferencia_s", "sondeo_s", "busqueda_s"])}

La ventaja de 5/8 frente a 4/8 de investigar siempre depende de conservar tail. La diferencia frente a reparar solo ante contraejemplos depende de investigar sliding_window. Permanecen fallos en all_equal, apnumber y ordinal. En ordinal, PROP cae de 13/18 a 0/18. La política fue diseñada viendo estos casos. El ahorro calculado no estima el rendimiento futuro.

## Próximo contraste

Congelar la regla y comparar en funciones inéditas una prueba elegida por capacidad de separar candidatos frente a una prueba al azar y a investigar siempre. Igualar presupuesto, contar consultas y rechazos innecesarios, preservar la solución anterior ante regresiones públicas y reservar el corrector final para medir. Un testigo descubre una diferencia. Para aceptar una alternativa hace falta además saber qué resultado exige el contrato.
"""
    (out / "INFORME.md").write_text(text)

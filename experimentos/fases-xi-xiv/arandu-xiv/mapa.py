from pathlib import Path
import json
import csv
import sys
from html import escape

ROOT = Path(__file__).resolve().parent
NAMES = [
    "Unir intervalos",
    "Saldo distinto de cero",
    "Ranking alfabético",
    "Ventana máxima",
    "Composición con saldo positivo",
    "Grafo con ruta ambigua",
    "Umbral con ruta ambigua",
    "Desempate en orden inverso",
    "Diferencia entre extremos",
    "Normalizar mayúsculas",
    "Desempate sin distinguir caja",
    "Descartar cantidades grandes",
    "Ventana vacía",
    "Excluir destinos negativos",
    "Descartar intervalos puntuales",
]


def main(target):
    d = ROOT / "evaluacion"
    with (d / "resumen.csv").open() as f:
        totals = list(csv.DictReader(f))
    rows = {
        (r["tarea"], r["brazo"]): r
        for r in map(json.loads, (d / "resultados.jsonl").read_text().splitlines())
    }
    out = [
        """<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Arandu XIV · Resultados por tarea</title><style>
body{font:16px/1.5 system-ui;color:#15343d;margin:auto;padding:clamp(12px,3vw,38px);max-width:1150px;background:#f6f6f1}
h1{font: bold 39px Georgia;margin:12px 0}header{letter-spacing:3px;font-size:13px;font-weight:700}
p{max-width:850px}section{overflow:auto}table{min-width:890px;width:100%;border-spacing:4px}
th{text-align:left}thead th{background:#193f49;color:white;font-size:13px;padding:9px}
td{text-align:center;border-radius:5px}td.start,th.start{border-top:6px solid #f6f6f1}
td,tbody th{font-size:14px;padding:7px 5px}tbody th{font-weight:500;max-width:235px}
tbody tr:hover{outline:2px solid #0a4141}
span{padding:3px 6px;display:inline-block;margin:2px 1px;border-radius:3px;font-size:14px}
.auto{background:#b5e4d1;color:#0d413b}.dec{background:#bcdaf0}.gen{background:#e5e8e7}
.error{background:#a33726;color:white}.sin{background:#ffe2af;color:#5a3700}
small{font-size:12px;display:block}tfoot{font-weight:bold}aside{background:#fff;border-left:5px solid #176054;padding:12px;margin:15px 0}
button{border:none;font:inherit;cursor:pointer;width:100%;background:transparent;color:inherit;padding:0}button:focus{outline:2px solid black}</style></head>
<body><header>ARANDU / XIV &nbsp; · &nbsp; QWEN LOCAL 8K</header>
<h1>Cuándo convino confiar</h1>
<p>15 tareas, cinco políticas y respuestas de Qwen compartidas. La regla discreta mantuvo los 13 aciertos del control y redujo un 32,1 % los tokens. Ninguna variante cumplió todos los criterios para reemplazar a HYBRID.</p>
<span class="auto">Autónoma ✓</span> <span class="dec">Qwen eligió ✓</span> <span class="gen">Qwen generó ✓</span> <span class="error">Reúso erróneo ×</span> <span class="sin">Sin entrega</span>
<aside id="info" aria-live="polite">Seleccioná una celda para ver el coste y las comprobaciones.</aside><section><table><thead><tr><th>Tarea</th>"""
    ]
    for t in totals:
        out.append(
            f"<th>{t['brazo']}<small>{t['correcta']}/15 · {t['tokens']} tokens</small></th>"
        )
    out.append("</tr></thead><tbody>")
    for i, name in enumerate(NAMES, 1):
        out.append(f"<tr><th>{i:02} · {name}</th>")
        for t in totals:
            p = t["brazo"]
            r = rows[i, p]
            style, text = (
                ("auto", "Autónoma ✓")
                if r["autonoma"]
                else ("dec", "Qwen eligió ✓")
                if r["reuso"]
                else ("gen", "Qwen generó ✓")
            )
            if not r["correcta"]:
                style, text = (
                    ("error", "Reúso ×") if r["reuso"] else ("sin", "Sin entrega")
                )
            detail = f"{i:02} · {name} · {p} · {r['tokens']} tokens · {r['total_s']:.2f} s · {r['calls']} llamadas · {r['sondeos']} sondeos · {r['pruebas']}/24 reservadas"
            if r["borde_ok"] is not None:
                detail += " · ventana vacía " + (
                    "correcta" if r["borde_ok"] else "incorrecta"
                )
            if r["indice"] is not None:
                detail += f" · índice {r['indice']:g}/100"
            out.append(
                f'<td class="{style}"><button type="button" title="{escape(detail)}">{text}</button></td>'
            )
        out.append("</tr>")
    out.append(
        "</tbody><tfoot><tr><th>Autónomas correctas</th>"
        + "".join(
            f"<td>{t['autonoma_ok']}/{t['autonoma']}</td>"
            if t["autonoma"] != "0"
            else "<td>Sin casos</td>"
            for t in totals
        )
        + "</tr></tfoot></table></section>"
    )
    out.append("""<p>La ventana vacía es un control público adicional. El tiempo reconstruido excluye arranque, pausas y auditoría posterior. Los índices expresan evidencia según una regla experimental. No son probabilidades de éxito.</p>
<script>for(const b of document.querySelectorAll('button'))b.onfocus=b.onclick=()=>document.querySelector('#info').textContent=b.title;</script></body></html>""")
    target.write_text("\n".join(out))


if __name__ == "__main__":
    main(ROOT / sys.argv[1])

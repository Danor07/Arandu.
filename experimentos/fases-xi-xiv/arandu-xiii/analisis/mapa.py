import csv
import json
import sys
from collections import defaultdict
from html import escape
from pathlib import Path

root = Path(__file__).resolve().parents[1]


def build(src, out):
    model = json.loads((src / "modelos.json").read_text())
    groups = defaultdict(dict)
    with (src / "matriz.csv").open() as f:
        for v in csv.DictReader(f):
            groups[v["caso"]][v["condicion"]] = v
    with (src / "prediccion.csv").open() as f:
        stats = {v["caso"]: v for v in csv.DictReader(f)}
    parts = [
        """<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Arandu · Cuándo aparece una diferencia</title>
<style>
*{box-sizing:border-box}body{margin:0 auto;max-width:1210px;padding:clamp(14px,3vw,42px);background:#f5f5ef;color:#182f34;font:16px/1.45 system-ui}header{font-size:13px;letter-spacing:2px;font-weight:bold;color:#38635e}
h1,h2{font: bold 36px Georgia;letter-spacing:-.6px;margin:12px 0}h2{font-size:24px}p{max-width:840px}section{margin:26px 0}article{background:#173b39;color:white;padding:16px 22px;border-radius:10px;min-height:115px}article b{color:#ecdbad}form{display:flex;align-items:center;gap:15px;flex-wrap:wrap;margin-bottom:12px}input{padding:9px;border:1px solid #86a19d;border-radius:5px}input[type=search]{max-width:100%;width:270px}summary{cursor:pointer}table{border-spacing:2px;width:100%;background:white;white-space:nowrap}th{font-size:13px;font-weight:500;text-align:left;color:#305052}td{padding:0}thead th{background:#e6ebe7;height:121px;text-align:center;vertical-align:bottom;padding:5px}
thead span{writing-mode:vertical-rl;transform:rotate(180deg)}thead{position:sticky;top:0;z-index:3}tbody th{position:sticky;left:0;background:white;padding-left:7px;z-index:1}tbody th span{display:inline-block;width:139px;font-family:monospace;color:#143737}tbody th small{font-size:11px}button{background:transparent;display:block;width:100%;min-width:32px;padding:6px 3px;color:inherit;font:bold 12px system-ui;cursor:pointer;border:0}button:hover,button:focus{outline:2px solid #132b3b;outline-offset:-2px}tbody tr:hover th{background:#ede8d8}.panel{max-height:60vh;overflow:auto;border:1px solid #c9d6d3;border-radius:8px}small{color:#536662}.legend{display:flex;gap:12px;font-size:13px;flex-wrap:wrap}.legend span{padding:5px 9px;border-radius:4px}footer{font-size:14px;padding:14px 0;max-width:800px}</style></head>
<body><header>ARANDU &nbsp; / &nbsp; XIII &nbsp; · &nbsp; LABORATORIO LOCAL</header><h1>Cuándo aparece una diferencia</h1>
<p>79 comparaciones entre funciones o configuraciones. Cada celda muestra cuánto cambia la frecuencia de desacuerdo cuando la entrada cumple una condición, en puntos porcentuales. Tocá una celda para ver los recuentos.</p>
<form onsubmit="return false"><input type="search" placeholder="Buscar función o cambio" aria-label="Buscar función o cambio" id="search"><label><input type="checkbox" id="signal" checked> Solo filas con diferencias observadas</label><b id="total"></b></form>
<article id="detail" aria-live="polite">Elegí una condición para ver el contraste.</article><p class="legend"><span style="background:#973c16;color:white">+ Más desacuerdos</span><span style="background:#155873;color:white">− Menos desacuerdos</span><span style="background:#e4eae5">0 Sin diferencia apreciable</span></p>"""
    ]
    for text, title in [(False, "Listas"), (True, "Texto")]:
        rows = [n for n in groups if n.startswith("texto/") == text]
        cols = list(groups[rows[0]])
        parts.append(
            "<section><h2>"
            + title
            + '</h2><div class="panel"><table><thead><tr><th>Función · cambio</th>'
            + "".join("<th><span>" + c.replace("_", " ") + "</span></th>" for c in cols)
            + "</tr></thead><tbody>"
        )
        for n in sorted(rows, key=lambda n: n.split("/")[1:]):
            _, fn, change = n.split("/")
            count = model[n]["fallos"]
            parts.append(
                f'<tr data-key="{fn} {change}" data-count="{count}"><th><span>{fn}</span> <small>{change}</small></th>'
            )
            for c in cols:
                v = groups[n][c]
                value = float(v["delta"])
                tint = (154, 57, 14) if value >= 0 else (16, 85, 110)
                bg = tuple(round(245 - (245 - k) * abs(value) ** 0.6) for k in tint)
                color = "#fff" if abs(value) > 0.46 else "#102c33"
                delta = f"{100 * value:+.0f}" if abs(value) >= 0.005 else "0"
                hint = f"{fn} · {change} · {c} | Con la condición, {v['fallos_con']}/{v['n_con']}. Sin ella, {v['fallos_sin']}/{v['n_sin']}. Diferencia de {value * 100:+.1f} puntos. | En la reserva hubo {stats[n]['reserva']}/128 desacuerdos en total para esta fila."
                start = (
                    ' id="start"'
                    if n == "texto/unwrap_text/parametro" and c == "parrafo"
                    else ""
                )
                parts.append(
                    f'<td style="background:rgb{bg};color:{color}"><button{start} aria-label="{escape(hint)}">{delta}</button></td>'
                )
            parts.append("</tr>")
        parts.append("</tbody></table></div></section>")
    parts.append("""<footer>Las condiciones pueden coincidir. Una celda con pocas observaciones o una asociación grande no establece causalidad. Las 112 entradas por fila incluyen 16 ejemplos públicos y 96 generados. Las 128 de reserva se verifican por separado. Versión compara dos ediciones públicas. Parámetro modifica una opción. Entrada transforma los datos antes de llamar a la función. El mapa muestra condiciones individuales. El informe analiza además combinaciones.</footer>
<script>
const select=document.querySelector.bind(document), search=select('#search'), flag=select('#signal');
function detail(btn){
 const frag=document.createDocumentFragment();
 btn.getAttribute('aria-label').split(' | ').forEach((v,i)=>{const p=document.createElement(i?'div':'b');p.textContent=v;frag.appendChild(p)});
 select('#detail').replaceChildren(frag);
}
function update(){
 let count=0;
 document.querySelectorAll('tbody tr').forEach(tr=>{
 tr.hidden=(flag.checked && tr.dataset.count==='0')||!tr.dataset.key.includes(search.value.toLowerCase().trim());
 count+=!tr.hidden;
 });
 select('#total').textContent=count+' de 79';
 const first=select('tbody tr:not([hidden]) button');
 if(first) detail(first);else select('#detail').textContent='Sin coincidencias';
}
document.querySelectorAll('button').forEach(b=>{b.onclick=b.onfocus=()=>detail(b)});
search.oninput=flag.onchange=update;update();detail(select('#start'));
</script></body></html>""")
    out.write_text("\n".join(parts))


if __name__ == "__main__":
    build(root / sys.argv[1], root / sys.argv[2])

import csv
import sys

from verificar import ROOT, read


def tables(dest):
    dest.mkdir()
    a = read("resultados/casos.csv")
    rows = []
    for area in ["sin_homonimos", "consulta", "grupos", "texto"]:
        for scenario in ["completa", "retirada", "cambio"]:
            for p in ["ACTIVA", "AZAR", "FIJA", "CONFIRMA"]:
                group = [
                    r
                    for r in a
                    if r["tope"] == "2"
                    and r["politica"] == p
                    and r["bloque"] == scenario
                    and (
                        r["tarea"].rstrip("*")
                        not in ("first", "last", "windowed", "chunked")
                        if area == "sin_homonimos"
                        else r["familia"] == area
                    )
                ]
                rows.append(
                    dict(
                        subgrupo=area,
                        bloque=scenario,
                        politica=p,
                        tareas=len(group),
                        **{
                            k: sum(float(r[k]) for r in group)
                            for k in (
                                "acierto",
                                "falso_positivo",
                                "falso_negativo",
                                "abstencion_correcta",
                                "consultas",
                            )
                        },
                    )
                )
    with (dest / "sensibilidad.csv").open("x", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    def matrix(items, cols):
        return (
            "| "
            + " | ".join(cols)
            + " |\n|"
            + "---|" * len(cols)
            + "\n"
            + "\n".join(
                "| "
                + " | ".join(
                    str(round(float(v[k]), 2))
                    if k not in ("bloque", "politica")
                    else v[k]
                    for k in cols
                )
                + " |"
                for v in items
            )
        )

    fine = read("resultados/resumen.csv")
    comp = read("contraste/resumen.csv")
    fields = "bloque politica acierto falso_positivo falso_negativo abstencion_correcta consultas".split()
    txt = "# Tablas de decisión\n\nLos valores de AZAR son esperanzas exactas redondeadas a dos decimales. El resto son recuentos. Las consultas son totales por bloque.\n"
    for t in [1, 2, 3, 16]:
        txt += (
            f"\n## XII A · Tope de {t}\n\n"
            + matrix([v for v in fine if int(v["tope"]) == t], fields)
            + "\n"
        )
    txt += (
        "\n## XII A · Sin homónimos a dos consultas\n\n"
        + matrix([r for r in rows if r["subgrupo"] == "sin_homonimos"], fields)
        + "\n"
    )
    txt += "\n## XII B · Tope de tres y reserva nueva\n\n" + matrix(comp, fields) + "\n"
    (dest / "TABLAS.md").write_text(txt)


if __name__ == "__main__":
    tables(ROOT / sys.argv[1])

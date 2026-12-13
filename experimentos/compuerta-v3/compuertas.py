"""Version 2: reuse validated equivalent evidence and expose unknown coverage."""
from compuerta_v1 import decide as v1
from extractor_v2 import equivalence


def decide(audit,prompt,profile,language,coverage):
    original=v1(audit,prompt,profile)
    if original["reason"] in {"huella_no_coincide","sin_casos_auditados"}:
        return {"state":"BLOCKED","action":"recuperar_o_abstener",
                "why":original["reason"],"resolved":[],"missing":original["missing"],"coverage":coverage}
    remaining=[]
    resolved=[]
    for omitted in original["missing"]:
        detected=None
        if "requirement" in omitted:
            detected=equivalence(omitted["requirement"],prompt.decode("utf-8"),language)
        if detected:
            resolved.append(dict(omitted,equivalent=detected))
        else:
            remaining.append(omitted)
    unknown=[x for x in coverage["checks"] if x["status"]=="unknown"]
    contradicted=[x for x in coverage["checks"] if x["status"]=="contradicted"]
    if remaining or contradicted:
        state,why="BLOCKED","requisito_declarado_o_contradiccion"
    elif unknown:
        state,why="UNKNOWN","regla_documentada_sin_evidencia_en_contexto"
    else:
        state,why="OPEN","evidencia_suficiente_en_alcance_auditado"
    return {"state":state,"action":"invocar" if state=="OPEN" else "recuperar_o_abstener",
            "why":why,"resolved":resolved,"missing":remaining+contradicted,"coverage":coverage}

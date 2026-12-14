"""Pure preflight gate over exact recovered prompt bytes and trusted requirements."""
from hashlib import sha256

PROFILES={"codigo":("predicate","code","scope_verified"),
          "literal":("predicate","code","scope_verified","exact_message")}
PLANES=("forma_transporte","entorno_alcance")


def decide(audit,prompt,profile):
    if profile not in PROFILES:
        raise ValueError(f"Unknown contract profile: {profile}")
    if not isinstance(prompt,bytes):
        raise TypeError("The gate verifies exact prompt bytes.")
    digest=sha256(prompt).hexdigest()
    def reply(reason,missing):
        allowed=reason=="contrato_suficiente"
        return {"profile":profile,"allowed":allowed,"action":"invocar" if allowed else "recuperar_o_abstener",
                "reason":reason,"missing":missing,"prompt_sha256":digest}

    if audit.get("prompt_sha256")!=digest:
        return reply("huella_no_coincide",[])
    cases=audit.get("cases",[])
    if not cases:
        return reply("sin_casos_auditados",[])
    missing=[]
    runtime=audit.get("runtime",{})
    for plane in PLANES:
        requirements=runtime.get(plane,())
        if not requirements:
            missing.append({"plane":plane,"requirement":"declarar_requisitos"})
        for item in requirements:
            evidence=item.get("evidence",[])
            absent=[span for span in evidence if span.encode("utf-8") not in prompt]
            if not evidence or not item.get("source") or absent:
                missing.append({"plane":plane,"requirement":item["id"],"missing_evidence":absent})
    for case in cases:
        absent=[field for field in PROFILES[profile] if case.get(field) is not True]
        if absent:
            missing.append({"case":case["case"],"missing":absent})
    return reply("contrato_incompleto" if missing else "contrato_suficiente",missing)

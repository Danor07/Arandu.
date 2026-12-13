"""Conservative deterministic recognizers for equivalent evidence and doc coverage."""
import ast
import doctest
import re


SENTINEL_DOC=re.compile(
    r"`*None`*\s+object\s+is\s+encountered[^.]{0,180}(?:remaining|up\s+to\s+the\s+end)",
    re.I|re.S)
SENTINEL_PROMPT=re.compile(r"\bNone\b.{0,155}(?:remaining|rest|remainder|until exhaustion)",re.I|re.S)
LARGER_FIRST=re.compile(
    r"(?:larger|longer)\s+groups?\s+(?:go\s+|come\s+|are\s+placed\s+)?first"
    r"|(?:first|initial)\s+(?:\w+\s+){0,2}groups?\s+(?:receiv|have|get)"
    r"|first\s+\w+\s+groups?\s+receiv",re.I)
LARGER_LAST=re.compile(r"(?:larger|longer)\s+groups?\s+(?:go\s+|come\s+)?last",re.I)


def normalized(text):
    return " ".join(text.split())


def equivalence(requirement,prompt,language):
    """Return an auditable span only for an enumerated kind of evidence."""
    if language!="python":
        return None
    text=normalized(prompt)
    if requirement=="entorno_y_bindings":
        opening=prompt.splitlines()[0].strip()
        try:
            node=ast.parse(opening+"\n    pass").body[0]
        except (SyntaxError,IndexError):
            return None
        if isinstance(node,ast.FunctionDef) and "native python exceptions" in text.casefold():
            return {"kind":"python_signature_and_native_exception","span":opening,
                    "support":"native Python exceptions"}
    if requirement=="salida_nativa_explicita":
        span=re.search(r"\b[Yy]ield (?:successive )?slices\b[^.\n]*",prompt)
        if span:
            return {"kind":"yield_declares_a_lazy_slice_interface","span":span[0]}
    return None


def partition_examples(doc,symbol):
    """Read public literal doctest examples without executing them."""
    previous=None
    for example in doctest.DocTestParser().get_examples(doc):
        try:
            syntax=ast.parse(example.source)
            expr=syntax.body[0]
        except (SyntaxError,IndexError):
            previous=None
            continue
        if isinstance(expr,ast.Assign) and len(expr.targets)==1 and isinstance(expr.targets[0],ast.Name):
            target,call=expr.targets[0].id,expr.value
            if isinstance(call,ast.Call) and isinstance(call.func,ast.Name) and call.func.id==symbol and len(call.args)==2:
                try:
                    n,values=map(ast.literal_eval,call.args)
                except (ValueError,SyntaxError):
                    previous=None
                    continue
                if type(n) is int and isinstance(values,(list,tuple)) and n>1:
                    previous=(target,n,values)
                    continue
        if previous and isinstance(expr,ast.Expr) and isinstance(expr.value,ast.ListComp):
            target,n,values=previous
            comp=expr.value
            if len(comp.generators)==1 and isinstance(comp.generators[0].iter,ast.Name) and comp.generators[0].iter.id==target:
                try:
                    groups=ast.literal_eval(example.want.strip())
                except (ValueError,SyntaxError):
                    groups=[]
                if (isinstance(groups,list) and len(groups)==n and
                    all(isinstance(g,(list,tuple)) and len(g)>0 for g in groups)):
                    sizes=[len(g) for g in groups]
                    if max(sizes)-min(sizes)==1 and [x for g in groups for x in g]==list(values):
                        q,r=divmod(len(values),n)
                        if sizes==[q+1]*r+[q]*(n-r):
                            yield {"groups":sizes,"output":example.want.strip(),"source":example.source.strip()}
        previous=None


def coverage(prompt,doc,symbol):
    """Return supported feature witnesses and leave unsupported coverage unknown."""
    docs=normalized(doc)
    text=normalized(prompt)
    checks=[]
    sentinel=SENTINEL_DOC.search(docs)
    if sentinel:
        span=SENTINEL_PROMPT.search(text)
        checks.append({"id":"centinela_consume_resto","status":"covered" if span else "unknown",
                       "doc_witness":sentinel[0],"prompt_witness":span[0] if span else None})
    example=next(partition_examples(doc,symbol),None)
    if example:
        span=LARGER_FIRST.search(text)
        opposite=LARGER_LAST.search(text)
        checks.append({"id":"grupos_mayores_primero","status":"contradicted" if opposite else "covered" if span else "unknown",
                       "doc_witness":example,"prompt_witness":span[0] if span else None})
    return {"scope":"declared_requirements_and_recognized_doc_patterns",
            "exhaustiveness":"unknown","checks":checks}

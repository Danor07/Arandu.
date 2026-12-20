"""Solo la evidencia pública entra en las reglas."""
import ast
def retrospectiva(policy,available,checks,passed):
    if policy=='FRESH' or not available:return 'FRESH'
    if policy=='REUSE':return 'REUSE'
    if not passed:return 'FRESH'
    if policy=='TRIAGE' and checks<2:return 'RESEARCH'
    return 'REUSE'
def decidir(firma,ejemplos,mutacion):
    base='REUSE' if firma else 'RESEARCH'
    ver=base if not firma or ejemplos=='ok' else 'REPAIR' if ejemplos=='fallo' else 'RESEARCH'
    return {'FIRMA':base,'EJEMPLOS':ver,'MUTACION':'RESEARCH' if ver=='REUSE' and mutacion=='sobrevive' else ver}
def mutar(fn):
    pares={ast.Lt:ast.LtE,ast.LtE:ast.Lt,ast.Gt:ast.GtE,ast.GtE:ast.Gt,ast.Eq:ast.NotEq,ast.NotEq:ast.Eq}
    for node in sorted(ast.walk(fn),key=lambda x:(getattr(x,'lineno',99999),getattr(x,'col_offset',0))):
        if isinstance(node,ast.If):
            node.test=ast.UnaryOp(op=ast.Not(),operand=node.test)
            return f'if L{node.lineno}'
        if isinstance(node,ast.Compare) and type(node.ops[0]) in pares:
            node.ops[0]=pares[type(node.ops[0])]()
            return f'comparación L{node.lineno}'
    return ''

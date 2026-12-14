"""Read partition witnesses from literal public examples, without executing them."""
import ast
import doctest


def partition_examples(doc,symbol, *, mode="contiguous"):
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
                    q,r=divmod(len(values),n)
                    chosen=sizes==[q+1]*r+[q]*(n-r) and r!=0
                    flattened=[x for g in groups for x in g]
                    if mode=="contiguous":
                        matched=flattened==list(values)
                    else:
                        matched=all(list(g)==list(values[i::n]) for i,g in enumerate(groups))
                        matched = matched and flattened != list(values)
                    if chosen and matched:
                        yield {"groups":sizes,"output":example.want.strip(),"source":example.source.strip()}
        previous=None

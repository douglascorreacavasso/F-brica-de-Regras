"""MRE30: discovery bounded, observational, no external execution or automatic authority."""
from collections import Counter, defaultdict, deque
import math, random


def numero(x):
    if type(x) not in (int,float,str): return None
    try: v=float(x)
    except (ValueError,OverflowError): return None
    return v if math.isfinite(v) else None


def alcance(edges, start, limite=10000):
    """Reachability of positive paths, including cycles. Return truncation explicitly."""
    if type(limite) is not int or limite<1: raise ValueError('limite invalido')
    adj=defaultdict(set)
    for a,b in edges: adj[a].add(b)
    seen=set(); q=deque([start]); expanded={start}
    while q:
        for b in sorted(adj[q.popleft()]):
            if b not in seen:
                if len(seen)>=limite:return seen,False
                seen.add(b)
            if b not in expanded: expanded.add(b);q.append(b)
    return seen,True


def relacionais(registros, origem, max_pares=20000):
    """Observe composition R(x,y), S(y,z) -> T(x,z); absence is not falsity."""
    if type(max_pares) is not int or max_pares<1: raise ValueError('orcamento invalido')
    edges={(e['source'],e.get('type','sem_tipo'),e['target']) for e in registros if all(isinstance(e.get(k),str) and e[k] for k in ('source','target')) and isinstance(e.get('type','sem_tipo'),str)}
    by=defaultdict(list); direct=defaultdict(set)
    for a,r,b in sorted(edges):by[a].append((r,b));direct[a,b].add(r)
    pares=defaultdict(set); cont=0
    for a,r,b in sorted(edges):
        for s,c in by[b]:
            cont+=1
            if cont>max_pares:return [],False
            pares[r,s].add((a,c))
    out=[]
    for (r,s),pairs in sorted(pares.items()):
        if len(pairs)<3:continue
        hit=Counter(t for a,c in pairs for t in direct[a,c])
        for t,n in sorted(hit.items()):
            if n>=3 and n/len(pairs)>=.8:
                out.append(dict(tipo='composicao_relacional',condicao=[r,s],conclusao=t,origem=origem,estado='candidato',suporte=n,amostra=len(pairs),cobertura_observada=n/len(pairs),aviso='ausencia de aresta nao prova falsidade; sem validacao externa'))
                if len(out)>=200:return out,False
    return out,True


def sequencias(registros, origem):
    """Discover direct-follow rules within explicitly ordered cases; no cross-case transitions."""
    from evidencia import casos_validos
    casos,ambiguos=casos_validos(registros)
    den=Counter(); hit=Counter()
    for events in casos.values():
        den.update(set(events));hit.update(set(zip(events,events[1:])))
    return [dict(tipo='sequencia_observada',condicao=a,conclusao=b,estado='candidato',origem=origem,suporte=n,amostra=den[a],cobertura_observada=n/den[a],aviso='suporte por caso; nao implica causalidade nem receita obrigatoria') for (a,b),n in sorted(hit.items()) if n>=3 and n/den[a]>=.8][:200],ambiguos


def numericas(registros, rotulo, origem, seed=11):
    """Threshold proposals with independent feature-value groups and balanced accuracy."""
    if not registros:return []
    keys=sorted(set.intersection(*(set(r) for r in registros))-{rotulo})[:32]
    out=[]
    for k in keys:
        pairs=set()
        for r in registros:
            x=numero(r[k]); y=r.get(rotulo)
            if isinstance(y,str): y={'true':True,'false':False,'sim':True,'nao':False,'não':False,'1':True,'0':False,'verdadeiro':True,'falso':False}.get(y.strip().lower())
            if x is not None and type(y) is bool:pairs.add((x,y))
        values=sorted({x for x,y in pairs})
        if len(values)<12:continue
        random.Random(seed).shuffle(values); cut=max(4,len(values)//3); test=set(values[:cut]); train=sorted(p for p in pairs if p[0] not in test); hold=sorted(p for p in pairs if p[0] in test)
        def score(data,t,ge):
            pos=sum(y for x,y in data); neg=len(data)-pos
            if min(pos,neg)<2:return None
            tp=sum(y and ((x>=t)==ge) for x,y in data); tn=sum(not y and ((x>=t)!=ge) for x,y in data)
            return (tp/pos+tn/neg)/2
        vals=sorted({x for x,y in train}); thresholds=vals[1:]; thresholds=thresholds[::max(1,(len(thresholds)+63)//64)]
        candidates=[(score(train,t,ge),t,ge) for t in thresholds for ge in (True,False)]; candidates=[p for p in candidates if p[0] is not None]
        if not candidates:continue
        tr,t,ge=max(candidates); hv=score(hold,t,ge)
        if tr>=.8 and hv is not None and hv>=.8:
            out.append(dict(tipo='limiar_numerico',condicao={'campo':k,'operador':'>=' if ge else '<','valor':t},conclusao=rotulo,origem=origem,estado='candidato',acerto_balanceado_treino=tr,acerto_balanceado_holdout=hv,grupos_treino=len(values)-cut,grupos_holdout=cut,aviso='holdout por valor, nao teste externo independente; correlacao observada'))
    return out

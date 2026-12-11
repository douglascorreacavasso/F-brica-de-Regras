"""MRE31: typed graph identity, explicit counterevidence and declarative process constraints.
Own bounded implementations; observations never authorize actions.
"""
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
from math import sqrt
import json


def identidade(v):
    if type(v) not in (str,int) or v=='': return None
    return json.dumps(v,ensure_ascii=False)


def grafo_validado(nos, arestas, limite=10000):
    ids=Counter(identidade(n.get('id')) for n in nos if isinstance(n,dict))
    invalidos=ids.pop(None,0)+sum(not isinstance(n,dict) for n in nos)
    ambiguos={k for k,v in ids.items() if v>1}
    validas=[]; erros=0; tipos=Counter()
    for e in arestas:
        if not isinstance(e,dict): erros+=1;continue
        a,b=identidade(e.get('source')),identidade(e.get('target')); t=e.get('type','sem_tipo')
        if a not in ids or b not in ids or a in ambiguos or b in ambiguos or not isinstance(t,str) or not t: erros+=1;continue
        tipos[t]+=1
        if len(validas)<limite:validas.append(dict(source=a,target=b,type=t))
    return dict(ids_unicos=len(ids),nos_invalidos=invalidos,ids_ambiguos=len(ambiguos),arestas_invalidas=erros,tipos_arestas=dict(tipos)),validas


def ordem(v):
    if type(v) not in (int,float,str):return None
    try:
        if isinstance(v,str) and len(v)>128:return None
        n=Decimal(str(v));return n if n.is_finite() else None
    except (InvalidOperation,ValueError,OverflowError):return None


def casos_validos(registros):
    casos=defaultdict(set); invalidos=set()
    for r in registros:
        if not isinstance(r,dict):continue
        c=r.get('caso');a=r.get('atividade');o=ordem(r.get('ordem'))
        if not isinstance(c,str) or not c:continue
        if not isinstance(a,str) or not a or o is None:invalidos.add(c);continue
        casos[c].add((o,a))
    out={}
    for c,ev in sorted(casos.items()):
        if len({o for o,a in ev})!=len(ev):invalidos.add(c)
        if c not in invalidos:out[c]=[a for o,a in sorted(ev)]
    return out,len(invalidos)


def limite_wilson(k,n):
    if type(k) is not int or type(n) is not int or not 0<=k<=n or n==0:raise ValueError('contagem invalida')
    z=1.95996398454;p=k/n;d=1+z*z/n
    return max(0.0,(p+z*z/(2*n)-z*sqrt((p*(1-p)+z*z/(4*n))/n))/d)


def avaliar_temporal(casos,a,b,tipo):
    if tipo not in ('resposta','precedencia') or a==b:raise ValueError('restricao invalida')
    ok=0;viol=[];vazios=0
    for c,seq in sorted(casos.items()):
        ativ=a if tipo=='resposta' else b
        if ativ not in seq:vazios+=1;continue
        # Every activation must have a strictly later response / earlier prerequisite.
        if tipo=='resposta': satisf=b in seq and max(i for i,x in enumerate(seq) if x==a)<max(i for i,x in enumerate(seq) if x==b)
        else:satisf=a in seq and seq.index(a)<seq.index(b)
        if satisf:ok+=1
        else:viol.append(c)
    n=ok+len(viol)
    return dict(suporte=ok,amostra=n,violacoes=len(viol),casos_sem_ativacao=vazios,contraexemplos=viol[:20],cobertura_observada=ok/n if n else None,limite_inferior_95=limite_wilson(ok,n) if n else None)


def temporais(registros,origem,orcamento=200000):
    casos,invalidos=casos_validos(registros); acts=sorted({x for seq in casos.values() for x in seq});out=[];custo=0
    # Bound by total event count per hypothesis, not merely number of rules.
    peso=max(1,sum(map(len,casos.values())))
    for a in acts:
        for b in acts:
            if a==b:continue
            for t in ('resposta','precedencia'):
                custo+=peso
                if custo>orcamento:return out,invalidos,False
                m=avaliar_temporal(casos,a,b,t)
                if m['amostra']>=6 and m['cobertura_observada']>=.8:
                    out.append(dict(tipo='temporal_'+t,condicao=a,conclusao=b,estado='candidato',origem=origem,**m,aviso='casos observados; intervalo Wilson descritivo, nao prova causalidade nem validade externa'))
                    if len(out)>=200:return out,invalidos,False
    return out,invalidos,True


def verificar_evidencia(predicoes,positivos,negativos):
    """Open world: no assumed negative facts. Contradictions get separate status."""
    p=set(predicoes);pos=set(positivos);neg=set(negativos)
    b=p&pos&neg; v=(p&pos)-neg; f=(p&neg)-pos; u=p-pos-neg
    n=len(v)+len(f)
    return dict(confirmadas=len(v),refutadas=len(f),conflitantes=len(b),desconhecidas=len(u),total=len(p),precisao_conhecida=len(v)/n if n else None)

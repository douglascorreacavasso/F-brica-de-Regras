"""Guarda de promoção de hipóteses proposicionais. Sem IO externo ou autorizações automáticas."""
from __future__ import annotations
from itertools import combinations
from collections import defaultdict
import hashlib, json

LIMIT=12
def canon(x):return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)
def sha(x):return hashlib.sha256(canon(x).encode()).hexdigest()

def _termos(r):
    ts=r.get("termos") if isinstance(r,dict) else r.termos
    if not isinstance(ts,(tuple,list)) or len(ts)>8:raise ValueError("termos inválidos")
    out=[]
    for t in ts:
        if not isinstance(t,(tuple,list)) or len(t)>8:raise ValueError("termo inválido")
        s=set()
        for kv in t:
            if not isinstance(kv,(tuple,list)) or len(kv)!=2 or not isinstance(kv[0],str) or not kv[0] or type(kv[1]) is not bool:raise ValueError("literal inválido")
            s.add((kv[0],kv[1]))
        if any((k,not v) in s for k,v in s):continue
        out.append(tuple(sorted(s)))
    unique=set(out)
    # Canonical DNF subsumption (order/duplicates/redundant terms cannot evade guard).
    return tuple(sorted(t for t in unique if not any(set(u)<set(t) for u in unique)))

def chave(r):
    concl=r.get("conclusao") if isinstance(r,dict) else r.conclusao
    if not isinstance(concl,str) or not concl:raise ValueError("conclusão inválida")
    terms=_termos(r)
    keys=sorted({k for t in terms for k,_ in t})
    if len(keys)<=LIMIT:
        # Reduced ordered decision diagram, independent of redundant variables
        # or alternative DNF representations over the bounded Boolean domain.
        from functools import lru_cache
        @lru_cache(maxsize=8192)
        def rec(i,ts):
            if () in ts:return True
            if not ts:return False
            if i>=len(keys):return False
            k=keys[i]
            def branch(v):
                return rec(i+1,tuple(tuple((x,b) for x,b in t if x!=k) for t in ts if (k,not v) not in t))
            a,b=branch(False),branch(True)
            return a if a==b else (k,a,b)
        return sha([concl,"bdd/1",rec(0,terms)])
    return sha([concl,"dnf/1",terms])

def prever(r, fatos):
    if not isinstance(fatos,dict) or any(type(v) is not bool for v in fatos.values()):raise ValueError("evidência exige bool explícito")
    terms=_termos(r)
    if any(all(fatos.get(k) is v for k,v in t) for t in terms):return True
    if all(any(k in fatos and fatos[k] is not v for k,v in t) for t in terms):return False
    return None

def testemunha(r,exemplos):
    """Certificado mínimo de decisão em uma linha real. Rótulo é da linha completa, não generalizado."""
    best=None
    for fatos,label in exemplos:
        if type(label) is not bool or len(fatos)>LIMIT:continue
        pred=prever(r,fatos)
        if pred is None or pred is label:continue
        keys=sorted(fatos)
        cert=None
        for n in range(len(keys)+1):
            for sub in combinations(keys,n):
                parcial={k:fatos[k] for k in sub}
                if prever(r,parcial) is pred:cert=parcial;break
            if cert is not None:break
        if cert is None:continue
        row={"atributos":dict(fatos),"rotulo_observado":label,"previsao":pred}
        s={"linha_completa":row,"hash_linha":sha(row),"certificado_minimo_predicao":cert,
           "criterio":"mínimo em número de atributos suficientes para a previsão nessa linha observada; não inferir rótulo para linha parcial"}
        rank=(len(cert),s["hash_linha"])
        if best is None or rank<best[0]:best=(rank,s)
    return best[1] if best else None

def registro_rejeicao(r,examples,origem,dados_holdout=None):
    q=testemunha(r,examples)
    if not q: return None
    result={"assinatura_semantica":chave(r),"estado":"rejeitado","origem":origem,"contraexemplo":q,
            "autorizacao_automatica":False,"motivo":"predição contradita por rótulo observado"}
    if dados_holdout is not None:result["amostra_holdout"]=dados_holdout
    return result

def valida_registro(r,v):
    try:
        if not isinstance(v,dict) or v.get("estado")!="rejeitado" or v.get("autorizacao_automatica") is not False or v.get("assinatura_semantica")!=chave(r):return False
        ce=v["contraexemplo"];row=ce["linha_completa"]; f=row["atributos"]; label=row["rotulo_observado"];p=row["previsao"];cert=ce["certificado_minimo_predicao"]
        if type(label) is not bool or type(p) is not bool or p is label or ce["hash_linha"]!=sha(row) or prever(r,f) is not p or not isinstance(cert,dict) or any(f.get(k) is not val for k,val in cert.items()) or prever(r,cert) is not p:return False
        # Independent check of minimal certificate against observed complete row.
        return testemunha(r,[(f,label)])["certificado_minimo_predicao"]==cert
    except (ValueError,TypeError,KeyError,AttributeError):return False

def grupos_split(exemplos,semente=11,frac=.3):
    """Exactly grouping identical attribute vectors before train/holdout; no label leaks across groups."""
    import random
    gs=defaultdict(list)
    for a,r in exemplos:gs[tuple(sorted(a.items()))].append((a,r))
    vals=list(gs.values());random.Random(semente).shuffle(vals)
    corte=max(4,min(len(vals)-2,int(len(vals)*(1-frac)))) if len(vals)>=8 else len(vals)
    tr=[x for g in vals[:corte] for x in g];ho=[x for g in vals[corte:] for x in g]
    assert not ({tuple(sorted(a.items())) for a,_ in tr}&{tuple(sorted(a.items())) for a,_ in ho})
    return tr,ho

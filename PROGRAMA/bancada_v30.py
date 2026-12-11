"""Bancada reproduzível: 7 verificadores anteriores + 5 novos por ciclo."""
import argparse, random, time, hashlib, json
from pathlib import Path
from bancada import caso as anterior, assert_eq
from descoberta import alcance, relacionais, sequencias, numericas, numero
from fabrica import atomico

def caso(i):
    r=anterior(10000+i); rng=random.Random(387731+i)
    def run(k,f):
        try:f();r[k]=None
        except Exception as e:r[k]=f'{type(e).__name__}: {e}'
    def grafo():
        n=rng.randrange(2,9); nodes=list(map(str,range(n))); edges=[(a,b) for a in nodes for b in nodes if rng.random()<.2]; start=rng.choice(nodes)
        ref={b for a,b in edges if a==start}
        for _ in range(n):ref|={b for a,b in edges if a in ref}
        assert_eq(alcance(edges,start),(ref,True));assert_eq(alcance(edges[::-1]+edges,start),(ref,True))
        lim=rng.randrange(1,n+1); got,ok=alcance(edges,start,lim); assert got<=ref and len(got)<=lim;assert_eq(ok,len(ref)<=lim)
    run('grafo_oraculo',grafo)
    def rel():
        n=rng.randrange(3,8); e=[dict(source=f'{a}{j}',target=f'{b}{j}',type=t) for j in range(n) for a,b,t in [('a','b','r'),('b','c','s'),('a','c','t')]]
        out,ok=relacionais(e,'o'); assert ok;assert any(x['condicao']==['r','s'] and x['conclusao']=='t' and x['suporte']==n for x in out);rng.shuffle(e);assert_eq(relacionais(e+e,'o'),(out,ok));assert_eq(relacionais(e,'o',1),([],False))
    run('composicao_relacional',rel)
    def seq():
        n=rng.randrange(3,8); acts=rng.sample(list('ABCDEFG'),3); e=[dict(caso=str(j),atividade=a,ordem=k) for j in range(n) for k,a in enumerate(acts)];out,amb=sequencias(e,'o');assert_eq(amb,0);assert_eq({(x['condicao'],x['conclusao']) for x in out},set(zip(acts,acts[1:])));rng.shuffle(e);assert_eq(sequencias(e+e,'o'),(out,amb));assert_eq(sequencias([dict(caso='bad',atividade=a,ordem=0) for a in acts],'o'),([],1))
    run('sequencias_isoladas',seq)
    def num():
        shift=rng.randrange(-100,100);direction=rng.choice([True,False]);e=[dict(x=shift+j,y=(j>=20)==direction) for j in range(40)];out=numericas(e,'y','o',seed=11);assert out;assert all(x['estado']=='candidato' and x['acerto_balanceado_holdout']>=.8 for x in out);rng.shuffle(e);assert_eq(numericas(e+e,'y','o',seed=11),out);assert_eq(numericas([dict(x=shift+j,y=True) for j in range(40)],'y','o'),[])
    run('limiares_holdout',num)
    def invalid():
        for v in [True,False,None,{},[],float('nan'),float('inf'),'nan','inf','x']:assert_eq(numero(v),None)
        e=[dict(caso='a',atividade='AB'[j%2],ordem=j) for j in range(rng.randrange(2,30))];assert_eq(sequencias(e,'o'),([],0))
    run('evidencia_invalida',invalid)
    return r

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--ciclos',type=int,default=50000);ap.add_argument('--saida',default='RESULTADOS/bancada_v30.json');ap.add_argument('--retomar',action='store_true');a=ap.parse_args();p=Path(a.saida)
    if not 1<=a.ciclos<=1000000:ap.error('ciclos invalidos')
    h=hashlib.sha256(b''.join(Path(__file__).with_name(n).read_bytes() for n in ['bancada_v30.py','bancada.py','descoberta.py','mre.py','mrc.py','mfo.py','meta.py','fabrica.py','estresse_governanca.py'])).hexdigest()
    st=dict(versao='MRE30',hash_codigo=h,ciclos_concluidos=0,meta=a.ciclos,ataques={},falhas=[],offset_anterior=10000,semente_nova=387731)
    if a.retomar and p.exists():
        st=json.loads(p.read_text());assert st['hash_codigo']==h and not st['falhas'] and st['meta']==a.ciclos
    t=time.monotonic()
    for i in range(st['ciclos_concluidos'],a.ciclos):
        for k,v in caso(i).items():
            s=st['ataques'].setdefault(k,dict(executados=0,passaram=0));s['executados']+=1;s['passaram']+=v is None
            if v is not None:st['falhas'].append(dict(ciclo=i+1,agente=k,erro=v,semente=387731+i))
        st['ciclos_concluidos']=i+1
        if (i+1)%1000==0 or st['falhas']:atomico(p,st)
        if st['falhas']:break
    st['segundos_sessao']=round(time.monotonic()-t,3);atomico(p,st);print(json.dumps(st));return int(bool(st['falhas']))
if __name__=='__main__':raise SystemExit(main())

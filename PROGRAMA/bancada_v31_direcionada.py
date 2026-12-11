"""Bancada de propriedades MRE31. Verificadores programaticos, nao LLMs."""
import argparse, random, time, hashlib, json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from bancada_v30 import caso as anterior
from bancada import assert_eq
from evidencia import grafo_validado, casos_validos, avaliar_temporal, temporais, verificar_evidencia, limite_wilson
from descoberta import sequencias
from fabrica import atomico

def caso(i):
    r={}; rng=random.Random(932817+i)
    # Full previous suite on systematic sample, separate counts.
    if i%100==0:r.update(anterior(50000+i))
    def run(k,f):
        try:f();r[k]=None
        except Exception as e:r[k]=f'{type(e).__name__}: {e}'
    def identidade():
        k=rng.randrange(1,100000); nodes=[{'id':k},{'id':str(k)},{'id':'dup'},{'id':'dup'},{'id':True},{}]; e=[dict(source=k,target=str(k),type='r'),dict(source='dup',target=k),dict(source=True,target=k),dict(source=str(k),target=k,type=[])]
        p,v=grafo_validado(nodes,e);assert_eq((p['ids_unicos'],p['ids_ambiguos'],p['nos_invalidos'],p['arestas_invalidas']),(3,1,2,3));assert_eq(len(v),1);assert v[0]['source']!=v[0]['target'];assert_eq(grafo_validado(nodes[::-1],e[::-1]),(p,v))
    run('identidade_grafo',identidade)
    def temporal():
        casos={str(j):rng.choices('ABC',k=rng.randrange(1,12)) for j in range(rng.randrange(1,8))}
        for t in ('resposta','precedencia'):
            a,b=rng.sample('ABC',2); ativa=a if t=='resposta' else b; ok=0; viol=0; vazio=0
            for seq in casos.values():
                if ativa not in seq:vazio+=1;continue
                if t=='resposta': bom=all(b in seq[k+1:] for k,x in enumerate(seq) if x==a)
                else:bom=all(a in seq[:k] for k,x in enumerate(seq) if x==b)
                ok+=bom;viol+=not bom
            m=avaliar_temporal(casos,a,b,t);assert_eq((m['suporte'],m['violacoes'],m['casos_sem_ativacao']),(ok,viol,vazio));assert_eq(m['amostra'],ok+viol)
    run('temporal_oraculo',temporal)
    def ordem():
        base=2**53+rng.randrange(1000); e=[dict(caso='x',atividade='A',ordem=str(base)),dict(caso='x',atividade='B',ordem=str(base+1))];assert_eq(casos_validos(e),({'x':['A','B']},0));assert_eq(casos_validos(e*2),casos_validos(e));assert_eq(casos_validos(e+[dict(caso='x',atividade='C',ordem='NaN')]),({},1));assert_eq(sequencias(e+[dict(caso='x',atividade='C',ordem='NaN')],'o'),([],1))
    run('ordem_exata_e_caso_invalido',ordem)
    def evid():
        p={j for j in range(12) if rng.random()<.7}; pos={j for j in range(12) if rng.random()<.5}; neg={j for j in range(12) if rng.random()<.5}; m=verificar_evidencia(p,pos,neg); counts=[0]*4
        for j in p: counts[(1 if j in pos else 0)+2*(j in neg)]+=1
        assert_eq([m[k] for k in ('desconhecidas','confirmadas','refutadas','conflitantes')],counts);assert_eq(verificar_evidencia(list(p)*2,pos,neg),m)
    run('mundo_aberto',evid)
    def estat():
        n=rng.randrange(1,10000);k=rng.randrange(n+1); x=limite_wilson(k,n);assert 0<=x<=k/n+1e-12
        if k<n:assert limite_wilson(k+1,n)>=x
        e=[dict(caso=str(j),atividade=a,ordem=k) for j in range(6) for k,a in enumerate('AB')]; rules,_,complete=temporais(e,'o',1);assert_eq((rules,complete),([],False))
    run('incerteza_e_orcamento',estat)
    return r

def bloco(bounds):
    start,end=bounds; stats={};fails=[];done=start
    for i in range(start,end):
        for k,v in caso(i).items():
            s=stats.setdefault(k,[0,0]);s[0]+=1;s[1]+=v is None
            if v is not None:fails.append(dict(ciclo=i+1,agente=k,erro=v,semente=932817+i))
        done=i+1
        if fails:break
    return done,stats,fails

def main():
    p=argparse.ArgumentParser();p.add_argument('--ciclos',type=int,default=100000);p.add_argument('--workers',type=int,default=4);p.add_argument('--saida',default='RESULTADOS/bancada_v31.json');p.add_argument('--retomar',action='store_true');a=p.parse_args();out=Path(a.saida)
    if not 1<=a.ciclos<=1000000 or not 1<=a.workers<=16:p.error('limites invalidos')
    h=hashlib.sha256(b''.join(Path(__file__).with_name(n).read_bytes() for n in ['bancada_v31.py','bancada_v30.py','bancada.py','evidencia.py','descoberta.py','mre.py','mrc.py','mfo.py','meta.py','fabrica.py','estresse_governanca.py'])).hexdigest()
    st=dict(versao='MRE31',hash_codigo=h,ciclos_concluidos=0,meta=a.ciclos,ataques={},falhas=[],offset_v30=50000,semente_nova=932817,segundos_acumulados=0)
    if a.retomar:
        st=json.loads(out.read_text());assert st['hash_codigo']==h and st['meta']==a.ciclos and not st['falhas']
    t=time.monotonic();prev=st['segundos_acumulados'];start=st['ciclos_concluidos']; jobs=[(i,min(i+1000,a.ciclos)) for i in range(start,a.ciclos,1000)]
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        for done,stats,fails in ex.map(bloco,jobs):
            for k,(n,v) in stats.items():
                s=st['ataques'].setdefault(k,dict(executados=0,passaram=0));s['executados']+=n;s['passaram']+=v
            st['ciclos_concluidos']=done;st['falhas'].extend(fails);st['segundos_acumulados']=round(prev+time.monotonic()-t,3);atomico(out,st);print(done,flush=True)
            if fails:break
    return int(bool(st['falhas']))
if __name__=='__main__':raise SystemExit(main())

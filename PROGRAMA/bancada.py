"""Bancada automatizada de propriedades. Cada ciclo usa uma semente independente.
Nao sao agentes LLM; erros interrompem a rodada com checkpoint reproduzivel.
"""
from dataclasses import replace
from collections import Counter
from pathlib import Path
import argparse, random, time, json, itertools, hashlib
from mre import MotorRegras, Regra, Observacao, Verdade
from fabrica import atomico
from estresse_governanca import caso_regra, caso_receita

# Oraculo independente: tabela explicita dos quatro valores (N,F,T,B).
V=[Verdade.DESCONHECIDO,Verdade.FALSO,Verdade.VERDADEIRO,Verdade.CONFLITANTE]
E=[[0,1,0,1],[1,1,1,1],[0,1,2,3],[1,1,3,3]]
OU=[[0,0,2,2],[0,1,2,3],[2,2,2,2],[2,3,2,3]]
NOT=[0,2,1,3]
def oracle(termos, fatos):
    total=1
    for t in termos:
        val=2
        for k,v in t: val=E[val][fatos[k] if v else NOT[fatos[k]]]
        total=OU[total][val]
    return V[total]
def assert_eq(a,b):
    if a!=b: raise AssertionError(f'{a!r} != {b!r}')
def caso(i):
    rng=random.Random(91713+i); m=MotorRegras(i); keys=[f'k{j}' for j in range(rng.randint(2,9))]; fatos={k:rng.randrange(4) for k in keys}; obs=[]
    for k,v in fatos.items():
        if v in (2,3):obs.append(Observacao(k,True,'a'))
        if v in (1,3):obs.append(Observacao(k,False,'b'))
        if rng.random()<.2:obs.append(Observacao(k,None,'c'))
    termos=tuple(tuple((rng.choice(keys),rng.choice([True,False])) for _ in range(rng.randrange(0,5))) for _ in range(rng.randrange(0,5)))
    r=Regra('r',termos,'permitir:acao',rng.randrange(1,9),'validado'); resultados={}
    def rodar(nome,fn):
        try:fn(); resultados[nome]=None
        except Exception as e:resultados[nome]=f'{type(e).__name__}: {e}'
    rodar('oraculo_logico',lambda:assert_eq(m.avaliar(r,obs),oracle(termos,fatos)))
    def permutar():
        ts=list(termos);rng.shuffle(ts);ts=[tuple(rng.sample(t,len(t))) for t in ts]; os=list(obs);rng.shuffle(os);assert_eq(m.avaliar(r,obs),m.avaliar(replace(r,termos=tuple(ts)),os))
    rodar('permutacao',permutar)
    def governanca():
        m.autorizar(r);assert_eq(m.autorizada(r),True)
        for v in [replace(r,estado='publicado'),replace(r,conclusao='proibir:acao'),replace(r,id='outro'),replace(r,camada=r.camada%8+1)]:assert_eq(m.autorizada(v),False)
        c=replace(r,estado='candidato');m.autorizar(c);assert_eq(m.decidir([replace(c,estado='publicado')],obs,'acao'),'sem_decisao')
    rodar('governanca',governanca)
    def tipos():
        for rr,oo in [(replace(r,camada=True),obs),(r,obs+[Observacao(keys[0],rng.choice(['false',0,1,[]]),'bad')]),(replace(r,termos=(((keys[0],1),),)),obs)]:
            try:m.avaliar(rr,oo)
            except ValueError:continue
            raise AssertionError('Entrada invalida aceita')
    rodar('tipos',tipos)
    def binario():
        vs={k:rng.choice([True,False]) for k in keys}; assert_eq(m.funcao(r)(vs),any(all(vs[k]==v for k,v in t) for t in termos))
    rodar('equivalencia_binaria',binario)
    rodar('regressao_governanca',lambda:assert_eq(caso_regra(i)['ok'],True))
    rodar('regressao_receitas',lambda:assert_eq(caso_receita(i)['ok'],True))
    return resultados

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--ciclos',type=int,default=10000);ap.add_argument('--saida',default='RESULTADOS/bancada_v29.json');ap.add_argument('--retomar',action='store_true');a=ap.parse_args()
    if not 1<=a.ciclos<=1000000:ap.error('ciclos fora do limite')
    p=Path(a.saida); fingerprint=hashlib.sha256(b''.join(Path(__file__).with_name(n).read_bytes() for n in ('bancada.py','mre.py','mrc.py','estresse_governanca.py'))).hexdigest(); state={'versao':'MRE29','hash_codigo':fingerprint,'ciclos_concluidos':0,'ataques':{},'falhas':[],'meta':a.ciclos,'parado':False}
    if a.retomar and p.exists():
        state=json.loads(p.read_text());
        if state['hash_codigo']!=fingerprint:raise SystemExit('Codigo mudou; inicie nova rodada para nao misturar resultados')
        if state['falhas']:raise SystemExit('Checkpoint possui falhas; corrija e inicie nova rodada')
    start=time.perf_counter(); state['meta']=a.ciclos
    for i in range(state['ciclos_concluidos'],a.ciclos):
        r=caso(i)
        for k,v in r.items():
            stat=state['ataques'].setdefault(k,{'executados':0,'passaram':0});stat['executados']+=1;stat['passaram']+=v is None
            if v is not None:state['falhas'].append({'ciclo':i+1,'semente':91713+i,'agente':k,'erro':v})
        state['ciclos_concluidos']=i+1
        if state['falhas']:state['parado']=True
        if (i+1)%100==0 or state['parado']:atomico(p,state)
        if state['parado']:break
    state['segundos_sessao']=round(time.perf_counter()-start,3);atomico(p,state);print(json.dumps(state,ensure_ascii=False));return int(bool(state['falhas']))
if __name__=='__main__':raise SystemExit(main())

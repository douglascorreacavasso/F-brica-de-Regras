"""Aprendizado especializado da confirmação de regras MRE, experimental e consultivo.
Somente atributos anteriores ao holdout; o validador original decide.
"""
import hashlib,json,math,random
from pathlib import Path
from grafo_aprendizado import GrafoAprendizado
from mlp_reference import DynamicMLPReference

SCHEMA='mre-calibracao-neural-v1'
PROJETO='Fábrica de Regras'
def contexto(ex,h):
    """Não usar estado, acerto_holdout, contrários, nomes de campos ou rótulos de reserva."""
    if h is None:return None
    if h.acerto_treino is None:return None
    campos={k for a,_ in ex for k in a}
    missing=sum(v is None for a,_ in ex for v in a.values())
    total=sum(len(a)for a,_ in ex)
    termos=h.regra.termos
    return {'acerto_treino':float(h.acerto_treino),'n_log':min(4.,math.log1p(len(ex))/3),
            'n_campos':min(4.,len(campos)/8),'frac_ausentes':missing/max(1,total),
            'termos':min(4.,len(termos)/4),'literais':min(4.,sum(len(t)for t in termos)/12)}
def base_meta(x,n):
    # Formula de confiança atual da Metacognicao, sem acessar h.acerto_holdout.
    return max(0.,min(1.,(x['acerto_treino']-.5)*2))*(1-math.exp(-n/15))
def fit(rows):
    m=DynamicMLPReference();rng=random.Random(312)
    for _ in range(8):
        seq=sorted(rows,key=lambda r:r['id']);rng.shuffle(seq)
        for item in seq:m.learn(item['x'],item['y'])
    return m
def base_bins(rows):
    """Baseline forte: calibração empírica com retração à taxa global."""
    prior=(1+sum(r['y']for r in rows))/(2+len(rows))
    def key(x):return (int(x['acerto_treino']>=.9),int(x['termos']>=.5),int(x['n_log']>=1.0))
    bins={}
    for r in rows:
        k=key(r['x']);n,y=bins.get(k,(0,0));bins[k]=(n+1,y+r['y'])
    return lambda x:(bins.get(key(x),(0,0))[1]+4*prior)/(bins.get(key(x),(0,0))[0]+4)
def group_id(origem):return hashlib.sha256(('mre-grupo-v1:'+str(origem)).encode()).hexdigest()
class Calibrador:
    def __init__(self,caminho):self.caminho=Path(caminho)
    def _read(self):
        g=GrafoAprendizado(self.caminho,PROJETO)
        try:return g.exportar_mnemos()
        finally:g.fechar()
    def rows(self):
        result=[]
        for e in self._read():
            q=e.get('x',{}).get('contexto')or{}
            if q.get('schema')!=SCHEMA or not isinstance(q.get('features'),dict) or not q.get('grupo'):continue
            f=q['features']
            if set(f)!={'acerto_treino','n_log','n_campos','frac_ausentes','termos','literais'} or any(type(v)not in(int,float)or not math.isfinite(v) or not 0<=v<=4 for v in f.values()):continue
            if type(q.get('n'))is not int or not 6<=q['n']<=10000:continue
            result.append({'id':e['event_id'],'grupo':q['grupo'],'x':f,'n':q['n'],'y':int(e['y'])})
        return result[-2000:]
    def prever(self,x,grupo):
        rows=[r for r in self.rows() if r['grupo']!=grupo]
        gs={r['grupo']for r in rows};hold={g for g in gs if int(g[:8],16)%5==0}
        train=[r for r in rows if r['grupo']not in hold];valid=[r for r in rows if r['grupo']in hold]
        result={'estado':'dados_insuficientes','estimativa':None,'grupos':len(gs),'experiencias':len(rows),'consultivo':True,
                'aviso':'Não é prova nem autorização de regra.'}
        if len(gs)<30 or len(train)<24 or len(valid)<12 or len({r['y']for r in train})<2 or len({r['y']for r in valid})<2:return result
        modelo=fit(train);brier=lambda fn:sum((fn(r)-r['y'])**2 for r in valid)/len(valid)
        b0=brier(lambda r:base_meta(r['x'],r['n']));b1=brier(lambda r:modelo.probability(r['x']));bins=base_bins(train);b2=brier(lambda r:bins(r['x']));prior=sum(r['y']for r in train)/len(train);b3=brier(lambda r:prior)
        result.update(brier_base=b0,brier_candidato=b1,brier_calibracao_empirica=b2,brier_prevalencia=b3,holdout=len(valid),capacidade=modelo.n,crescimento=modelo.growth)
        if b1<min(b0,b2,b3):result.update(estado='candidato_consultivo',estimativa=round(modelo.probability(x),4))
        else:result['estado']='nao_superou_base'
        return result
    def aprender(self,ex,h,origem,semente):
        x=contexto(ex,h)
        if x is None or h.acerto_holdout is None:return {'estado':'sem_evidencia_holdout','estimativa':None,'consultivo':True}
        grupo=group_id(origem);pred=self.prever(x,grupo)
        eid=hashlib.sha256(json.dumps([SCHEMA,grupo,semente,x],sort_keys=True).encode()).hexdigest()
        g=GrafoAprendizado(self.caminho,PROJETO)
        try:
            g.registrar('inducao-mre','calibrar:neural','holdout-validado' if h.estado=='validado_holdout' else 'holdout-nao-validado',
              h.estado=='validado_holdout',contexto={'schema':SCHEMA,'grupo':grupo,'features':x,'n':len(ex)},evento_id=eid)
        finally:g.fechar()
        return pred

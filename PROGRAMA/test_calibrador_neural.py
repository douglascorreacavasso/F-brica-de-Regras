import unittest,tempfile,random,itertools,json,subprocess,sys,math
from pathlib import Path
from fabrica import analisar
from mre import MotorRegras
from calibrador_neural import Calibrador,contexto,base_meta,base_bins,fit,group_id
from grafo_aprendizado import GrafoAprendizado

# Different underlying rule families and independent seeds, no user data.
TRAIN=['x0','and2','xor2','or2','random','and3']
TEST=['equal2','xor3','majority','atmost1','mixed','random-holdout']
def dados(fam,seed):
    rng=random.Random(seed)
    def y(v):
        a,b,c,d,e=v
        return {'x0':a,'and2':a and b,'xor2':a!=b,'or2':a or b,'random':rng.random()<.5,'and3':a and b and c,
                'equal2':a==c,'xor3':a^b^c,'majority':sum(v)>=3,'atmost1':sum(v)<=1,'mixed':(a and b)or(c and d and e),
                'random-holdout':rng.random()<.5}[fam]
    rows=[]
    for v in itertools.product([False,True],repeat=5):
        yy=bool(y(v))
        # independent synthetic noise schedule shared by all methods, determined before benchmark
        if rng.random()<[0.,.03,.08,.18][seed%4]: yy=not yy
        rows.append((dict(zip('abcde',v)),bool(yy)))
    return rows
class TestCalibrador(unittest.TestCase):
    def test_cli_real_preserva_e_deduplica(self):
        with tempfile.TemporaryDirectory() as d:
            d=Path(d);p=d/'fixture.json';p.write_text(json.dumps([dict(x,rotulo=y)for x,y in dados('x0',0)]))
            normal=analisar(p)
            for _ in range(2):
                r=subprocess.run([sys.executable,'fabrica.py',str(p),'--banco',str(d/'regras.sqlite'),'--calibrar-neural'],capture_output=True,text=True,check=True)
                obj=json.loads(r.stdout);self.assertEqual(obj['regras'],json.loads(json.dumps(normal['regras'])));self.assertIsNone(obj['aprendizado_experimental']['estimativa'])
            cal=Calibrador(d/'grafo-aprendizado.sqlite');self.assertEqual(len(cal.rows()),1)
            g=GrafoAprendizado(cal.caminho,'Fábrica de Regras')
            try:
                exported=g.exportar_mnemos();self.assertEqual(len(exported),1);self.assertNotIn('fixture.json',json.dumps(exported))
            finally:g.fechar()
    def test_sem_vazamento(self):
        ex=dados('xor2',4);h=MotorRegras(4).induzir(ex);prev=contexto(ex,h)
        h.estado='validado_holdout' if h.estado!='validado_holdout' else 'rejeitado'
        h.acerto_holdout=0.1234
        self.assertEqual(prev,contexto(ex,h))
    def test_holdout_por_familias_brier(self):
        train=[];test=[]
        with tempfile.TemporaryDirectory() as d:
            c=Calibrador(Path(d)/'g.sqlite')
            for fam in TRAIN:
                for seed in range(8):
                    ex=dados(fam,seed);h=MotorRegras(seed).induzir(ex)
                    c.aprender(ex,h,f'{fam}:{seed}',seed)
            train=c.rows();self.assertEqual(len(train),48)
            m=fit(train);bins=base_bins(train);means=sum(r['y']for r in train)/len(train)
            for fam in TEST:
                for seed in range(100,106):
                    ex=dados(fam,seed);h=MotorRegras(seed).induzir(ex);x=contexto(ex,h);y=int(h.estado=='validado_holdout')
                    test.append((x,y,base_meta(x,len(ex))))
            assert len({y for _,y,_ in test})==2,[(f,sum(1 for _,y,_ in test if y))for f in TEST]
            b=lambda f:sum((f(x,z)-y)**2 for x,y,z in test)/len(test)
            res={'train':len(train),'holdout':len(test),'train_families':TRAIN,'holdout_families':TEST,'positivos_holdout':sum(y for _,y,_ in test),'brier_meta':b(lambda x,z:z),'brier_prevalencia':b(lambda x,z:means),'brier_calibracao_empirica':b(lambda x,z:bins(x)),'brier_neural':b(lambda x,z:m.probability(x)),'capacity':m.n,'growth':m.growth,'data':'synthetic boolean families; labels native MRE validation'}
            print('EVIDENCIA_REGRAS '+json.dumps(res))
            self.assertEqual(len(test),36);self.assertLessEqual(m.n,32)
            self.assertEqual(len(c.rows()),48) # test never inserted
if __name__=='__main__':unittest.main()

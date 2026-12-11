import unittest, tempfile, json
from pathlib import Path
from descoberta import alcance, relacionais, sequencias, numericas, numero
from fabrica import analisar, Banco
class TestDescoberta(unittest.TestCase):
    def test_ciclo(self):self.assertEqual(alcance([('a','b'),('b','a')],'a'),({'a','b'},True))
    def test_limite(self):self.assertEqual(alcance([('a','b'),('b','c')],'a',1),({'b'},False))
    def test_relacao(self):
        e=[dict(source=f'{a}{i}',target=f'{b}{i}',type=r) for i in range(4) for a,b,r in [('a','b','r'),('b','c','s'),('a','c','t')]]
        rules,ok=relacionais(e,'x');self.assertTrue(ok);self.assertTrue(any(r['condicao']==['r','s'] and r['conclusao']=='t' for r in rules));self.assertEqual(relacionais(e,'x',1),([],False))
    def test_sequencia(self):
        e=[dict(caso=str(i),atividade=a,ordem=j) for i in range(4) for j,a in enumerate('AB')];r,_=sequencias(e,'x');self.assertEqual([(x['condicao'],x['conclusao']) for x in r],[('A','B')]);self.assertEqual(sequencias(e+e,'x'),sequencias(e,'x'))
    def test_ambiguidade(self):self.assertEqual(sequencias([dict(caso='1',atividade=a,ordem=0) for a in 'AB'],'x'),([],1))
    def test_numero(self):self.assertIsNone(numero(True));self.assertIsNone(numero('nan'));self.assertIsNone(numero('inf'))
    def test_limiar(self):
        e=[dict(x=i,rotulo=i>=50) for i in range(100)];r=numericas(e,'rotulo','x');self.assertTrue(r);self.assertEqual(r,numericas(e*2,'rotulo','x'));self.assertFalse(numericas([dict(x=i,rotulo=True) for i in range(100)],'rotulo','x'))
    def test_integracao(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'e.json';p.write_text(json.dumps([dict(caso=str(i),atividade=a,ordem=j) for i in range(5) for j,a in enumerate('AB')]))
            a=analisar(p);self.assertTrue(any(r['tipo']=='sequencia_observada' for r in a['regras']));b=Banco(Path(d)/'b.db');b.salvar(a);b.exportar(Path(d)/'out.json');self.assertFalse(json.loads((Path(d)/'out.json').read_text(encoding="utf-8"))['autorizacao_automatica'])
if __name__=='__main__':unittest.main()

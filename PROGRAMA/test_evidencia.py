import unittest,tempfile,json
from pathlib import Path
from evidencia import grafo_validado,casos_validos,temporais,avaliar_temporal,verificar_evidencia,limite_wilson
from descoberta import sequencias
from fabrica import analisar,Banco
class TestEvidencia(unittest.TestCase):
    def test_grafo_identidade(self):
        p,v=grafo_validado([{'id':1},{'id':'1'},{'id':True},{'id':'d'},{'id':'d'}],[{'source':1,'target':'1'},{'source':'d','target':1}]);self.assertEqual(p['arestas_invalidas'],1);self.assertNotEqual(v[0]['source'],v[0]['target']);self.assertEqual(p['ids_ambiguos'],1)
    def test_exclusao_caso(self):
        e=[dict(caso='c',atividade='A',ordem=0),dict(caso='c',atividade='B',ordem='nan')];self.assertEqual(casos_validos(e),({},1));self.assertEqual(sequencias(e,'x'),([],1))
    def test_ordem_exata(self):
        e=[dict(caso='c',atividade=a,ordem=str(2**53+j)) for j,a in enumerate('AB')];self.assertEqual(casos_validos(e),({'c':['A','B']},0))
    def test_nao_vacuo(self):
        m=avaliar_temporal({'a':['A','B','A'],'b':['C'],'c':['A','C','B']},'A','B','resposta');self.assertEqual((m['suporte'],m['violacoes'],m['casos_sem_ativacao']),(1,1,1));self.assertEqual(m['contraexemplos'],['a'])
    def test_precedencia(self):
        m=avaliar_temporal({'a':['B','A','B'],'b':['A','C','B']},'A','B','precedencia');self.assertEqual(m['contraexemplos'],['a'])
    def test_mundo_aberto(self):
        self.assertEqual(verificar_evidencia([1,2,3,4],[1,3],[2,3]),dict(confirmadas=1,refutadas=1,conflitantes=1,desconhecidas=1,total=4,precisao_conhecida=.5))
    def test_wilson(self):
        self.assertLess(limite_wilson(3,3),limite_wilson(30,30));self.assertEqual(limite_wilson(0,10),0)
    def test_temporal_integrado(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'eventos.json';p.write_text(json.dumps([dict(caso=str(i),atividade=a,ordem=j) for i in range(8) for j,a in enumerate('ACB')]));a=analisar(p);self.assertTrue(any(r['tipo']=='temporal_resposta' and r['condicao']=='A' and r['conclusao']=='B' for r in a['regras']));b=Banco(Path(d)/'db');b.salvar(a);b.exportar(Path(d)/'exp.json');e=json.loads((Path(d)/'exp.json').read_text(encoding="utf-8"));self.assertFalse(e['autorizacao_automatica']);self.assertTrue(any(r['conteudo']['tipo']=='temporal_precedencia' for r in e['regras']))
    def test_orcamento(self):
        e=[dict(caso=str(i),atividade=a,ordem=j) for i in range(8) for j,a in enumerate('AB')];self.assertEqual(temporais(e,'o',1),([],0,False))
if __name__=='__main__':unittest.main()

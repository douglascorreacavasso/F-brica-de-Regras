import unittest,tempfile,itertools
from pathlib import Path
from dataclasses import asdict,replace
from mre import MotorRegras,Regra,Observacao
from auditoria_promocao import chave,prever,testemunha,registro_rejeicao,valida_registro,grupos_split
from fabrica import Banco
class Teste(unittest.TestCase):
    def setUp(self):
        self.r=Regra('A',((('x',True),('y',True)),(('z',False),)), 'permitir:teste',8,'candidato')
        self.ex=[({'x':True,'y':True,'z':True},False),({'x':False,'y':False,'z':False},False)]
        self.cert=registro_rejeicao(self.r,self.ex,'fixture')
        self.t=tempfile.TemporaryDirectory(); self.b=Banco(Path(self.t.name)/'fixture.db')
    def tearDown(self):self.t.cleanup()
    def análise(self,estado,r=None):
        r=r or self.r
        return {'perfil':{},'avisos':[], 'regras':[{'tipo':'proposicional','regra':asdict(r),'estado':estado,'origem':'fixture','contraexemplos':self.ex,'auditoria_rejeicao':self.cert}]}
    def test_certificado_minimo(self):
        self.assertTrue(valida_registro(self.r,self.cert));q=self.cert['contraexemplo'];self.assertEqual(q['certificado_minimo_predicao'],{'z':False});self.assertFalse(q['linha_completa']['rotulo_observado']);self.assertTrue(q['linha_completa']['previsao']);self.assertIsNone(prever(self.r,{}))
    def test_rejeicao_persistente(self):
        self.b.salvar(self.análise('rejeitado'));self.assertTrue(self.b.rejeitada(chave(self.r)));b=Banco(self.b.caminho);self.assertTrue(b.rejeitada(chave(self.r)))
    def test_promocao_preserva_memoria(self):
        self.b.salvar(self.análise('rejeitado'));counts=self.b.resumo();with_exc=lambda:self.b.salvar(self.análise('aprovado',replace(self.r,id='outro',estado='aprovado')))
        self.assertRaises(ValueError,with_exc);self.assertEqual(self.b.resumo(),counts)
    def test_nested_estado(self):
        self.b.salvar(self.análise('rejeitado'));self.assertRaises(ValueError,self.b.salvar,self.análise('candidato',replace(self.r,estado='publicado')))
    def test_manifesto_falsificado(self):
        self.b.salvar(self.análise('rejeitado'));m=self.b.motor();r=replace(self.r,id='B',estado='aprovado');obs=[Observacao('z',False,'fixture')];self.assertRaises(ValueError,m.autorizar,r);self.assertEqual(m.decidir([r],obs,'teste',manifesto={r.id:r.assinatura()}),'sem_decisao')
    def test_semantica_id_estado_ordem(self):
        t=replace(self.r,id='outro',estado='aprovado',termos=((('z',False),),(('y',True),('x',True)),(('z',False),('y',True))))
        self.assertEqual(chave(t),chave(self.r))
    def test_equivalencia_booleana(self):
        a=Regra('simples',((('y',True),),),'permitir:teste')
        b=Regra('redundante',((('x',False),('y',True)),(('x',True),('y',True))),'permitir:teste')
        self.assertEqual(chave(a),chave(b))
    def test_evidencia_adulterada(self):
        d=dict(self.cert,assinatura_semantica='0'*64);self.assertFalse(valida_registro(self.r,d))
    def test_regra_sem_contraexemplo(self):
        self.assertIsNone(testemunha(self.r,[({'z':False},True)]))
    def test_grupos_nao_vazam(self):
        ex=[(dict(zip('abcd',x)),x[0]) for x in itertools.product([False,True],repeat=4)]*4
        tr,ho=grupos_split(ex);self.assertFalse({tuple(sorted(a.items())) for a,_ in tr}&{tuple(sorted(a.items())) for a,_ in ho})
    def test_historico_legado(self):
        a=self.análise('rejeitado');self.b.salvar(a)
        with self.b.con() as c:c.execute('DELETE FROM rejeicoes')
        self.assertTrue(self.b.rejeitada(chave(self.r)))
        self.assertRaises(ValueError,self.b.salvar,self.análise('aprovado'))
    def test_outra_regra_manual(self):
        self.b.salvar(self.análise('rejeitado'));m=self.b.motor();r=Regra('independente',((('teste',True),),),'permitir:teste',8,'aprovado');m.autorizar(r);self.assertEqual(m.decidir([r],[Observacao('teste',True,'fixture')],'teste'),'permitido')
if __name__=='__main__':unittest.main()

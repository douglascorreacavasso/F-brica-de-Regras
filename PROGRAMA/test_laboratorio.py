import json, tempfile, unittest
from pathlib import Path
from fabrica import Banco
from laboratorio import CENARIOS, executar_cenario, salvar_relatorio

class TestLaboratorio(unittest.TestCase):
    def test_cenarios_e_isolamento(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); b=Banco(p/'real.sqlite'); before=p.joinpath('real.sqlite').read_bytes(); resultados={}
            for key,*_ in CENARIOS:
                with self.subTest(cenario=key):
                    r=executar_cenario(key); self.assertEqual(r['automatico'],'aprovado',r); self.assertFalse(r['autorizacao_automatica']); resultados[key]=dict(r,avaliacao='Aprovado pelo tester',observacao='Exemplo de avaliação')
            self.assertEqual(b.resumo(),{'analises':0,'regras':0}); self.assertEqual(before,p.joinpath('real.sqlite').read_bytes()); salvar_relatorio(p/'relatorio.json',resultados); data=json.loads((p/'relatorio.json').read_text(encoding='utf-8')); self.assertEqual(data['executados'],8); self.assertTrue(all(r['avaliacao']=='Aprovado pelo tester' for r in data['cenarios']))
    def test_cenario_invalido(self):
        with self.assertRaises(ValueError): executar_cenario('nao-existe')
if __name__=='__main__':unittest.main()

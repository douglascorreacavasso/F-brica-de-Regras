import json, tempfile, unittest
from pathlib import Path
from types import SimpleNamespace
from fabrica import analisar
from interface import aprender_analise, uso_do_banco


class GrafoTest(unittest.TestCase):
    def test_analises_ensinam_reabrem_sugerem_e_exportam(self):
        with tempfile.TemporaryDirectory() as d:
            banco = SimpleNamespace(caminho=Path(d) / 'regras.sqlite3')
            bom, vazio = Path(d) / 'segredo.txt', Path(d) / 'nada.json'
            bom.write_text('Se chove então o solo fica molhado', encoding='utf-8')
            vazio.write_text('{quebrado', encoding='utf-8')
            for _ in range(3): aprender_analise(banco, bom, analisar(bom))
            with self.assertRaises(Exception): analisar(vazio)
            aprender_analise(banco, vazio, None)
            s = uso_do_banco(banco).sugerir('arquivo')
            self.assertEqual([(x['acao'], x['acertos'], x['erros']) for x in s], [('analisar:texto', 3, 0), ('analisar:json', 0, 1)])
            e = uso_do_banco(banco).exportar_mnemos()
            self.assertEqual({'project','task','schema_id','x','y','event_id','source'}-set(e[0]), set())
            self.assertNotIn('segredo', json.dumps(e))


if __name__ == '__main__': unittest.main()

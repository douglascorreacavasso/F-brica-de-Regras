import unittest, tempfile, json, wave, struct, itertools, os
from pathlib import Path
from dataclasses import replace
from fabrica import analisar,Banco,hash_obj
from mre import MotorRegras,Regra,Observacao,Verdade
from meta import Metacognicao
class TestFabrica(unittest.TestCase):
    def setUp(self): self.tmp=tempfile.TemporaryDirectory();self.p=Path(self.tmp.name)
    def tearDown(self):self.tmp.cleanup()
    def arquivo(self,n,t):p=self.p/n;p.write_text(t,encoding='utf-8');return p
    def test_texto(self):
        r=analisar(self.arquivo('a.txt','Se chove então molha.\ntexto'));self.assertEqual(r['perfil']['tipo'],'texto');self.assertEqual(r['regras'][0]['estado'],'candidato')
    def test_csv(self):
        p=self.arquivo('a.csv','a;b;rotulo\ntrue;false;true\nfalse;true;false\ntrue;true;true\nfalse;false;false\ntrue;true;true\nfalse;false;false\n');r=analisar(p);self.assertTrue(any(x['tipo']=='proposicional' for x in r['regras']))
    def test_jsonl(self):
        r=analisar(self.arquivo('a.jsonl','{"a":1}\n{"a":2}\n'));self.assertEqual(r['perfil']['registros'],2)
    def test_grafo(self):
        p=self.arquivo('g.json',json.dumps({'nodes':[{'id':'x'},{'id':'y'}],'edges':[{'source':'x','target':'y'},{'source':'x','target':'z'}]}));r=analisar(p);self.assertEqual(r['perfil']['arestas_invalidas'],1)
    def test_imagem(self):
        from PIL import Image
        p=self.p/'i.png';Image.new('RGB',(25,10),(255,10,0)).save(p);r=analisar(p);self.assertEqual(r['perfil']['media_rgb'],[255,10,0])
    def test_audio(self):
        p=self.p/'x.wav'
        with wave.open(str(p),'wb') as f:f.setnchannels(1);f.setsampwidth(2);f.setframerate(8000);f.writeframes(struct.pack('<800h',*([0]*800)))
        self.assertAlmostEqual(analisar(p)['perfil']['duracao'],.1)
    def test_video(self):
        try:import cv2,numpy as np
        except ImportError:self.skipTest('OpenCV ausente')
        p=self.p/'v.avi';w=cv2.VideoWriter(str(p),cv2.VideoWriter_fourcc(*'MJPG'),10,(32,32))
        if not w.isOpened():self.skipTest('Codec MJPG indisponivel')
        for i in range(10):w.write(np.full((32,32,3),i*20,dtype=np.uint8))
        w.release();r=analisar(p);self.assertTrue(r['perfil']['primeiro_quadro_decodificado']);self.assertAlmostEqual(r['perfil']['duracao'],1)
    def test_persistencia_exportacao(self):
        a=analisar(self.arquivo('a.txt','Se A então B'));b=Banco(self.p/'db.sqlite');self.assertEqual(b.salvar(a),b.salvar(a));self.assertEqual(b.resumo(),{'analises':1,'regras':1});b=Banco(self.p/'db.sqlite');b.exportar(self.p/'saida.json');r=json.loads((self.p/'saida.json').read_text(encoding="utf-8"));self.assertFalse(r['autorizacao_automatica']);self.assertEqual(r['regras'][0]['hash'],hash_obj(r['regras'][0]['conteudo']))
    def test_versionamento(self):
        a=analisar(self.arquivo('a.txt','Se A então B'));b=Banco(self.p/'db.sqlite');b.salvar(a);a['regras'][0]['aviso']='nova evidencia';b.salvar(a);b.exportar(self.p/'s.json');r=json.loads((self.p/'s.json').read_text(encoding="utf-8"));self.assertEqual([x['versao'] for x in r['regras']],[1,2])
    def test_entrada_invalida(self):
        with self.assertRaises(ValueError):analisar(self.arquivo('x.exe','x'))
    def test_duplicados(self):
        h=MotorRegras().induzir([({'x':True},True)]*10);self.assertNotEqual(h.estado,'validado_holdout')
    def test_desbalanceamento(self):
        ex=[(dict(zip('abcdef',v)),False) for v in itertools.product([False,True],repeat=6)];h=MotorRegras().induzir(ex);self.assertNotEqual(h.estado,'validado_holdout')
    def test_identidade(self):
        ex=[({'x':True},True),({'x':False},False)]*5;m=MotorRegras();self.assertNotEqual(m.induzir(ex,conclusao='a').regra.id,m.induzir(ex,conclusao='b').regra.id)
    def test_desconhecido(self):
        m=MotorRegras();r=Regra('a',((('x',False),),),'a');self.assertIs(m.avaliar(r,[Observacao('x',None,'s')]),Verdade.DESCONHECIDO);self.assertIsNone(m.funcao(r)({'x':None}))
    def test_orcamento(self):
        ex=[({f'k{k}':bool((i+k)%2) for k in range(100)},bool(i%2)) for i in range(10)]
        with self.assertRaises(ValueError):MotorRegras().induzir(ex)
    def test_meta_prova(self):
        ex=[(dict(zip('abcdef',v)),v[0]) for v in itertools.product([False,True],repeat=6)];m=Metacognicao();h,r=m.resolver('mre',ex);self.assertEqual(r['grupos_prova'],16);self.assertIn('prova_externa',r)
    def test_meta_escassez(self):
        m=Metacognicao();h,r=m.resolver('mre',[({'x':True},True)]*20);self.assertEqual(r['estado'],'candidato');self.assertEqual(m.exp['biblioteca']['mre'],[])
if __name__=='__main__':unittest.main()

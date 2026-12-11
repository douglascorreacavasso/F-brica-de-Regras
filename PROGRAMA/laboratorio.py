"""Cenários didáticos sintéticos, com oráculos independentes e base temporária."""
from identidade_app import VERSION
import json, tempfile, wave
from pathlib import Path
from fabrica import analisar, Banco, atomico, agora

CENARIOS = [
 ('texto','01 · Regra de texto','Identificar uma condição explícita e a consequência.','Um jardim fictício: se chove então o solo fica molhado.','Uma condicional candidata, com condição chove e conclusão o solo fica molhado.','A frase é uma hipótese extraída, não uma comprovação física.'),
 ('numero','02 · Limite numérico','Aprender um limite a partir de exemplos rotulados.','100 sensores fictícios, valores 0–99; alerta verdadeiro a partir de 50.','Uma regra de limiar no campo temperatura, com acerto balanceado de validação de pelo menos 80%.','O limite é estimado, não necessariamente 50 exatos. Não autoriza um alarme real.'),
 ('grafo','03 · Relações em grafo','Descobrir uma relação composta.','Quatro grupos fictícios: pessoa pertence a equipe; equipe atua em projeto; pessoa participa do projeto.','Composição pertence + atua → participa, com suporte de quatro pares.','Uma ligação ausente não significa falsidade.'),
 ('tempo','04 · Ordem e exceção','Descobrir resposta e precedência com contraexemplo.','Oito pedidos fictícios: sete são abertos, revisados e concluídos; um não é concluído.','Regra temporal de resposta abrir → concluir; sete suportes e uma violação.','Uma sequência frequente não é uma obrigação universal.'),
 ('imagem','05 · Perfil de imagem','Distinguir perfil técnico de regra semântica.','Imagem sintética de 32 × 24 pixels, cor uniforme RGB 80, 120, 160.','Dimensões e médias RGB corretas; nenhuma regra semântica inventada.','O motor não reconhece objetos nem aprende transformações visuais sozinho.'),
 ('audio','06 · Perfil de áudio','Verificar amostra de áudio em silêncio.','WAV mono, 8.000 Hz, duração de 1 segundo, silêncio sintético.','Taxa 8.000, duração de 1 segundo e silêncio identificado; nenhuma regra semântica.','O motor não transcreve a fala.'),
 ('video','07 · Perfil de vídeo','Verificar decodificação e mudança visual.','AVI sintético com três quadros de brilho crescente.','Primeiro quadro decodificado, pelo menos dois quadros amostrados e mudança positiva.','O motor não interpreta ações nem relações causais.'),
 ('erro','08 · Entrada inválida','Verificar tratamento de erro sem gravar dados incorretos.','JSON sintético com registros em formato inválido.','Erro controlado; nenhuma análise nem regra gravada.','Uma rejeição esperada é sucesso do teste, não falha do programa.'),
]

def preparar(chave, pasta):
    p=Path(pasta)
    def js(nome, obj):
        f=p/nome; f.write_text(json.dumps(obj,ensure_ascii=False),encoding='utf-8'); return f
    if chave=='texto':
        f=p/'jardim.txt'; f.write_text('Se chove então o solo fica molhado',encoding='utf-8'); return f
    if chave=='numero': return js('sensores.json',[dict(temperatura=i,rotulo=i>=50) for i in range(100)])
    if chave=='grafo':
        return js('projetos.json',{'nodes':[{'id':f'{x}{i}'} for i in range(4) for x in 'PEJ'], 'edges':[dict(source=f'{a}{i}',target=f'{b}{i}',type=t) for i in range(4) for a,b,t in [('P','E','pertence'),('E','J','atua'),('P','J','participa')]]})
    if chave=='tempo': return js('pedidos.json',[dict(caso=str(i),atividade=a,ordem=j) for i in range(8) for j,a in enumerate(['abrir','revisar','concluir'] if i<7 else ['abrir','revisar'])])
    if chave=='imagem':
        from PIL import Image
        f=p/'cores.png'; Image.new('RGB',(32,24),(80,120,160)).save(f); return f
    if chave=='audio':
        f=p/'silencio.wav'
        with wave.open(str(f),'wb') as w: w.setparams((1,2,8000,0,'NONE','not compressed')); w.writeframes(b'\0\0'*8000)
        return f
    if chave=='video':
        import cv2, numpy as np
        f=p/'quadros.avi'; w=cv2.VideoWriter(str(f),cv2.VideoWriter_fourcc(*'MJPG'),5,(32,32))
        try:
            if not w.isOpened(): raise RuntimeError('Codec MJPG indisponível')
            for i in range(3): w.write(np.full((32,32,3),i*80,dtype=np.uint8))
        finally: w.release()
        return f
    if chave=='erro': return js('invalido.json',{'registros':{'invalido':1}})
    raise ValueError('Cenário desconhecido')

def verificar(chave,a):
    p=a['perfil']; r=a['regras']
    if chave=='texto': return any(x['tipo']=='condicional_textual' and x['condicao']=='chove' and x['conclusao']=='o solo fica molhado' for x in r)
    if chave=='numero': return any(x['tipo']=='limiar_numerico' and x['condicao']['campo']=='temperatura' and x['acerto_balanceado_holdout']>=.8 for x in r)
    if chave=='grafo': return any(x['tipo']=='composicao_relacional' and x['condicao']==['pertence','atua'] and x['conclusao']=='participa' and x['suporte']==4 for x in r)
    if chave=='tempo': return any(x['tipo']=='temporal_resposta' and x['condicao']=='abrir' and x['conclusao']=='concluir' and x['suporte']==7 and x['violacoes']==1 for x in r)
    if chave=='imagem': return p['largura']==32 and p['altura']==24 and p['media_rgb']==[80,120,160] and not r
    if chave=='audio': return p['taxa']==8000 and p['duracao']==1 and p['silencio_amostra'] and not r
    if chave=='video': return p['primeiro_quadro_decodificado'] and p['quadros_amostrados']>=2 and p['mudanca_visual_media']>0 and not r
    return False

def executar_cenario(chave):
    with tempfile.TemporaryDirectory(prefix='mre_beta_') as d:
        p=Path(d); f=preparar(chave,p); banco=Banco(p/'laboratorio.sqlite'); erro=None; a=None
        try: a=analisar(f); banco.salvar(a)
        except Exception as e: erro=f'{type(e).__name__}: {e}'
        resumo=banco.resumo(); banco.exportar(p/'export.json'); export=json.loads((p/'export.json').read_text(encoding='utf-8'))
        if chave=='erro': ok=erro is not None and erro.startswith('ValueError: Campo registros deve ser lista') and resumo=={'analises':0,'regras':0}
        else: ok=erro is None and bool(verificar(chave,a)) and resumo['analises']==1
        ok=ok and export['autorizacao_automatica'] is False
        return {'cenario':chave,'data':agora(),'automatico':'aprovado' if ok else 'falhou','resultado':a,'erro':erro,'banco_isolado':resumo,'autorizacao_automatica':export['autorizacao_automatica']}

def salvar_relatorio(p, resultados):
    atomico(p, {'schema':'mre.beta/1','versao':VERSION,'dados':'sinteticos; banco isolado','cenarios':list(resultados.values()),'total_cenarios':len(CENARIOS),'executados':len(resultados)})

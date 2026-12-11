"""Teste de integração visual por comandos reais de botões, com diálogos simulados."""
import tkinter as tk
from tkinter import ttk, filedialog
import tempfile, pathlib, json, time
from fabrica import Banco
from interface import App
from identidade_app import registrar_identidade, aplicar_icone, aplicar_icone_nativo

with tempfile.TemporaryDirectory() as d:
    p=pathlib.Path(d); (p/'a.txt').write_text('Se chove então molha',encoding='utf-8'); b=Banco(p/'db.sqlite')
    filedialog.askopenfilenames=lambda **k: [str(p/'a.txt')]
    filedialog.asksaveasfilename=lambda **k: str(p/('beta.json' if k.get('initialfile')=='relatorio-beta-mre.json' else k.get('initialfile') or 'saida.json'))
    registrar_identidade(); root=tk.Tk(); aplicar_icone(root); app=App(root,b)
    def walk(w):
        yield w
        for c in w.winfo_children():yield from walk(c)
    def invoke(name):
        btn=next(w for w in walk(root) if isinstance(w,ttk.Button) and w.cget('text')==name);btn.invoke();root.update()
    def wait_for(pred, timeout=20):
        end=time.monotonic()+timeout
        while not pred():
            root.update();time.sleep(.015)
            if time.monotonic()>end:raise AssertionError('timeout da interface')
        root.update()
    root.update(); native=aplicar_icone_nativo(root); assert native['nativo'] is not False; assert app.page=='analise' and app.work_page=='analise'
    assert set(app.nav)=={'analise','biblioteca','historico','inicio'}
    assert app.importar.winfo_ismapped() and not app.back_button.winfo_ismapped()
    assert app.help_button.winfo_ismapped() and app.lesson_button.winfo_ismapped()
    assert not app.beta
    # A primeira ação pode ser a importação, sem abrir nenhum tutorial.
    invoke('Importar e analisar');invoke('Como funciona?');assert app.page=='ajuda';wait_for(lambda:not app.busy)
    invoke('Voltar ao programa');assert app.page=='analise' and not app.back_button.winfo_ismapped()
    assert b.resumo()=={'analises':1,'regras':1};assert len(app.analysis_tree.get_children())==1;assert 'Condicional de texto' in app.details.get('1.0','end')
    before=list(app.resultados);invoke('Modo aula');assert app.page=='beta';invoke('Como funciona?');assert app.page=='ajuda';invoke('Voltar ao programa');assert app.page=='analise';assert app.resultados==before and app.analysis_tree.selection()==('0',)
    invoke('Exportar banco'); assert (p/'saida.json').exists();invoke('Limpar painel');assert b.resumo()=={'analises':1,'regras':1}
    app.nav['biblioteca'].invoke();root.update();assert len(app.library_tree.get_children())==1
    app.nav['historico'].invoke();root.update();assert len(app.history_tree.get_children())==1
    invoke('Modo aula');assert app.page=='beta' and app.work_page=='historico';invoke('Salvar dados do exemplo');assert (p/'jardim.txt').read_text(encoding='utf-8')=='Se chove então o solo fica molhado';
    for i in range(8):
        invoke('Executar cenário');wait_for(lambda:not app.guide_busy);assert app.beta[list(app.beta)[-1]]['automatico']=='aprovado';app.verdict.set('Aprovado pelo tester');app.notes.set('Verificado');invoke('Registrar')
        if i<7:invoke('Próximo')
    invoke('Salvar relatório');r=json.loads((p/'beta.json').read_text(encoding='utf-8'));assert r['executados']==8;assert all(x['avaliacao']=='Aprovado pelo tester' for x in r['cenarios']);assert b.resumo()=={'analises':1,'regras':1}
    invoke('Como funciona?');invoke('Voltar ao programa');assert app.page=='historico' and len(app.history_tree.get_children())==1
    app.nav['inicio'].invoke();root.update();assert len(app.overview_tree.get_children())==1;invoke('Modo aula');invoke('Voltar ao programa');assert app.page=='inicio'
    app.nav['analise'].invoke();root.update();root.geometry('960x680');root.update();assert app.importar.winfo_ismapped() and app.details.winfo_height()>30
    assert app.help_button.winfo_ismapped() and app.lesson_button.winfo_ismapped()
    invoke('Modo aula');assert app.back_button.winfo_ismapped();invoke('Voltar ao programa');assert app.page=='analise';root.destroy()
    print('GUI: abertura direta na análise, ajuda/aula opcionais, retorno à tela anterior, análise durante ajuda, preservação de sessão, biblioteca, histórico, exportação, oito cenários, relatório e isolamento OK')

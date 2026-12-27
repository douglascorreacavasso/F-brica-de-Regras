"""Central de trabalho local Tk. Laboratório isolado e resultados explicáveis."""
# Janela do Windows • infraestrutura Codex, 27/12/2026
"""Moldura Windows para a janela principal. Mantém cliente, eventos e menu do sistema."""
def janela_desktop(app):
    import sys
    if sys.platform != "win32":
        return app
    if hasattr(app, "winfo_id"):
        def attach():
            import ctypes as c
            root = c.windll.user32.GetAncestor(app.winfo_id(), 2)
            if root:
                _moldura_windows(root, app)
        app.bind("<Map>", lambda e: attach() if e.widget is app else None, add="+")
        app.after(60, attach)
    elif hasattr(app.events, "before_show"):
        def attach():
            if hasattr(app.native, "Handle"):
                _moldura_windows(int(app.native.Handle.ToInt64()), app)
        app.events.before_show += attach
    return app


def _moldura_windows(hwnd, owner):
    import ctypes as c
    from ctypes import wintypes as w
    import logging
    if getattr(owner, "_desktop_frame_hwnd", None) == hwnd:
        return
    u, g, cc = (c.WinDLL(x) for x in ("user32", "gdi32", "comctl32"))
    ptr, num, uint, rect = c.c_void_p, c.c_ssize_t, c.c_size_t, w.RECT
    callback = c.WINFUNCTYPE(num, ptr, w.UINT, uint, num, uint, uint)
    def api(lib, name, out, *types):
        fn = getattr(lib, name)
        fn.restype, fn.argtypes = out, types
        return fn
    forward = api(cc, "DefSubclassProc", num, ptr, w.UINT, uint, num)
    install = api(cc, "SetWindowSubclass", w.BOOL, ptr, callback, uint, uint)
    remove = api(cc, "RemoveWindowSubclass", w.BOOL, ptr, callback, uint)
    region = api(u, "SetWindowRgn", c.c_int, ptr, ptr, w.BOOL)
    rounded = api(g, "CreateRoundRectRgn", ptr, *([c.c_int] * 6))
    box = api(g, "CreateRectRgn", ptr, *([c.c_int] * 4))
    union = api(g, "CombineRgn", c.c_int, ptr, ptr, ptr, c.c_int)
    delete = api(g, "DeleteObject", w.BOOL, ptr)
    zoom = api(u, "IsZoomed", w.BOOL, ptr)
    iconic = api(u, "IsIconic", w.BOOL, ptr)
    bounds = api(u, "GetWindowRect", w.BOOL, ptr, c.POINTER(rect))
    dc_for = api(u, "GetWindowDC", ptr, ptr)
    release = api(u, "ReleaseDC", c.c_int, ptr, ptr)
    paint = api(u, "FillRect", c.c_int, ptr, c.POINTER(rect), ptr)
    brush = api(g, "CreateSolidBrush", ptr, w.DWORD)
    font = api(g, "GetStockObject", ptr, c.c_int)
    select = api(g, "SelectObject", ptr, ptr, ptr)
    text = api(u, "DrawTextW", c.c_int, ptr, w.LPCWSTR, c.c_int, c.POINTER(rect), w.UINT)
    color = api(g, "SetTextColor", w.DWORD, ptr, w.DWORD)
    mode = api(g, "SetBkMode", c.c_int, ptr, c.c_int)
    title = api(u, "GetWindowTextW", c.c_int, ptr, w.LPWSTR, c.c_int)
    post = api(u, "PostMessageW", w.BOOL, ptr, w.UINT, uint, num)
    style = api(u, "GetWindowLongW", w.LONG, ptr, c.c_int)
    position = api(u, "SetWindowPos", w.BOOL, ptr, ptr, *([c.c_int] * 5))
    dpi = api(u, "GetDpiForWindow", w.UINT, ptr) if hasattr(u, "GetDpiForWindow") else lambda h: 96
    adjust = api(u, "AdjustWindowRectExForDpi", w.BOOL, c.POINTER(rect), w.DWORD, w.BOOL, w.DWORD, w.UINT) if hasattr(u, "AdjustWindowRectExForDpi") else None
    classic = api(u, "AdjustWindowRectEx", w.BOOL, c.POINTER(rect), w.DWORD, w.BOOL, w.DWORD)
    last = None

    def frame(h, msg, wp, lp, ident, data):
        nonlocal last
        try:
            if msg == 0x82:  # WM_NCDESTROY
                remove(h, proc, ident)
            elif msg in (0x83, 5, 0x85, 0x86, 0x84, 0xa1, 0xae, 0xaf):
                flags = style(h, -16)
                if flags & 0xc00000 != 0xc00000 or iconic(h) or u.GetMenu(w.HWND(h)):
                    return forward(h, msg, wp, lp)
                scale = (dpi(h) or 96) / 96
                full = bool(zoom(h))
                edge = round((8 if full else 3) * scale)
                bar, button, radius = round(27*scale), round(42*scale), round(14*scale)
                # Preserve native client margins. WinForms uses these to recover RestoreBounds.
                if not full:
                    margins = rect()
                    args = (c.byref(margins), flags, False, style(h, -20))
                    valid = adjust(*args, dpi(h) or 96) if adjust else classic(*args)
                    if valid and margins.right > 0 and -margins.top > margins.right:
                        edge = margins.right
                        bar = -margins.top - edge
                if msg == 0x83 and lp:  # WM_NCCALCSIZE
                    r = c.cast(lp, c.POINTER(rect)).contents
                    r.left += edge
                    r.right -= edge
                    r.top += edge + bar
                    r.bottom -= edge
                    return 0
                r = rect()
                bounds(h, c.byref(r))
                width, height = r.right-r.left, r.bottom-r.top
                if msg == 5 and width > 60 and height > 60:
                    key = (width, height, full, radius)
                    if last != key:
                        last = key
                        if full:
                            region(h, None, True)
                        else:
                            top = rounded(0, 0, width+1, height+1, radius*2, radius*2)
                            bottom = box(0, radius, width, height)
                            if top and bottom and union(top, top, bottom, 2) and region(h, top, True):
                                top = None  # Windows owns the region after success.
                            if top:
                                delete(top)
                            if bottom:
                                delete(bottom)
                elif msg in (0x85, 0x86, 0xae, 0xaf):
                    dc = dc_for(h)
                    if dc:
                        bg = brush(0x261a10)
                        old = select(dc, font(17))
                        try:
                            for band in ((0,0,width,edge+bar),(0,edge+bar,edge,height),
                                         (width-edge,edge+bar,width,height),(edge,height-edge,width-edge,height)):
                                paint(dc, c.byref(rect(*band)), bg)
                            mode(dc, 1)
                            color(dc, 0xefe5da)
                            caption = c.create_unicode_buffer(300)
                            title(h, caption, len(caption))
                            right = width-edge
                            text(dc, caption.value, -1, c.byref(rect(radius,edge,right-3*button,edge+bar)), 0x8824)
                            for i, label in enumerate(("×", "❐" if full else "□", "–")):
                                x = right-(i+1)*button
                                text(dc, label, -1, c.byref(rect(x,edge,x+button,edge+bar)), 0x25)
                        finally:
                            select(dc, old)
                            delete(bg)
                            release(h, dc)
                    return 1 if msg == 0x86 else 0
                elif msg == 0x84:  # WM_NCHITTEST
                    x, y = c.c_short(lp).value-r.left, c.c_short(lp >> 16).value-r.top
                    if not full and flags & 0x40000:
                        side = -1 if x < edge else 1 if x >= width-edge else 0
                        if y < edge:
                            return 13 if side < 0 else 14 if side > 0 else 12
                        if y >= height-edge:
                            return 16 if side < 0 else 17 if side > 0 else 15
                        if side:
                            return 10 if side < 0 else 11
                    if y < edge + bar:
                        slot = (width-edge-1-x) // button
                        if slot == 0:
                            return 20
                        if slot == 1 and flags & 0x10000:
                            return 9
                        if slot == 2 and flags & 0x20000:
                            return 8
                        return 2
                    return 1
                elif msg == 0xa1 and wp in (8,9,20):
                    post(h, 0x112, {8:0xf020, 9:0xf120 if full else 0xf030, 20:0xf060}[wp], 0)
                    return 0
        except Exception:
            logging.exception("Falha na moldura da janela")
        return forward(h, msg, wp, lp)

    proc = callback(frame)
    if install(hwnd, proc, 311, 0):
        owner._desktop_frame_ref = proc
        owner._desktop_frame_hwnd = hwnd
        position(hwnd, None, 0, 0, 0, 0, 0x37)



import json, queue, threading, tempfile, shutil
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
from fabrica import analisar, EXT
from uso_do_grafo import UsoDoGrafo
from identidade_app import registrar_identidade, aplicar_icone, aplicar_icone_nativo, VERSION
from laboratorio import CENARIOS, executar_cenario, salvar_relatorio, preparar

BG='#14121b'; SIDE='#1b1725'; CARD='#211c2d'; BORDER='#3c334d'; GOLD='#e9c37a'; FG='#f5f1fa'; MUTED='#bdb3cc'; PURPLE='#6546a0'; GREEN='#8bd7b0'
WORK_PAGES=('analise','biblioteca','historico','inicio')
GUIDE_PAGES=('ajuda','beta')
NOMES={'condicional_textual':'Condicional de texto','limiar_numerico':'Limiar numérico','composicao_relacional':'Relação composta','temporal_resposta':'Resposta temporal','temporal_precedencia':'Precedência temporal','sequencia_observada':'Sequência observada','restricao_observada':'Estrutura observada','proposicional':'Regra lógica'}

def texto_valor(v):
    if isinstance(v,(dict,list)): return json.dumps(v,ensure_ascii=False)
    return str(v) if v is not None else 'Não disponível'

def descricao_regra(r):
    if r.get('tipo')=='proposicional': return texto_valor(r.get('regra'))
    c=r.get('condicao'); k=r.get('conclusao')
    if isinstance(c,dict) and {'campo','operador','valor'}<=c.keys(): c=f"{c['campo']} {c['operador']} {c['valor']}"
    elif isinstance(c,list): c=' + '.join(map(str,c))
    return f'{texto_valor(c)}  →  {texto_valor(k)}'

def uso_do_banco(banco):
    # Grafo de uso em arquivo próprio, ao lado do banco de regras; as regras não mudam.
    return UsoDoGrafo(Path(banco.caminho).with_name('grafo-aprendizado.sqlite'),'Fábrica de Regras')
def aprender_analise(banco,caminho,analise):
    # tipo do arquivo --analisar--> achou regra ou não; nunca o nome nem o conteúdo
    tipo=analise['perfil']['tipo'] if analise else (EXT.get(Path(caminho).suffix.lower(),'desconhecido'))
    achou=bool(analise and analise['regras'])
    uso_do_banco(banco).passo('analisar:'+tipo,achou,origem='arquivo',destino='regras' if achou else ('sem_regras' if analise else 'erro'))
class App:
    def __init__(self,root,banco):
        self.root=root; self.banco=banco; self.q=queue.Queue(); self.busy=False; self.guide_busy=False; self.resultados=[]; self.beta={}; self.scenario=0; self.page=None; self.work_page='analise'; self.nav={}; self.importar=None; self.analysis_selection=None; self.session_stats=tk.StringVar(master=root,value='0 arquivos  •  0 regras  •  0 erros')
        root.title(f'Fábrica de Regras | MRE {VERSION}'); root.geometry('1240x800'); root.minsize(960,680); root.configure(bg=BG)
        self.status=tk.StringVar(value='Pronto • processamento local'); self.alvo=tk.StringVar(value='rotulo'); self.stats=tk.StringVar(); self.s=ttk.Style(root); self.s.theme_use('clam')
        s=self.s; s.configure('.',font=('Segoe UI',10),background=BG,foreground=FG,fieldbackground=CARD,bordercolor=BORDER,lightcolor=BORDER,darkcolor=BORDER); s.configure('TButton',background=CARD,padding=(11,8),foreground=FG,borderwidth=1); s.map('TButton',background=[('disabled',SIDE),('active','#44305f')],foreground=[('disabled','#87799a')]); s.configure('Primary.TButton',background=PURPLE,foreground='white',font=('Segoe UI',10,'bold')); s.map('Primary.TButton',background=[('disabled',SIDE),('active','#8059bd')]); s.configure('Nav.TButton',background=SIDE,anchor='w',padding=(13,12),borderwidth=0); s.configure('Selected.Nav.TButton',background='#463064',foreground=GOLD,anchor='w',padding=(13,12),borderwidth=0); s.configure('Treeview',background=CARD,fieldbackground=CARD,foreground=FG,rowheight=30,borderwidth=0); s.configure('Treeview.Heading',background='#38274e',foreground=GOLD,padding=7); s.map('Treeview',background=[('selected','#5c4088')]); s.configure('TProgressbar',troughcolor=SIDE,background=GOLD); s.configure('TEntry',padding=6); s.configure('TCombobox',fieldbackground=CARD,foreground=FG,background='#44305f',arrowcolor=GOLD,padding=4); s.map('TCombobox',fieldbackground=[('readonly',CARD)],foreground=[('readonly',FG)],selectbackground=[('readonly',CARD)],selectforeground=[('readonly',FG)]); s.configure('Vertical.TScrollbar',background='#44305f',troughcolor=SIDE,arrowcolor=GOLD,bordercolor=BORDER); root.option_add('*TCombobox*Listbox.background',CARD); root.option_add('*TCombobox*Listbox.foreground',FG); root.option_add('*TCombobox*Listbox.selectBackground',PURPLE)
        self.side=tk.Frame(root,bg=SIDE,width=202); self.side.pack(side='left',fill='y'); self.side.pack_propagate(False)
        brand=tk.Frame(self.side,bg=SIDE); brand.pack(fill='x',padx=18,pady=(21,24));
        try:
            icon=root._mre_icon.subsample(10,10); self.brand_icon=icon; tk.Label(brand,image=icon,bg=SIDE).pack(anchor='w')
        except AttributeError: pass
        self.lbl(brand,'FÁBRICA\nDE REGRAS',17,GOLD,bg=SIDE,bold=True).pack(anchor='w',pady=(7,3)); self.lbl(brand,'MRE  /  '+VERSION,10,MUTED,bg=SIDE).pack(anchor='w')
        self.lbl(self.side,'  ÁREA DE TRABALHO',9,MUTED,bg=SIDE,bold=True).pack(anchor='w',padx=12,pady=(3,7))
        for key,title in [('analise','Analisar arquivos'),('biblioteca','Biblioteca de regras'),('historico','Histórico de análises'),('inicio','Visão geral')]:
            b=ttk.Button(self.side,text=title,style='Nav.TButton',command=lambda k=key:self.show(k)); b.pack(fill='x',padx=9,pady=2); self.nav[key]=b
        self.lbl(self.side,'●  LOCAL / OFFLINE',10,GREEN,bg=SIDE,bold=True).pack(side='bottom',anchor='w',padx=18,pady=20)
        self.main=tk.Frame(root,bg=BG); self.main.pack(side='left',fill='both',expand=True)
        header=tk.Frame(self.main,bg=SIDE); header.pack(fill='x'); self.mode_label=self.lbl(header,'ÁREA DE TRABALHO',9,MUTED,bg=SIDE,bold=True); self.mode_label.pack(side='left',padx=20,pady=10)
        self.lesson_button=self.btn(header,'Modo aula',lambda:self.show('beta')); self.lesson_button.pack(side='right',padx=(4,14),pady=8)
        self.help_button=self.btn(header,'Como funciona?',lambda:self.show('ajuda')); self.help_button.pack(side='right',padx=4,pady=8)
        self.back_button=self.btn(header,'Voltar ao programa',self.return_work,True)
        tk.Frame(self.main,bg=BORDER,height=1).pack(fill='x')
        heading=tk.Frame(self.main,bg=BG); heading.pack(fill='x',padx=20,pady=(12,7)); self.title=self.lbl(heading,'',23,FG,bold=True); self.title.pack(side='left')
        footer=tk.Frame(self.main,bg=SIDE); footer.pack(side='bottom',fill='x'); tk.Label(footer,textvariable=self.status,bg=SIDE,fg=MUTED,anchor='w',padx=12,pady=8).pack(side='left',fill='x',expand=True); tk.Label(footer,textvariable=self.stats,bg=SIDE,fg=GOLD,padx=12).pack(side='right')
        self.body=tk.Frame(self.main,bg=BG); self.body.pack(fill='both',expand=True,padx=20,pady=(0,12)); self.update_stats(); self.show('analise'); root.after(80,self.poll)
        root.protocol('WM_DELETE_WINDOW',self.close)
    def lbl(self,p,text,size=11,color=FG,bg=BG,bold=False,wrap=0):
        return tk.Label(p,text=text,font=('Segoe UI',size,'bold' if bold else 'normal'),bg=bg,fg=color,justify='left',anchor='w',wraplength=wrap)
    def card(self,p): return tk.Frame(p,bg=CARD,highlightbackground=BORDER,highlightthickness=1,padx=15,pady=12)
    def btn(self,p,text,cmd,primary=False): return ttk.Button(p,text=text,command=cmd,style='Primary.TButton' if primary else 'TButton')
    def update_stats(self):
        d=self.banco.resumo(); self.stats.set(f"{d['analises']} análises   •   {d['regras']} regras")
        return d
    def return_work(self):
        self.show(self.work_page)
    def show(self,page):
        if page not in WORK_PAGES+GUIDE_PAGES:raise ValueError('Tela inválida')
        if self.page=='analise' and self.analysis_tree.winfo_exists():
            sel=self.analysis_tree.selection(); self.analysis_selection=sel[0] if sel else None
        self.page=page
        if page in WORK_PAGES:self.work_page=page
        self.mode_label.configure(text='ÁREA DE TRABALHO' if page in WORK_PAGES else 'MODO AULA' if page=='beta' else 'GUIA DE UTILIZAÇÃO')
        if page in GUIDE_PAGES:
            if not self.back_button.winfo_manager():self.back_button.pack(side='right',padx=4,pady=8)
        else:self.back_button.pack_forget()
        self.help_button.state(['disabled'] if page=='ajuda' else ['!disabled'])
        self.lesson_button.state(['disabled'] if page=='beta' else ['!disabled'])
        for k,b in self.nav.items(): b.configure(style='Selected.Nav.TButton' if k==page else 'Nav.TButton')
        for w in self.body.winfo_children():w.destroy()
        self.importar=None
        self.title.configure(text={'inicio':'Visão geral','analise':'Analisar arquivos','biblioteca':'Biblioteca de regras','historico':'Histórico de análises','beta':'Modo aula · Laboratório','ajuda':'Como funciona?'}[page]); getattr(self,'page_'+page)()
    def page_inicio(self):
        self.lbl(self.body,'Indicadores da base local e atalhos operacionais.',11,MUTED).pack(anchor='w',pady=(0,12))
        row=tk.Frame(self.body,bg=BG);row.pack(fill='x',pady=(0,12));d=self.update_stats()
        for i,(label,value,caption) in enumerate([('ANÁLISES',d['analises'],'Arquivos registrados'),('REGRAS',d['regras'],'Registros persistidos'),('AMBIENTE','LOCAL','Banco de conhecimento')]):
            row.columnconfigure(i,weight=1,uniform='a');c=self.card(row);c.grid(row=0,column=i,sticky='nsew',padx=(0 if i==0 else 5,0 if i==2 else 5));self.lbl(c,label,9,MUTED,CARD,True).pack(anchor='w');self.lbl(c,str(value),24,GOLD,CARD,True).pack(anchor='w',pady=4);self.lbl(c,caption,10,FG,CARD).pack(anchor='w')
        c=self.card(self.body);c.pack(fill='x',pady=(0,12));self.lbl(c,'Operações',15,FG,CARD,True).pack(anchor='w',pady=(0,10))
        row=tk.Frame(c,bg=CARD);row.pack(fill='x');self.btn(row,'Analisar arquivos',lambda:self.show('analise'),True).pack(side='left');self.btn(row,'Biblioteca',lambda:self.show('biblioteca')).pack(side='left',padx=6);self.btn(row,'Exportar banco',self.exportar).pack(side='left')
        self.lbl(self.body,'Atividade recente',13,GOLD,bold=True).pack(anchor='w',pady=(4,7)); t=self.make_table(self.body,[('arquivo','Arquivo',220),('tipo','Modalidade',110),('data','Data (UTC)',140),('regras','Regras',65)],'overview_tree',height=6)
        with self.banco.con() as con:
            for i,(data,corpo) in enumerate(con.execute('SELECT data,corpo FROM analises ORDER BY id DESC LIMIT 20')):
                a=json.loads(corpo);t.insert('','end',iid=str(i),values=(a['perfil']['arquivo'],a['perfil']['tipo'],data[:19],len(a['regras'])))
        if not t.get_children():self.lbl(self.body,'Nenhuma análise registrada.',10,MUTED).pack(anchor='w',pady=4)
        self.btn(self.body,'Abrir histórico completo',lambda:self.show('historico')).pack(anchor='w',pady=8)
    def page_analise(self):
        self.lbl(self.body,'Descoberta de regras e relações a partir dos seus dados locais.',11,MUTED).pack(anchor='w',pady=(0,10))
        c=self.card(self.body);c.pack(fill='x',pady=(0,10));self.lbl(c,'Nova análise',14,FG,CARD,True).pack(anchor='w');self.lbl(c,'Texto · Tabelas · Grafos · Imagens · Áudio · Vídeo     |     Até 64 MiB por arquivo',10,MUTED,CARD).pack(anchor='w',pady=(3,10))
        row=tk.Frame(c,bg=CARD);row.pack(fill='x'); self.importar=self.btn(row,'Importar e analisar',self.import_files,True);self.importar.pack(side='left');self.lbl(row,'Campo-alvo (tabelas)',10,MUTED,CARD).pack(side='left',padx=(14,0));ttk.Entry(row,textvariable=self.alvo,width=13).pack(side='left',padx=6)
        if self.busy:self.importar.state(['disabled'])
        row=tk.Frame(self.body,bg=BG);row.pack(fill='x',pady=(2,6));self.lbl(row,'Resultados da sessão',13,FG,bold=True).pack(side='left');self.btn(row,'Limpar painel',self.clear_results).pack(side='right');self.btn(row,'Exportar banco',self.exportar).pack(side='right',padx=6)
        strip=tk.Frame(self.body,bg=SIDE,padx=10,pady=6);strip.pack(fill='x',pady=(0,6));tk.Label(strip,textvariable=self.session_stats,bg=SIDE,fg=GOLD,anchor='w',font=('Segoe UI',10,'bold')).pack(side='left');self.lbl(strip,'Banco local · candidatos',9,MUTED,SIDE).pack(side='right')
        pane=tk.PanedWindow(self.body,orient='vertical',bg=BORDER,bd=0,sashwidth=7,sashrelief='flat',showhandle=True,handlesize=6,opaqueresize=True);pane.pack(fill='both',expand=True)
        upper=tk.Frame(pane,bg=BG);lower=tk.Frame(pane,bg=BG);pane.add(upper,minsize=70,stretch='always');pane.add(lower,minsize=95,stretch='always')
        self.make_table(upper,[('arquivo','Arquivo',220),('tipo','Modalidade',110),('regras','Regras',65),('status','Situação',100)],'analysis_tree',height=3,expand=True)
        self.analysis_tree.bind('<<TreeviewSelect>>',self.analysis_selected); row=tk.Frame(lower,bg=BG);row.pack(fill='x',pady=(5,5));self.lbl(row,'Detalhes e evidências',12,FG,bold=True).pack(side='left');self.lbl(row,'Arraste o divisor para ajustar',9,MUTED).pack(side='right');self.details=self.make_text(lower);self.fill_results()
        def initial_split():
            if pane.winfo_exists():pane.sash_place(0,0,max(70,int(pane.winfo_height()*.43)))
        self.root.after_idle(initial_split)
    def make_table(self,parent,cols,name,height=7,expand=False):
        wrap=tk.Frame(parent,bg=BG); wrap.pack(fill='both' if expand else 'x',expand=expand,pady=(0,0 if expand else 8)); t=ttk.Treeview(wrap,columns=[c[0] for c in cols],show='headings',height=height,selectmode='browse'); scroll=ttk.Scrollbar(wrap,orient='vertical',command=t.yview); t.configure(yscrollcommand=scroll.set); scroll.pack(side='right',fill='y'); t.pack(fill='both' if expand else 'x',expand=True); 
        for key,title,width in cols:t.heading(key,text=title); t.column(key,width=width,minwidth=45,stretch=True)
        setattr(self,name,t); return t
    def make_text(self,p):
        f=tk.Frame(p,bg=CARD,highlightbackground=BORDER,highlightthickness=1); f.pack(fill='both',expand=True); t=tk.Text(f,bg=CARD,fg=FG,font=('Segoe UI',11),wrap='word',padx=12,pady=10,relief='flat',highlightthickness=0,height=7); sc=ttk.Scrollbar(f,command=t.yview); t.configure(yscrollcommand=sc.set,state='disabled'); sc.pack(side='right',fill='y'); t.pack(side='left',fill='both',expand=True);return t
    def put(self,t,text):t.configure(state='normal');t.delete('1.0','end');t.insert('end',text);t.configure(state='disabled')
    def format_result(self,a):
        p=a['perfil']; lines=['PERFIL DO ARQUIVO']+[f'{k}: {texto_valor(v)}' for k,v in p.items() if k!='sha256']; lines+=['','REGRAS / HIPÓTESES']
        if not a['regras']:lines+=['Nenhuma regra encontrada. O perfil técnico pode ser o resultado esperado.']
        for r in a['regras']:
            lines+=[f"• {NOMES.get(r['tipo'],r['tipo'])}: {descricao_regra(r)}",f"  Estado do motor: {r.get('estado','candidato')} | sem autorização automática"]
            for k in ['suporte','amostra','violacoes','acerto_balanceado_holdout','cobertura_observada','aviso']:
                if k in r:lines.append(f'  {k}: {texto_valor(r[k])}')
        if a['avisos']:lines+=['','AVISOS']+a['avisos']
        return '\n'.join(lines)
    def fill_results(self,latest=False):
        t=self.analysis_tree; selected=t.selection(); previous=selected[0] if selected else self.analysis_selection; t.delete(*t.get_children())
        for i,(p,a,e) in enumerate(self.resultados):t.insert('','end',iid=str(i),values=(Path(p).name,a['perfil']['tipo'] if a else '—',len(a['regras']) if a else 0,'Erro' if e else 'Salvo'))
        self.update_session_stats()
        if self.resultados:
            choice=previous if not latest and previous in t.get_children() else str(len(self.resultados)-1)
            t.selection_set(choice);t.see(choice);self.analysis_selected()
        else:self.put(self.details,'Nenhum arquivo analisado nesta sessão.\n\nImporte um ou mais arquivos para visualizar suas regras, propriedades, evidências e avisos.')
    def update_session_stats(self):
        self.session_stats.set(f'{len(self.resultados)} arquivos  •  {sum(len(a["regras"]) for _,a,_ in self.resultados if a)} regras  •  {sum(bool(e) for _,_,e in self.resultados)} erros')
    def analysis_selected(self,event=None):
        sel=self.analysis_tree.selection()
        if sel:
            self.analysis_selection=sel[0];p,a,e=self.resultados[int(sel[0])]; self.put(self.details,e if e else self.format_result(a))
    def clear_results(self):self.resultados.clear();self.analysis_selection=None;self.fill_results();self.status.set('Painel limpo; banco preservado.')
    def import_files(self):
        if self.busy:return
        paths=filedialog.askopenfilenames(title='Selecione arquivos para analisar')
        if not paths:return
        self.busy=True; self.importar.state(['disabled']); self.status.set(f'Analisando {len(paths)} arquivo(s)…'); alvo=self.alvo.get().strip() or 'rotulo'
        def work():
            try:
                for p in paths:
                    try:a=analisar(p,alvo);self.banco.salvar(a);aprender_analise(self.banco,p,a);self.q.put(('analysis',(p,a,None)))
                    except Exception as e:aprender_analise(self.banco,p,None);self.q.put(('analysis',(p,None,str(e))))
            finally:self.q.put(('done',None))
        threading.Thread(target=work,daemon=True).start()
    def exportar(self):
        p=filedialog.asksaveasfilename(defaultextension='.json',filetypes=[('Pacote JSON','*.json')]);
        if p:
            try:
                if Path(p).resolve()==self.banco.caminho.resolve():raise ValueError('Escolha um arquivo JSON diferente do banco local.')
                self.banco.exportar(p);self.status.set('Banco exportado • candidatos, sem autorização automática')
            except Exception as e:messagebox.showerror('Erro',str(e))
    def page_biblioteca(self):
        self.lbl(self.body,'Regras persistidas. Selecione uma linha para consultar a evidência e a versão.',11,MUTED).pack(anchor='w',pady=(0,10)); bar=tk.Frame(self.body,bg=BG);bar.pack(fill='x',pady=(0,8)); self.btn(bar,'Exportar banco',self.exportar,True).pack(side='left'); self.btn(bar,'Atualizar',lambda:self.show('biblioteca')).pack(side='left',padx=8); self.lbl(bar,'Últimas 500 versões • exportação integral',10,MUTED).pack(side='right')
        t=self.make_table(self.body,[('tipo','Tipo',140),('regra','Regra',300),('versao','Versão',65)],'library_tree',7); self.lib={}
        with self.banco.con() as c:
            for i,(v,b) in enumerate(c.execute('SELECT versao,corpo FROM regras ORDER BY rowid DESC LIMIT 500')):
                r=json.loads(b);self.lib[str(i)]=r;t.insert('','end',iid=str(i),values=(NOMES.get(r.get('tipo'),r.get('tipo')),descricao_regra(r),v))
        detail=self.make_text(self.body);self.put(detail,'Selecione uma regra. Se a biblioteca estiver vazia, importe arquivos.');t.bind('<<TreeviewSelect>>',lambda e:self.put(detail,json.dumps(self.lib[t.selection()[0]],ensure_ascii=False,indent=2)) if t.selection() else None)
    def page_historico(self):
        self.lbl(self.body,'Análises salvas nesta instalação. Limpar o painel não remove registros.',11,MUTED).pack(anchor='w',pady=(0,8)); self.btn(self.body,'Atualizar histórico',lambda:self.show('historico')).pack(anchor='w',pady=(0,8)); t=self.make_table(self.body,[('arquivo','Arquivo',180),('tipo','Tipo',100),('data','Data (UTC)',160),('regras','Regras',65)],'history_tree',7); self.hist={}
        with self.banco.con() as c:
            for i,(d,b) in enumerate(c.execute('SELECT data,corpo FROM analises ORDER BY id DESC LIMIT 500')):
                a=json.loads(b);self.hist[str(i)]=a;t.insert('','end',iid=str(i),values=(a['perfil']['arquivo'],a['perfil']['tipo'],d[:19],len(a['regras'])))
        detail=self.make_text(self.body); self.put(detail,'Selecione uma das últimas 500 análises para consultar os resultados.');t.bind('<<TreeviewSelect>>',lambda e:self.put(detail,self.format_result(self.hist[t.selection()[0]])) if t.selection() else None)
    def page_beta(self):
        self.lbl(self.body,'Aprenda → execute → compare → registre sua avaliação. Dados fictícios; banco isolado.',11,MUTED).pack(anchor='w',pady=(0,8)); row=tk.Frame(self.body,bg=BG);row.pack(fill='x'); self.beta_list=ttk.Combobox(row,state='readonly',values=[x[1] for x in CENARIOS],width=33);self.beta_list.current(self.scenario);self.beta_list.pack(side='left',pady=3);self.beta_list.bind('<<ComboboxSelected>>',lambda e:self.select_beta(self.beta_list.current())); self.lbl(row,f'{len(self.beta)}/{len(CENARIOS)} executados',10,GOLD,bold=True).pack(side='right');self.btn(row,'Salvar dados do exemplo',self.save_example).pack(side='left',padx=8);
        progress=ttk.Progressbar(self.body,maximum=len(CENARIOS),value=len(self.beta));progress.pack(fill='x',pady=(4,8)); chave,title,obj,contexto,esperado,limite=CENARIOS[self.scenario];c=self.card(self.body);c.pack(fill='x',pady=(0,8));self.lbl(c,title,15,GOLD,CARD,True).pack(anchor='w');
        for label,desc in [('1. Objetivo',obj),('2. Cenário fictício',contexto),('3. O que deve acontecer',esperado),('Atenção',limite)]:self.lbl(c,f'{label}: {desc}',10,FG if label!='Atenção' else MUTED,CARD,wrap=600).pack(anchor='w',pady=2)
        row=tk.Frame(self.body,bg=BG);row.pack(fill='x',pady=(0,8)); run=self.btn(row,'Executar cenário',self.run_beta,True);run.pack(side='left');
        if self.guide_busy:run.state(['disabled'])
        self.btn(row,'Anterior',lambda:self.select_beta(max(0,self.scenario-1))).pack(side='left',padx=4); self.btn(row,'Próximo',lambda:self.select_beta(min(len(CENARIOS)-1,self.scenario+1))).pack(side='left');self.btn(row,'Salvar relatório',self.export_beta).pack(side='right');
        r=self.beta.get(chave); self.lbl(self.body,'4. Resultado real e avaliação do beta tester',12,GOLD,bold=True).pack(anchor='w',pady=(0,4)); manual=tk.Frame(self.body,bg=BG);manual.pack(fill='x',pady=(0,6)); self.verdict=ttk.Combobox(manual,state='readonly',values=['Pendente','Aprovado pelo tester','Problema encontrado'],width=24);self.verdict.set(r.get('avaliacao','Pendente') if r else 'Pendente');self.verdict.pack(side='left');self.notes=tk.StringVar(value=r.get('observacao','') if r else '');self.lbl(manual,'Observação:',10,MUTED).pack(side='left',padx=(6,0));ttk.Entry(manual,textvariable=self.notes).pack(side='left',fill='x',expand=True,padx=6);self.btn(manual,'Registrar',self.record_beta).pack(side='right');
        self.beta_detail=self.make_text(self.body);self.put(self.beta_detail,self.beta_text(r))
    def beta_text(self,r):
        if not r:return 'Clique em Executar cenário. Compare o resultado abaixo com a expectativa. Registre sua avaliação e, se necessário, uma observação. Ao final, salve o relatório para enviar ao desenvolvedor.'
        if r.get('erro_execucao'):return 'FALHA DE EXECUÇÃO: '+r['erro_execucao']
        a=r['resultado']; resumo=r['banco_isolado']; destaque=[]
        if a:
            tipos={'texto':'condicional_textual','numero':'limiar_numerico','grafo':'composicao_relacional','tempo':'temporal_resposta'}
            for regra in a['regras']:
                if regra.get('tipo')==tipos.get(r['cenario']):
                    destaque.append(descricao_regra(regra));
                    if 'violacoes' in regra:destaque.append(f"Suporte: {regra['suporte']} | violações: {regra['violacoes']}")
                    if 'acerto_balanceado_holdout' in regra:destaque.append(f"Validação balanceada: {regra['acerto_balanceado_holdout']:.1%}")
                    if len(destaque)>=4:break
            if not destaque and r['cenario'] in ('imagem','audio','video'):
                destaque=[f'{k}: {texto_valor(v)}' for k,v in a['perfil'].items() if k not in ('arquivo','sha256','tipo','bytes')]
        return f"VERIFICAÇÃO AUTOMÁTICA: {r['automatico'].upper()}\nBanco temporário: {resumo['analises']} análise(s), {resumo['regras']} regra(s)\n"+('\n'.join(destaque)+'\n\n' if destaque else '')+(self.format_result(a) if a else 'Erro controlado: '+str(r['erro']))
    def save_example(self):
        key=CENARIOS[self.scenario][0]
        try:
            with tempfile.TemporaryDirectory(prefix='mre_exemplo_') as d:
                f=preparar(key,Path(d));p=filedialog.asksaveasfilename(initialfile=f.name,defaultextension=f.suffix,filetypes=[('Arquivo de exemplo','*'+f.suffix)])
                if not p:return
                if Path(p).resolve()==self.banco.caminho.resolve():raise ValueError('Escolha outro arquivo; o banco local não pode ser substituído.')
                shutil.copyfile(f,p);self.status.set('Exemplo salvo • você pode importá-lo manualmente em Analisar arquivos.')
        except Exception as e:messagebox.showerror('Não foi possível salvar o exemplo',str(e))
    def select_beta(self,i):self.scenario=i;self.show('beta')
    def run_beta(self):
        if self.guide_busy:return
        key=CENARIOS[self.scenario][0];self.guide_busy=True;self.status.set('Executando cenário fictício…');self.show('beta')
        def work():
            try:r=executar_cenario(key)
            except Exception as e:r={'cenario':key,'automatico':'falhou','erro_execucao':str(e)}
            self.q.put(('beta',r))
        threading.Thread(target=work,daemon=True).start()
    def record_beta(self):
        key=CENARIOS[self.scenario][0]
        if key not in self.beta:messagebox.showinfo('Modo aula','Execute o cenário antes de registrar a avaliação.');return
        self.beta[key]['avaliacao']=self.verdict.get();self.beta[key]['observacao']=self.notes.get();self.status.set('Avaliação registrada na sessão. Salve o relatório para compartilhar.')
    def export_beta(self):
        if not self.beta:messagebox.showinfo('Modo aula','Execute pelo menos um cenário.');return
        p=filedialog.asksaveasfilename(defaultextension='.json',initialfile='relatorio-beta-mre.json',filetypes=[('Relatório JSON','*.json')]);
        if p:
            try:
                if Path(p).resolve()==self.banco.caminho.resolve():raise ValueError('Escolha um arquivo JSON diferente do banco local.')
                salvar_relatorio(p,self.beta);self.status.set('Relatório beta salvo • apenas dados fictícios e observações')
            except Exception as e:messagebox.showerror('Erro',str(e))
    def page_ajuda(self):
        self.lbl(self.body,'Guia de utilização • consulta opcional, sem alterar seus dados.',11,MUTED).pack(anchor='w',pady=(0,8))
        t=self.make_text(self.body);self.put(t,'PARA QUE SERVE?\nA Fábrica transforma dados e exemplos em possíveis regras reutilizáveis. Uma regra associa uma condição a uma consequência. A fábrica também identifica relações em grafos, sequências de eventos e propriedades de mídia.\n\nPASSO A PASSO — USO REAL\n1. Clique em Voltar ao programa e abra Analisar arquivos.\n2. Clique em Importar e analisar. Escolha um ou mais arquivos. Para tabelas rotuladas, indique a coluna que deseja prever no campo-alvo (padrão: rotulo).\n3. Selecione uma linha da tabela. Leia o perfil, as regras encontradas e os avisos no painel de detalhes.\n4. Consulte Biblioteca de regras e Histórico de análises para verificar registros anteriores.\n5. Clique em Exportar banco e escolha um arquivo JSON. As regras são candidatas, não autorizações automáticas.\n\nEXEMPLO\nUma frase como “Se chove então o solo fica molhado” contém uma condição (chove) e uma consequência (o solo fica molhado). O motor pode extrair essa hipótese. Se quiser praticar com dados fictícios, clique em Modo aula no cabeçalho. É opcional.\n\nLIMITES\nImagens, áudio e vídeo são perfilados tecnicamente; não há interpretação semântica profunda. Dados ausentes não são necessariamente falsos. Regularidade não comprova causalidade. Até 64 MiB por arquivo; amostras tabulares limitadas.\n\nBASE LOCAL\n'+str(self.banco.caminho)+'\n\nAUTORIA\nDouglas Corrêa Cavasso\nContato: douglas.cavasso@opet.edu.br\nProjeto independente, para futura integração com NERAEL.\n\nO modo aula utiliza uma base temporária e não modifica a base real.')
        for tag,color,size in [('title',GOLD,12)]:
            t.tag_configure(tag,foreground=color,font=('Segoe UI',size,'bold'))
            for i,line in enumerate(t.get('1.0','end').splitlines(),1):
                if line and line.isupper():t.tag_add(tag,f'{i}.0',f'{i}.end')
    def poll(self):
        try:
            while True:
                key,v=self.q.get_nowait()
                if key=='analysis':self.resultados.append(v);self.update_stats();self.update_session_stats();self.fill_results(latest=True) if self.page=='analise' else None
                elif key=='done':
                    self.busy=False;self.status.set('Análise concluída • confira resultados e avisos');self.update_stats()
                    if self.importar:self.importar.state(['!disabled'])
                elif key=='beta':self.guide_busy=False;self.beta[v['cenario']]=dict(v,avaliacao='Pendente',observacao='');self.status.set('Cenário concluído • confira a expectativa e registre sua avaliação');self.show('beta') if self.page=='beta' else None
        except queue.Empty:pass
        self.root.after(80,self.poll)
    def close(self):
        if self.busy or self.guide_busy:messagebox.showinfo('Aguarde a análise','Há um processamento em execução. Feche após concluir para preservar os dados.');return
        if self.beta and not messagebox.askyesno('Encerrar sessão','Os resultados do laboratório ficam na sessão. Você já salvou o relatório ou deseja sair sem salvar?'):return
        self.root.destroy()

def abrir(banco):
    ident=registrar_identidade(); root=janela_desktop(tk.Tk()); root.withdraw()
    aviso=None
    try: aplicar_icone(root)
    except (tk.TclError,OSError) as e: aviso=str(e)
    app=App(root,banco)
    try: aplicar_icone_nativo(root)
    except OSError: pass  # HWND pode ainda não estar disponível enquanto oculto.
    root.deiconify(); root.update_idletasks()
    try: aplicar_icone_nativo(root)
    except OSError as e: aviso=str(e)
    if ident is False or aviso:
        app.status.set('Aviso de identidade Windows: '+(aviso or 'AppUserModelID não registrado'))
    def restaurar_icone(event):
        if event.widget is root:
            def conferir():
                if not root.winfo_exists(): return
                try: aplicar_icone_nativo(root)
                except OSError as e: app.status.set('Aviso de identidade Windows: '+str(e))
            root.after_idle(conferir)
    if ident is not None: root.bind('<Map>',restaurar_icone,add='+')
    root.mainloop()

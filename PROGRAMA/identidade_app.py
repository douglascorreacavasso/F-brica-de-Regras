"""Identidade do aplicativo e ícones nativos Win32 (janela e Shell)."""
import sys
from pathlib import Path
import subprocess
APP_ID = 'DouglasCavasso.FabricaDeRegras.Desktop'
VERSION = '31.6.0'


def registrar_identidade():
    if sys.platform != 'win32':
        return None
    import ctypes
    fn = ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID
    fn.argtypes = [ctypes.c_wchar_p]; fn.restype = ctypes.c_long
    return fn(APP_ID) == 0


def assets():
    return Path(getattr(sys, '_MEIPASS', Path(__file__).resolve().parent.parent)) / 'assets'


def aplicar_icone(root):
    import tkinter as tk
    root._mre_icon = tk.PhotoImage(file=str(assets()/'icone.png'))
    root.iconphoto(True, root._mre_icon)
    if sys.platform == 'win32':
        # `default=` sozinho só define o padrão de futuras janelas Tk.
        # A janela existente precisa receber o ícone explicitamente.
        ico = str(assets()/'icone.ico')
        root.iconbitmap(ico)
        root.iconbitmap(default=ico)


def recursos_shell():
    """Comando de reabertura e recurso estável, sem caminho temporário."""
    exe = Path(sys.executable).resolve()
    if getattr(sys, 'frozen', False):
        return subprocess.list2cmdline([str(exe)]), f'{exe},0'
    # A execução pelo código-fonte também recebe um ícone explícito no Shell.
    pythonw = exe.with_name('pythonw.exe')
    if pythonw.is_file(): exe = pythonw
    return (subprocess.list2cmdline([str(exe), str(Path(__file__).resolve().with_name('desktop.py'))]),
            f'{(assets()/"icone.ico").resolve()},0')


def _shell_properties(hwnd):
    """IPropertyStore da janela: identidade, ícone e comando para a barra de tarefas.
    Lê de volta os valores escritos, em vez de assumir sucesso.
    """
    import ctypes as c
    from ctypes import wintypes as w
    import uuid
    class GUID(c.Structure):
        _fields_ = [('data', c.c_ubyte * 16)]
        @classmethod
        def parse(cls, s): return cls.from_buffer_copy(uuid.UUID(s).bytes_le)
    class KEY(c.Structure):
        _fields_ = [('fmtid', GUID), ('pid', w.DWORD)]
    class PAIR(c.Structure):
        _fields_ = [('count', w.ULONG), ('pointer', c.c_void_p)]
    class VALUE(c.Union):
        _fields_ = [('text', c.c_wchar_p), ('pair', PAIR)]
    class PROP(c.Structure):
        _fields_ = [('vt', c.c_ushort), ('r1', c.c_ushort), ('r2', c.c_ushort), ('r3', c.c_ushort), ('value', VALUE)]
    ole = c.windll.ole32
    ole.CoInitializeEx.argtypes = [c.c_void_p, w.DWORD]; ole.CoInitializeEx.restype = c.c_long
    ole.CoUninitialize.argtypes = []; ole.CoUninitialize.restype = None
    ole.PropVariantClear.argtypes = [c.POINTER(PROP)]; ole.PropVariantClear.restype = c.c_long
    hr = ole.CoInitializeEx(None, 2)
    initialized = hr >= 0
    # RPC_E_CHANGED_MODE: existing apartment is usable; do not uninitialize it.
    if not initialized and (hr & 0xffffffff) != 0x80010106:
        raise OSError(f'CoInitializeEx: {hr:#x}')
    store = c.c_void_p()
    def check(hr, operation):
        if hr < 0: raise OSError(f'{operation}: HRESULT 0x{hr & 0xffffffff:08x}')
    try:
        shell = c.windll.shell32.SHGetPropertyStoreForWindow
        shell.argtypes = [w.HWND, c.POINTER(GUID), c.POINTER(c.c_void_p)]; shell.restype = c.c_long
        iid = GUID.parse('886D8EEB-8CF2-4446-8D02-CDBA1DBDCF99')
        check(shell(hwnd,c.byref(iid),c.byref(store)), 'SHGetPropertyStoreForWindow')
        table = c.cast(store, c.POINTER(c.POINTER(c.c_void_p))).contents
        release = c.WINFUNCTYPE(w.ULONG,c.c_void_p)(table[2])
        get = c.WINFUNCTYPE(c.c_long,c.c_void_p,c.POINTER(KEY),c.POINTER(PROP))(table[5])
        set_ = c.WINFUNCTYPE(c.c_long,c.c_void_p,c.POINTER(KEY),c.POINTER(PROP))(table[6])
        fmt = GUID.parse('9F4C2855-9F79-4B39-A8D0-E1D42DE1D5F3')
        cmd, icon = recursos_shell()
        # Set relaunch properties BEFORE assigning window-level AppUserModelID.
        values = [(2,cmd),(3,icon),(4,'Fábrica de Regras'),(5,APP_ID)]
        try:
            for pid, value in values:
                key = KEY(fmt,pid); pv = PROP(); pv.vt = 31  # VT_LPWSTR
                pv.value.text = value
                check(set_(store,c.byref(key),c.byref(pv)), f'SetValue({pid})')
            for pid,value in values:
                key = KEY(fmt,pid); pv = PROP()
                try:
                    check(get(store,c.byref(key),c.byref(pv)), f'GetValue({pid})')
                    if pv.vt != 31 or pv.value.text != value:
                        raise OSError(f'Propriedade do Shell {pid} não corresponde ao valor solicitado')
                finally: ole.PropVariantClear(c.byref(pv))
        finally: release(store)
    finally:
        if initialized: ole.CoUninitialize()
    return {'app_id':APP_ID,'relaunch_icon':icon,'shell_readback':True}


def aplicar_icone_nativo(root):
    """Aplica ICO ao HWND externo gerenciado pelo Windows e verifica WM_GETICON.
    Deve ser chamado após construir a janela e, novamente, após exibi-la.
    """
    if sys.platform != 'win32': return {'plataforma':'nao-windows','nativo':None}
    import ctypes as c
    from ctypes import wintypes as w
    u = c.windll.user32
    u.GetAncestor.argtypes = [w.HWND,w.UINT]; u.GetAncestor.restype = w.HWND
    u.LoadImageW.argtypes = [w.HINSTANCE,w.LPCWSTR,w.UINT,c.c_int,c.c_int,w.UINT]; u.LoadImageW.restype = w.HANDLE
    u.GetSystemMetrics.argtypes = [c.c_int]; u.GetSystemMetrics.restype = c.c_int
    u.SendMessageW.argtypes = [w.HWND,w.UINT,w.WPARAM,w.LPARAM]; u.SendMessageW.restype = c.c_ssize_t
    u.DestroyIcon.argtypes = [w.HANDLE]; u.DestroyIcon.restype = w.BOOL
    root.update_idletasks()
    child = root.winfo_id(); hwnd = u.GetAncestor(child,2) or child  # GA_ROOT
    handles = getattr(root,'_mre_native_handles',None)
    if handles is None:
        handles = []
        try:
            for x,y in [(49,50),(11,12)]:  # SM_CXSMICON/SM_CYSMICON, SM_CXICON/SM_CYICON
                h = u.LoadImageW(None,str(assets()/'icone.ico'),1,u.GetSystemMetrics(x),u.GetSystemMetrics(y),0x10)
                if not h: raise OSError('LoadImageW não carregou o ICO do aplicativo')
                handles.append(h)
        except Exception:
            for h in handles: u.DestroyIcon(h)
            raise
        # Mantidos vivos durante a vida da janela; o processo possui apenas dois HICONs próprios.
        root._mre_native_handles = handles
    for size,h in enumerate(handles): u.SendMessageW(hwnd,0x80,size,h)  # WM_SETICON
    result = [u.SendMessageW(hwnd,0x7f,size,0) for size in (0,1)]  # WM_GETICON
    if result != handles: raise OSError('WM_GETICON não confirmou os dois ícones nativos')
    return {'plataforma':'windows','nativo':True,'hwnd_externo':int(hwnd),'small':True,'big':True,**_shell_properties(hwnd)}

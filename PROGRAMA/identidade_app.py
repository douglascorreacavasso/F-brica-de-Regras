"""Identidade estável do aplicativo; inicializar antes da primeira janela Tk."""
import sys
from pathlib import Path
APP_ID = 'DouglasCavasso.FabricaDeRegras.Desktop'
VERSION = '31.2.0'

def registrar_identidade():
    if sys.platform != 'win32': return None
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
        root.iconbitmap(default=str(assets()/'icone.ico'))

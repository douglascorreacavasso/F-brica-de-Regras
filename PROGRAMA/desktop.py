"""Entrada do executável desktop; smoke test sem tocar nos dados do usuário."""
import sys
import tempfile
import json
from pathlib import Path


def self_test(report):
    from fabrica import Banco, analisar
    import tkinter, numpy, scipy, cv2, soundfile
    from PIL import Image
    import wave
    with tempfile.TemporaryDirectory() as temp:
        p = Path(temp)
        (p/'regra.txt').write_text('Se chove então molha', encoding='utf-8')
        Image.new('RGB', (16, 16), (100, 50, 20)).save(p/'imagem.png')
        with wave.open(str(p/'audio.wav'), 'wb') as w:
            w.setparams((1, 2, 8000, 0, 'NONE', 'not compressed'))
            w.writeframes(b'\0\0'*800)
        # Exercise non-WAV decoding and video codec in the frozen package.
        soundfile.write(str(p/'audio.flac'), numpy.zeros(800), 8000)
        out = cv2.VideoWriter(str(p/'video.avi'), cv2.VideoWriter_fourcc(*'MJPG'), 5, (32,32))
        if not out.isOpened(): raise RuntimeError('Codec MJPG indisponível')
        for i in range(3): out.write(numpy.full((32,32,3), i*70, dtype=numpy.uint8))
        out.release()
        banco = Banco(p/'db.sqlite')
        for f in ('regra.txt','imagem.png','audio.wav','audio.flac','video.avi'):
            a = analisar(p/f)
            if f == 'video.avi':
                assert a['perfil']['primeiro_quadro_decodificado'] and a['perfil']['quadros_amostrados'] >= 1
            if f == 'audio.flac':
                assert a['perfil']['duracao'] > 0 and a['perfil']['taxa'] == 8000
            banco.salvar(a)
        banco.exportar(p/'export.json')
        data = json.loads((p/'export.json').read_text(encoding='utf-8'))
        assert banco.resumo()['analises'] == 5 and banco.resumo()['regras'] >= 1
        assert data['autorizacao_automatica'] is False
        from identidade_app import registrar_identidade, aplicar_icone, aplicar_icone_nativo, APP_ID
        identidade = registrar_identidade()
        if sys.platform == 'win32':
            import ctypes
            assert identidade is True
            fn=ctypes.windll.shell32.GetCurrentProcessExplicitAppUserModelID
            fn.argtypes=[ctypes.POINTER(ctypes.c_wchar_p)];fn.restype=ctypes.c_long
            ptr=ctypes.c_wchar_p(); assert fn(ctypes.byref(ptr))==0
            try: assert ptr.value==APP_ID
            finally: ctypes.windll.ole32.CoTaskMemFree(ctypes.cast(ptr,ctypes.c_void_p))
        root = tkinter.Tk(); root.withdraw()
        try:
            aplicar_icone(root)
            root.title('Fábrica de Regras — verificação do ícone')
            try: aplicar_icone_nativo(root)
            except OSError: pass  # A verificação obrigatória ocorre com a janela visível.
            root.deiconify(); root.update()
            native = aplicar_icone_nativo(root)
            if sys.platform == 'win32':
                assert native['small'] and native['big'] and native['shell_readback']
                root.withdraw(); root.update(); root.deiconify(); root.update()
                restored = aplicar_icone_nativo(root)
                assert restored['small'] and restored['big'] and restored['shell_readback']
                native['remapeamento_confirmado'] = True
        finally: root.destroy()
        from laboratorio import CENARIOS, executar_cenario
        beta = {key: executar_cenario(key)['automatico'] for key,*_ in CENARIOS}
        assert all(x=='aprovado' for x in beta.values()), beta
        result = {'ok': True, 'analises': 5, 'regras': banco.resumo()['regras'], 'modalidades': ['texto','imagem','wav','flac','video'], 'tk': True, 'app_id_registrado': identidade, 'icone_tk_aplicado': True, 'icone_nativo': native, 'laboratorio': beta}
    Path(report).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')


def run():
    if len(sys.argv)==3 and sys.argv[1]=="--cain-self-test":
        from creative_qa import run as cain_qa
        raise SystemExit(cain_qa("regras",sys.argv[2]))
    if len(sys.argv) == 3 and sys.argv[1] == '--self-test':
        self_test(sys.argv[2]); return
    if len(sys.argv) > 1:
        raise SystemExit('Use o executável sem argumentos para abrir a interface.')
    from fabrica import main
    main()

if __name__ == '__main__':
    run()

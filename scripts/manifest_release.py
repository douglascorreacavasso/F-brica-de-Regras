import argparse, hashlib
from pathlib import Path
EXPECTED = {'Instalar-MRE-Windows-x64.exe','Instalar-MRE-Linux-x64','Instalar-MRE-macOS-x86_64','Instalar-MRE-macOS-arm64','FabricaDeRegras-Setup-x64.exe','FabricaDeRegras-Windows-x64-portable.zip','FabricaDeRegras-Linux-x64-portable.tar.gz','FabricaDeRegras-macOS-x86_64.pkg','FabricaDeRegras-macOS-arm64.pkg','FabricaDeRegras-macOS-x86_64-portable.zip','FabricaDeRegras-macOS-arm64-portable.zip'}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('folder',type=Path);p.add_argument('--complete',action='store_true');a=p.parse_args();found={f.name for f in a.folder.iterdir() if f.is_file() and f.stat().st_size>0}&EXPECTED
    if not found or a.complete and found!=EXPECTED: raise SystemExit(f'Pacotes faltantes: {sorted(EXPECTED-found)}')
    if a.complete:
        import json
        reports={'smoke-instalado.json','smoke-windows-portable.json','smoke-linux-portable.json','smoke-macos-arm64.json','smoke-macos-x86_64.json','smoke-macos-arm64-portable.json','smoke-macos-x86_64-portable.json'}
        for r in reports:
            if json.loads((a.folder/r).read_text(encoding='utf-8'))['ok'] is not True: raise SystemExit(f'Reprovado: {r}')
    lines=[]
    for name in sorted(found):
        with (a.folder/name).open('rb') as f: h=hashlib.file_digest(f,'sha256').hexdigest()
        lines.append(f'{h}  {name}')
    (a.folder/'SHA256SUMS.txt').write_text('\n'.join(lines)+'\n',encoding='ascii')

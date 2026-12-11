"""Build the standalone Windows online installer, no Windows or Python runtime needed at install start."""
import os, pathlib, subprocess, zipfile, hashlib, sys, shutil
root=pathlib.Path(__file__).resolve().parents[1]; src=root/'instalador/local'; setup=src/'cmd/setup'
subprocess.run([sys.executable,str(root/'scripts/icon-coff.py'),str(root/'assets/icone.ico'),str(setup/'icon_windows_amd64.syso')],check=True)
shutil.copy2(setup/'icon_windows_amd64.syso',src/'cmd/launcher/icon_windows_amd64.syso')
with zipfile.ZipFile(setup/'payload.zip','w',zipfile.ZIP_DEFLATED) as z:
    for folder in ('PROGRAMA','assets','original_mcr'):
        for f in sorted((root/folder).rglob('*')):
            if f.is_file() and not any(x in f.parts for x in ('__pycache__','RESULTADOS','.git')) and f.suffix not in ('.pyc','.sqlite','.db'):
                z.write(f,f.relative_to(root).as_posix())
env=dict(os.environ,GOOS='windows',GOARCH='amd64',CGO_ENABLED='0')
subprocess.run(['go','build','-trimpath','-ldflags=-s -w -H=windowsgui','-o',str(setup/'launcher.exe'),'./cmd/launcher'],cwd=src,env=env,check=True)
out=root/'downloads'/'Instalar-MRE-Windows-x64.exe';out.parent.mkdir(exist_ok=True)
subprocess.run(['go','build','-trimpath','-ldflags=-s -w','-o',str(out),'./cmd/setup'],cwd=src,env=env,check=True)
(root/'downloads'/'SHA256-Windows.txt').write_text(hashlib.sha256(out.read_bytes()).hexdigest()+'  '+out.name+'\n',encoding='ascii')
# Keep the end-user entry point and the compatibility copy byte-identical.
shutil.copy2(out,root/'Instalar_Windows.exe')
assert (root/'Instalar_Windows.exe').read_bytes()==out.read_bytes()
print(out, out.stat().st_size)

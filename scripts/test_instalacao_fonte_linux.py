"""Integração real do recuperador em Linux com runtime preexistente, NÃO homologação congelada."""
import hashlib, os, pathlib, shutil, subprocess, sys, tarfile, tempfile, shlex
root=pathlib.Path(__file__).resolve().parents[1]
bootstrap=root/'downloads'/'Instalar-MRE-Linux-x64'
name='FabricaDeRegras-Linux-x64-portable.tar.gz'
with tempfile.TemporaryDirectory(prefix='MRE instalação ') as d:
    d=pathlib.Path(d);home=d/'Usuário teste';home.mkdir();local=d/'offline';local.mkdir();app=d/'FabricaDeRegras';app.mkdir()
    shutil.copytree(root/'PROGRAMA',app/'PROGRAMA',ignore=shutil.ignore_patterns('__pycache__','RESULTADOS','*.sqlite*'))
    shutil.copytree(root/'assets',app/'assets')
    entry=app/'FabricaDeRegras';entry.write_text('#!/bin/sh\ncd "$(dirname "$0")"\nexec '+shlex.quote(sys.executable)+' PROGRAMA/desktop.py "$@"\n',encoding='utf-8');entry.chmod(0o700)
    (app/'link-interno').symlink_to('PROGRAMA/desktop.py')
    def pack():
        with tarfile.open(local/name,'w:gz') as t:t.add(app,arcname=app.name)
        (local/'SHA256SUMS.txt').write_text(hashlib.sha256((local/name).read_bytes()).hexdigest()+'  '+name+'\n',encoding='ascii')
    pack();env=dict(os.environ,HOME=str(home),PYTHONUTF8='1');env.pop('PYTHONPATH',None);env.pop('PYTHONHOME',None)
    def run(*args,ok=True):
        p=subprocess.run([str(bootstrap),*args],cwd=d,env=env,timeout=180)
        if (p.returncode==0)!=ok:raise RuntimeError(f'Unexpected exit {p.returncode}: {args}')
    install=['--offline','--local',str(local),'--no-launch'];run(*install)
    ptr=home/'FabricaDeRegras'/'ativo.txt';first=ptr.read_text();run('--verify-installed')
    run(*install);second=ptr.read_text();assert first!=second and pathlib.Path(first.strip()).exists()
    original=(local/name).read_bytes();(local/name).write_bytes(original+b'corrupt');run(*install,ok=False);assert ptr.read_text()==second
    (local/name).unlink();run(*install,ok=False);assert ptr.read_text()==second
    entry.write_text('#!/bin/sh\nexit 1\n',encoding='utf-8');pack();run(*install,ok=False);assert ptr.read_text()==second
    run('--verify-installed');print('Integração Linux com fonte e runtime existente: instalação, atualização, corrupção, ausência, smoke reprovado e verificação ativa OK.')

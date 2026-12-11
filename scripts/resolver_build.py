"""Choose complete, isolated, tested dependency profiles, never mix individual wheels."""
import argparse, json, os, pathlib, subprocess, sys, tempfile, time
ROOT = pathlib.Path(__file__).resolve().parents[1]
PROFILES = ('conservador', 'alternativo')
TESTS = ['test_evidencia','test_descoberta','test_fabrica_v29','test_motores_v28_1','test_laboratorio']

def attempt(python, profile, dest, run=subprocess.run):
    dest.mkdir(parents=True, exist_ok=False)
    env = dict(os.environ, PYTHONUTF8='1', PYTHONIOENCODING='utf-8', PIP_DISABLE_PIP_VERSION_CHECK='1', PIP_NO_INPUT='1')
    def call(args, cwd=ROOT, timeout=900):
        run([str(a) for a in args], cwd=cwd, env=env, check=True, timeout=timeout)
    call([python, '-X', 'utf8', '-m', 'venv', dest/'env'])
    py = dest/'env'/('Scripts/python.exe' if os.name=='nt' else 'bin/python')
    wheels=dest/'wheels'; wheels.mkdir()
    req=ROOT/'instalador'/'perfis'/f'{profile}.txt'
    call([py,'-m','pip','download','--only-binary=:all:','--retries','3','--timeout','30','-r',req,'-d',wheels])
    call([py,'-m','pip','install','--no-index','--find-links',wheels,'--only-binary=:all:','-r',req])
    call([py,'-m','pip','check'])
    call([py,'-X','utf8','-m','unittest',*TESTS], ROOT/'PROGRAMA',180)
    cmd=[py,'-X','utf8',ROOT/'PROGRAMA'/'desktop.py','--self-test',dest/'smoke.json']
    if sys.platform.startswith('linux') and not os.environ.get('DISPLAY'): cmd=['xvfb-run','-a',*cmd]
    call(cmd,timeout=180)
    if json.loads((dest/'smoke.json').read_text(encoding='utf-8'))['ok'] is not True: raise RuntimeError('smoke nao aprovado')
    with (dest/'lock.txt').open('w',encoding='utf-8') as f:
        run([str(py),'-m','pip','freeze','--all'],stdout=f,check=True,timeout=60,env=env)
    return py

def resolve(pythons, directory, runner=attempt):
    log=[]
    for py in pythons:
        for profile in PROFILES:
            dest=pathlib.Path(tempfile.mkdtemp(prefix=profile+'-',dir=directory))/'isolado'
            try:
                result=runner(py,profile,dest)
                log.append(dict(python=str(py),profile=profile,ok=True)); return result,log
            except (OSError, subprocess.SubprocessError, RuntimeError, ValueError, KeyError) as exc:
                log.append(dict(python=str(py),profile=profile,ok=False,error=str(exc)))
    return None,log

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--python',action='append',default=[]);a=ap.parse_args()
    folder=ROOT/'build'/'perfis';folder.mkdir(parents=True,exist_ok=True)
    pythons = [x for x in a.python if x] if a.python else [sys.executable]
    py,log=resolve(pythons,folder)
    (folder/'tentativas.json').write_text(json.dumps(log,ensure_ascii=False,indent=2),encoding='utf-8')
    if py is None: sys.exit('Nenhum perfil aprovado; veja build/perfis/tentativas.json')
    (folder/'python.txt').write_text(str(py),encoding='utf-8')
    if os.environ.get('GITHUB_ENV'):
        with open(os.environ['GITHUB_ENV'],'a',encoding='utf-8') as f: f.write(f'MRE_BUILD_PYTHON={py}\nPYTHONUTF8=1\nPYTHONIOENCODING=utf-8\n')
    print(py)

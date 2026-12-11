"""Validate the exact portal download served by a local HTTP server, not a mocked Release."""
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from urllib.request import urlopen, Request
from urllib.error import HTTPError
from hashlib import sha256
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
root=Path(__file__).resolve().parents[1]
class Links(HTMLParser):
    def __init__(self):super().__init__();self.links=[]
    def handle_starttag(self,tag,attrs):
        for k,v in attrs:
            if k in ('href','src') and v:self.links.append(v)
server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(root)))
thread=Thread(target=server.serve_forever,daemon=True);thread.start()
try:
    base='http://127.0.0.1:'+str(server.server_port)+'/'
    for f in ['index.html','instalacao.html','index.en.html']:
        with urlopen(base+f,timeout=10) as r:html=r.read().decode('utf-8')
        p=Links();p.feed(html)
        for url in p.links:
            u=urlsplit(url)
            if u.scheme or u.netloc or not u.path:continue
            assert (root/unquote(u.path)).is_file(), (f,url)
    file='Instalar_Windows.exe'
    with urlopen(Request(base+file, method='HEAD'),timeout=10) as r:
        assert r.status==200 and int(r.headers['Content-Length'])>1000000
    try:
        urlopen(Request(base+'ausente-teste.exe',method='HEAD'),timeout=10)
    except HTTPError as e:
        assert e.code==404
    else: raise AssertionError('Arquivo inexistente retornou sucesso')
    with urlopen(base+file,timeout=10) as r:assert r.status==200;data=r.read()
    expected=(root/'downloads/SHA256-Windows.txt').read_text().split()[0]
    assert sha256(data).hexdigest()==expected and data[:2]==b'MZ' and len(data)>1000000
    assert data==(root/'downloads/Instalar-MRE-Windows-x64.exe').read_bytes()
    print('HTTP GET e HEAD 200 no EXE real; HEAD 404 em arquivo ausente; SHA-256 e cópia de compatibilidade conferidos; links locais das três páginas presentes.')
finally:server.shutdown();server.server_close()

const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const {detect,target,available,files}=require('../index.js');
(async()=>{
 for(const [platform,userAgent,expected] of [['Win32','Windows NT 10.0','windows'],['Linux x86_64','Linux','linux'],['MacIntel','Macintosh','mac'],['Linux armv8l','Android',''],['Linux x86_64','CrOS',''],['iPhone','iPhone',''],['unknown','','']])assert.equal(detect({platform,userAgent}),expected);
 assert.equal(detect({platform:'MacIntel',maxTouchPoints:5}),'');
 assert.equal(target('windows'),files.windows);
 for(const p of ['linux','mac','macArm','macIntel',''])assert.equal(target(p),null);
 const root=path.resolve(__dirname,'..'),read=p=>fs.readFileSync(path.join(root,p));
 const binary=read(files.windows),copy=read('downloads/Instalar-MRE-Windows-x64.exe');
 assert.equal(binary.subarray(0,2).toString(),'MZ');assert.ok(binary.equals(copy));
 assert.equal(crypto.createHash('sha256').update(binary).digest('hex'),read('downloads/SHA256-Windows.txt').toString().split(/\s+/)[0]);
 for(const [status,type,length,expected] of [[200,'application/octet-stream','8821248',true],[404,'text/html','123',false],[200,'text/html','123',false],[200,'application/octet-stream','0',false],[302,'application/octet-stream','123',false]]){
  assert.equal(await available(async()=>({status,headers:{get:k=>k==='content-type'?type:length}}),'x'),expected);
 }
 assert.equal(await available(async()=>{throw Error('offline')},'x'),false);
 for(const file of ['index.html','instalacao.html','index.en.html']){
  const html=read(file).toString();
  for(const match of html.matchAll(/(?:href|src)="([^"]+)"/g)){
   const ref=match[1];if(/^(?:https?:|mailto:|#)/.test(ref))continue;
   assert.ok(fs.existsSync(path.join(root,ref.split('#')[0])),file+': '+ref);
  }
 }
 console.log('Portal: plataformas, PE, SHA-256, igualdade do EXE na raiz, disponibilidade HTTP e caminhos locais aprovados.');
})().catch(e=>{console.error(e);process.exitCode=1});

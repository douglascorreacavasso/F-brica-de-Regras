const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
const {detect,target,files}=require('../index.js');
for(const [platform,userAgent,expected] of [['Win32','Windows NT 10.0','windows'],['Linux x86_64','Linux','linux'],['MacIntel','Macintosh','mac'],['Linux armv8l','Android',''],['Linux x86_64','CrOS',''],['iPhone','iPhone',''],['unknown','','']])assert.equal(detect({platform,userAgent}),expected);
assert.equal(target('windows'),files.windows);assert.ok(fs.statSync(path.resolve(__dirname,'..',files.windows)).size>1000000);
assert.equal(target('linux'),'instalacao.html#outras-plataformas');assert.equal(target('mac'),'instalacao.html#outras-plataformas');
const code=fs.readFileSync(require.resolve('../index.js'),'utf8');
for(const [platform,expected] of [['Win32',files.windows],['Linux','instalacao.html#outras-plataformas'],['MacIntel','instalacao.html#outras-plataformas']]){
 const select={value:'',addEventListener(_,fn){this.change=fn}},status={},btn={setAttribute(){},removeAttribute(){}};
 const ctx={location:{hostname:'owner.github.io',pathname:'/project/'},navigator:{platform,userAgent:platform},document:{querySelector(s){return {'#plataforma':select,'#status-download':status,'#baixar':btn}[s]}},fetch(){throw Error('Não deve consultar Release nem API')}};
 vm.runInNewContext(code,ctx);assert.equal(btn.href,expected);select.value='windows';select.change();assert.equal(btn.href,files.windows);
}
console.log('Portal: download relativo Windows existente, seleção de plataforma, nenhum acesso a Release/API.')

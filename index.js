/* Portal local: o único instalador atualmente distribuído é o Windows online. */
(function(){
'use strict';
const files={windows:'Instalar_Windows.exe'};
function detect(nav){
 const ua=nav.userAgent||'',p=nav.userAgentData?.platform||nav.platform||'';
 if(/Android|iPhone|iPad|iPod|CrOS/i.test(ua)||(/Mac/i.test(p)&&nav.maxTouchPoints>1))return '';
 if(/Windows|Win32|Win64/i.test(p+' '+ua))return 'windows';
 if(/Mac/i.test(p+' '+ua))return 'mac';
 if(/Linux/i.test(p+' '+ua))return 'linux';return '';
}
function target(key){return key==='windows'?files.windows:null;}
async function available(fetcher,url){
 const controller=new AbortController(),timer=setTimeout(()=>controller.abort(),8000);
 try{
  const r=await fetcher(url,{method:'HEAD',cache:'no-store',redirect:'error',signal:controller.signal});
  const type=(r.headers.get('content-type')||'').toLowerCase();
  const length=r.headers.get('content-length');
  return r.status===200&&!type.includes('text/html')&&!(length!==null&&Number(length)<=0);
 }catch{return false;}finally{clearTimeout(timer);}
}
if(typeof module!=='undefined'&&module.exports){module.exports={detect,target,available,files};return;}
const picker=document.querySelector('#plataforma'),status=document.querySelector('#status-download'),btn=document.querySelector('#baixar');
if(!picker||!status||!btn)return;
const en=document.documentElement.lang==='en';
const msg=(pt,eng)=>en?eng:pt;
let generation=0;
function disable(label){btn.removeAttribute('href');btn.removeAttribute('download');btn.setAttribute('aria-disabled','true');btn.textContent=label;}
async function render(){
 const id=++generation,key=picker.value,url=target(key);
 disable(msg('Download indisponível','Download unavailable'));
 if(!url){
  status.textContent=key?msg('Não há instalador final homologado para esta plataforma.','No approved final installer for this platform.'):msg('Escolha o sistema de seu computador.','Choose your desktop operating system.');
  return;
 }
 status.textContent=msg('Verificando o instalador incluído...','Checking the included installer...');
 if(location.protocol!=='file:'&&!(await available(fetch,url))){
  if(id!==generation)return;
  status.textContent=msg('Arquivo indisponível neste servidor. Não haverá redirecionamento. Use o pacote completo extraído.','File unavailable on this server. No redirect will occur. Use the extracted complete package.');
  return;
 }
 if(id!==generation)return;
 btn.href=url;btn.setAttribute('download','Instalar_Windows.exe');btn.removeAttribute('aria-disabled');
 btn.textContent=msg('Baixar instalador Windows x64 (online, candidato)','Download Windows x64 online installer (candidate)');
 status.textContent=location.protocol==='file:'?msg('Arquivo relativo ao pacote completo extraído; a disponibilidade local não pode ser verificada pelo navegador. Também pode executar Instalar_Windows.exe diretamente.','Relative file in the fully extracted package; the browser cannot verify local availability. You can also run Instalar_Windows.exe directly.'):msg('Servidor confirmou disponibilidade do arquivo. Instalação online; não é uma versão final homologada.','Server confirmed the file is available. Online installation; not a fully approved release.');
}
picker.value=detect(navigator);picker.addEventListener('change',render);render();
})();

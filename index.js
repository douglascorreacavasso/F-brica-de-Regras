/* A distribuição Windows está incluída no próprio repositório. Nunca redireciona a Release inexistente. */
(function(root){
 const files={windows:'downloads/Instalar-MRE-Windows-x64.exe'};
 function detect(nav){const ua=nav.userAgent||'',p=nav.userAgentData?.platform||nav.platform||'';
 if(/Android|iPhone|iPad|iPod|CrOS/i.test(ua)||(/Mac/i.test(p)&&nav.maxTouchPoints>1))return '';
 if(/Windows|Win32|Win64/i.test(p+' '+ua))return 'windows';if(/Mac/i.test(p+' '+ua))return 'mac';if(/Linux/i.test(p+' '+ua))return 'linux';return '';}
 function target(key){return key==='windows'?files.windows:'instalacao.html#outras-plataformas';}
 if(typeof module!=='undefined'&&module.exports){module.exports={detect,target,files};return;}
 const picker=document.querySelector('#plataforma'),status=document.querySelector('#status-download'),btn=document.querySelector('#baixar');if(!picker||!btn)return;
 picker.value=detect(navigator);
 function render(){const key=picker.value;btn.href=target(key);btn.removeAttribute('download');
 if(key==='windows'){btn.textContent='Baixar instalador Windows x64 (online)';btn.setAttribute('download','Instalar-MRE-Windows-x64.exe');status.textContent='Instalador incluído neste projeto. Não depende de Release. Requer internet para dependências; versão candidata, ainda sem homologação Windows nativa.';return;}
 btn.textContent='Consultar instruções e plataformas';status.textContent=key?'Distribuição completa desta plataforma ainda não homologada. Não há download de instalador final disponível.':'Escolha seu sistema operacional. Em celulares, abra a página no computador.';}
 picker.addEventListener('change',render);render();
})(typeof globalThis!=='undefined'?globalThis:this);

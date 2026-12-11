(function(){
  const cfg={...MRE_CONFIG};
  const host=location.hostname;
  const first=location.pathname.split('/').filter(Boolean)[0];
  if(host.endsWith('.github.io') && first && !first.includes('.')) {cfg.owner=host.slice(0,-10);cfg.repo=first;}
  const base='https://github.com/'+encodeURIComponent(cfg.owner)+'/'+encodeURIComponent(cfg.repo);
  document.querySelectorAll('[data-url]').forEach(a=>{
    const type=a.dataset.url;
    a.href=type==='repo'?base:type==='releases'?base+'/releases':type==='checksum'?base+'/releases/download/'+cfg.tag+'/SHA256SUMS.txt':base+'/releases/download/'+cfg.tag+'/FabricaDeRegras-Setup-x64.exe';
  });
})();

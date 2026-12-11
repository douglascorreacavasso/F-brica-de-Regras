/* Compatibilidade para páginas antigas. Nunca inventar URL de binário. */
(function(){
 const base='https://github.com/douglascorreacavasso/F-brica-de-Regras';
 document.querySelectorAll('[data-url]').forEach(a=>{
  if(a.dataset.url==='repo'){a.href=base;return;}
  a.removeAttribute('href');a.removeAttribute('download');a.setAttribute('aria-disabled','true');
  a.title='Consulte a página atual de instalação. Nenhuma Release foi presumida.';
 });
})();

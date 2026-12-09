/* Relative type scale. Storage is optional; offline lesson links carry the preference. */
(() => {
  'use strict';
  const root = document.documentElement, key = 'cloud-trio-lab.reader-size.v2';
  const valid = size => ['comfortable','large','extra'].includes(size);
  const isFile = location.protocol === 'file:';
  let current;
  function stored() {
    try {
      const value = JSON.parse(localStorage.getItem(key));
      return value && valid(value.size) && Number.isFinite(value.at) ? value : null;
    } catch { return null; }
  }
  function initial() {
    const pref = stored(), url = new URL(location.href);
    const incoming = isFile && valid(url.searchParams.get('read')) ? {size:url.searchParams.get('read'),at:Number(url.searchParams.get('readAt')) || 0} : null;
    return [pref, incoming, current].filter(Boolean).sort((a,b) => b.at-a.at)[0] || {size:'comfortable',at:0};
  }
  function remember(pref) { try { localStorage.setItem(key, JSON.stringify(pref)); } catch { /* Browser may block file storage. */ } }
  function markURL(url,pref) { url.searchParams.set('read',pref.size);url.searchParams.set('readAt',String(pref.at));return url.href; }
  function apply(pref) {
    current=pref;root.dataset.reading=pref.size;
    document.querySelectorAll('[data-reader-size]').forEach(button => button.setAttribute('aria-pressed',String(button.dataset.readerSize===pref.size)));
    if (!isFile) return;
    document.querySelectorAll('a[href]').forEach(link => {
      const raw=link.getAttribute('href'); if(!raw||raw.startsWith('#')||link.hasAttribute('download'))return;
      const dest=new URL(raw,location.href);if(dest.protocol==='file:' && dest.pathname.endsWith('.html'))link.href=markURL(dest,pref);
    });
  }
  current=initial();root.dataset.reading=current.size;
  function wire() {
    apply(initial());
    if(isFile && current.at)remember(current);
    document.querySelectorAll('[data-reader-toolbar]').forEach(bar => {
      bar.hidden=false;
      bar.addEventListener('click',event => {
        const b=event.target.closest('button[data-reader-size]');if(!b||!bar.contains(b)||!valid(b.dataset.readerSize))return;
        const pref={size:b.dataset.readerSize,at:Date.now()};apply(pref);remember(pref);
        if(isFile)try{history.replaceState(null,'',markURL(new URL(location.href),pref));}catch{/* links still carry the choice */}
      });
    });
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',wire,{once:true});else wire();
  window.addEventListener('storage',event=>{if(event.key===key)apply(stored()||{size:'comfortable',at:0});});
  window.addEventListener('pageshow',event=>{if(event.persisted)apply(initial());});
})();

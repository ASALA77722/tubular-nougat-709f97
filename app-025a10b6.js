document.addEventListener('DOMContentLoaded',()=>{
 const menu=document.querySelector('.menu-toggle'),mobile=document.querySelector('#mobile-nav');
 if(menu&&mobile){menu.addEventListener('click',()=>{const open=menu.getAttribute('aria-expanded')==='true';menu.setAttribute('aria-expanded',String(!open));menu.setAttribute('aria-label',open?'Ouvrir le menu':'Fermer le menu');mobile.hidden=open});mobile.querySelectorAll('a').forEach(a=>a.addEventListener('click',()=>{mobile.hidden=true;menu.setAttribute('aria-expanded','false')}))}
 const search=document.querySelector('#guide-search');if(!search)return;
 const guides=[...document.querySelectorAll('.guide-card')],products=[...document.querySelectorAll('.offer-card[data-cat]')],status=document.querySelector('#results-status'),empty=document.querySelector('#empty-state');
 const norm=s=>s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'');
 function update(scroll=false){const words=norm(search.value.trim()).split(/\s+/).filter(Boolean).map(w=>w.length>3?w.replace(/s$/,''):w);let ng=0,np=0;
 function match(card){const text=norm((card.dataset.search||'')+' '+card.textContent);return words.every(w=>text.includes(w))}
 guides.forEach(c=>{c.hidden=!match(c);if(!c.hidden)ng++});
 products.forEach(c=>{const bon=c.dataset.cat===undefined||catActive==='tout'||c.dataset.cat===catActive;c.hidden=!(bon&&match(c));if(!c.hidden)np++});
 if(empty)empty.hidden=ng!==0;status.textContent=ng+' guide'+(ng>1?'s':'')+' et '+np+' produit'+(np>1?'s':'')+' trouvé'+(ng+np>1?'s':'')+'.'+(np?' Les fiches IKEA et Amazon sont plus bas.':'');
 if(scroll){const firstGuide=guides.find(c=>!c.hidden),firstProduct=products.find(c=>!c.hidden),target=firstGuide||firstProduct||document.querySelector('#guides');target?.scrollIntoView({behavior:'smooth',block:'start'});}
 }
 // filtres par catégorie de produits
 let catActive='tout';
 const pastilles=[...document.querySelectorAll('.cat-filter')];
 pastilles.forEach(b=>b.addEventListener('click',()=>{
   catActive=b.dataset.cat;
   pastilles.forEach(x=>x.classList.toggle('is-active',x===b));
   update();
 }));
 // une recherche arrivee par un lien (?q=...) est deja appliquee
 const q0=new URLSearchParams(location.search).get('q');
 if(q0){search.value=q0;}
 search.addEventListener('input',()=>update());document.querySelector('#main-search').addEventListener('submit',e=>{e.preventDefault();update(true)});
 document.querySelectorAll('[data-query]').forEach(b=>b.addEventListener('click',()=>{search.value=b.dataset.query;if(!b.dataset.query){catActive='tout';pastilles.forEach(x=>x.classList.toggle('is-active',x.dataset.cat==='tout'))}update(true)}));
 document.querySelector('#reset-search')?.addEventListener('click',()=>{search.value='';catActive='tout';pastilles.forEach(x=>x.classList.toggle('is-active',x.dataset.cat==='tout'));update();search.focus()});
 document.addEventListener('keydown',e=>{if(e.key==='/'&&!['INPUT','TEXTAREA'].includes(document.activeElement.tagName)){e.preventDefault();search.focus()}});function memoriserQ(){try{const u=new URLSearchParams(location.search);const v=search.value.trim();if(v)u.set('q',v);else u.delete('q');const qs=u.toString();history.replaceState(null,'',location.pathname+(qs?'?'+qs:''))}catch(e){}}
 search.addEventListener('input',memoriserQ);
 update();
});

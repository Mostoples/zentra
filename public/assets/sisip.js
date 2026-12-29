// Halaman bagian (jamu, skrining, dst.) hidup di dalam aplikasi satu alamat. Dibuka langsung -> diarahkan ke aplikasi, kecuali ?solo.
(()=>{const n=location.pathname.split('/')[1],q=new URLSearchParams(location.search);
if(top===self){if(!q.has('solo')&&!q.has('test')){q.delete('solo');location.replace('/#/'+n+(q.size?'?'+q:''))}return}
document.documentElement.classList.add('emb');
addEventListener('click',e=>{const a=e.target.closest('a[href]');if(!a)return;const u=new URL(a.href);if(u.origin!==location.origin){if(u.protocol.startsWith('http')){a.target='_blank'}return}if(a.getAttribute('href')[0]==='#')return;e.preventDefault();parent.postMessage({z:'buka',ke:u.pathname+u.search+u.hash},location.origin)},true);
addEventListener('message',e=>{if(e.origin!==location.origin||e.data?.z!=='nadi')return;window.NADI=e.data;dispatchEvent(new CustomEvent('nadi',{detail:e.data}))});
parent.postMessage({z:'siap'},location.origin)})();

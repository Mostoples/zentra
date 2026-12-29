// alamat lama /app/: hapus diri dan cache-nya, aplikasi kini berada di /
self.addEventListener('install',()=>self.skipWaiting());self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>/^zentra-app-\d$/.test(x)).map(x=>caches.delete(x)))).then(()=>self.registration.unregister())));

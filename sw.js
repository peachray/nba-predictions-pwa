self.addEventListener('fetch',e=>{if(e.request.url.includes('predictions.json'))return;e.respondWith(fetch(e.request).catch(()=>caches.match(e.request)))});

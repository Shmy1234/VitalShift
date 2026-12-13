self.addEventListener("install",e=>e.waitUntil(caches.open("vitalshift-offline").then(c=>c.addAll(["/offline.html","/brand/mark.svg"]))))
self.addEventListener("fetch",e=>{if(e.request.mode==="navigate"&&e.request.method==="GET")e.respondWith(fetch(e.request).catch(()=>caches.match("/offline.html")))})

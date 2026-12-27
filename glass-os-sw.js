const CACHE="glass-os-v17";
const ASSETS=["./glassmac.html","./download.html","./start.html","./search.html","./legal.html","./opensearch.xml","./glass-os.webmanifest","./glass-os-licensing.json","./assets/glass-os-icon-192.svg","./assets/glass-os-icon-512.svg","./assets/glass-os-icon-maskable-512.svg","./assets/glass-os-logo.svg","./assets/glass-os-background.svg","./assets/glass-os-ouroboros-background.svg"];
self.addEventListener("install",e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(ASSETS)).then(()=>self.skipWaiting()))});
self.addEventListener("activate",e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==CACHE).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
self.addEventListener("fetch",e=>{
  if(e.request.method!=="GET")return;
  if(e.request.mode==="navigate"){
    e.respondWith(fetch(e.request).then(r=>{const c=r.clone();
      const key=new URL(e.request.url).pathname.endsWith("search.html")?"./search.html":new URL(e.request.url).pathname.endsWith("download.html")?"./download.html":new URL(e.request.url).pathname.endsWith("start.html")?"./start.html":"./glassmac.html";
      caches.open(CACHE).then(x=>x.put(key,c));return r})
      .catch(()=>caches.match(e.request,{ignoreSearch:true}).then(m=>m||caches.match("./glassmac.html"))));
    return;
  }
  e.respondWith(caches.match(e.request).then(hit=>hit||fetch(e.request)));
});

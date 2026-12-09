import json, sys, os, hashlib
from PIL import Image
src, catalog, icon, out = sys.argv[1:5]
html = open(src, encoding='utf-8').read()
cat = json.load(open(catalog, encoding='utf-8'))
data = json.dumps(cat, ensure_ascii=False, separators=(',',':')).replace('</', '<\\/')
os.makedirs(out, exist_ok=True)
# Artifact-Version: eine Datei ohne PWA-Kopf
single = html.replace('/*__CATALOG__*/', data).replace('<!--PWA_HEAD-->', '')
open(os.path.join(out, 'einzeldatei.html'), 'w', encoding='utf-8').write(single)
head = '<link rel="manifest" href="manifest.webmanifest">\n<link rel="apple-touch-icon" href="icon-180.png">\n<link rel="icon" href="icon-192.png">'
pwa = html.replace('/*__CATALOG__*/', data).replace('<!--PWA_HEAD-->', head)
web = os.path.join(out, 'web'); os.makedirs(web, exist_ok=True)
open(os.path.join(web, 'index.html'), 'w', encoding='utf-8').write(pwa)
im = Image.open(icon).convert('RGB')
for s in (180, 192, 512):
    im.resize((s, s), Image.LANCZOS).save(os.path.join(web, f'icon-{s}.png'))
json.dump({"name":"AP2 Mechatronik lernen","short_name":"AP2 Lernen","lang":"de","start_url":"./","scope":"./","display":"standalone",
 "background_color":"#1b1f23","theme_color":"#1b1f23","icons":[{"src":"icon-192.png","sizes":"192x192","type":"image/png"},{"src":"icon-512.png","sizes":"512x512","type":"image/png","purpose":"any"}]},
 open(os.path.join(web,'manifest.webmanifest'),'w'), ensure_ascii=False, indent=1)
ver = hashlib.sha1(pwa.encode()).hexdigest()[:10]
sw = f"""const CACHE='ap2-{ver}';
const FILES=['./','index.html','manifest.webmanifest','icon-180.png','icon-192.png','icon-512.png'];
self.addEventListener('install',e=>{{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(FILES)).then(()=>self.skipWaiting()))}});
self.addEventListener('activate',e=>{{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(n=>n!==CACHE).map(n=>caches.delete(n)))).then(()=>self.clients.claim()))}});
self.addEventListener('fetch',e=>{{
 if(e.request.method!=='GET')return;
 const u=new URL(e.request.url);
 if(u.origin===location.origin){{
  // erst Netz (für Updates), sonst Cache
  e.respondWith(fetch(e.request).then(r=>{{const c=r.clone();caches.open(CACHE).then(x=>x.put(e.request,c));return r}}).catch(()=>caches.match(e.request,{{ignoreSearch:true}}).then(r=>r||caches.match('index.html'))));
 }} else if(/fonts\\.(googleapis|gstatic)\\.com$/.test(u.hostname)){{
  e.respondWith(caches.match(e.request).then(r=>r||fetch(e.request).then(n=>{{const c=n.clone();caches.open(CACHE).then(x=>x.put(e.request,c));return n}})));
 }}
}});
"""
open(os.path.join(web,'sw.js'),'w').write(sw)
print(len(cat['questions']), 'Fragen;', len(pwa)//1024, 'KB')

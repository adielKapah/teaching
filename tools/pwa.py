import os,re,sys
from PIL import Image,ImageDraw,ImageFont
OUT="/home/claude/teaching"
os.makedirs(f"{OUT}/assets/icons",exist_ok=True)
def icon(sz,path,mask=False):
  im=Image.new("RGB",(sz,sz),(47,91,211)); d=ImageDraw.Draw(im)
  pad=int(sz*(0.22 if mask else 0.14))
  # simple open-book mark + </> text
  d.rounded_rectangle([pad,pad,sz-pad,sz-pad],radius=int(sz*0.08),fill=(255,255,255))
  try: f=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",int(sz*0.26))
  except Exception: f=ImageFont.load_default()
  t="</>"; w,h=d.textbbox((0,0),t,font=f)[2:]
  d.text(((sz-w)/2,(sz-h)/2-sz*0.02),t,fill=(47,91,211),font=f)
  im.save(path)
icon(192,f"{OUT}/assets/icons/icon-192.png"); icon(512,f"{OUT}/assets/icons/icon-512.png"); icon(512,f"{OUT}/assets/icons/maskable-512.png",True); icon(180,f"{OUT}/assets/icons/apple-touch-icon.png")
open(f"{OUT}/manifest.webmanifest","w").write('''{
  "name": "חומרי הוראה",
  "short_name": "חומרי הוראה",
  "lang": "he",
  "dir": "rtl",
  "start_url": "./",
  "scope": "./",
  "display": "standalone",
  "background_color": "#ffffff",
  "theme_color": "#2f5bd3",
  "icons": [
    {"src": "assets/icons/icon-192.png", "sizes": "192x192", "type": "image/png"},
    {"src": "assets/icons/icon-512.png", "sizes": "512x512", "type": "image/png"},
    {"src": "assets/icons/maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}
  ]
}
''')
open(f"{OUT}/sw.js","w").write('''// Network first: every page you open is saved, and shown from the saved copy when there is no internet.
const CACHE = "teaching-v1";
self.addEventListener("install", e => { self.skipWaiting(); e.waitUntil(caches.open(CACHE).then(c => c.addAll(["./", "./index.html", "./assets/style.css", "./offline.html"]))); });
self.addEventListener("activate", e => { e.waitUntil((async () => { for (const k of await caches.keys()) if (k !== CACHE) await caches.delete(k); await self.clients.claim(); })()); });
self.addEventListener("fetch", e => {
  const r = e.request;
  if (r.method !== "GET") return;
  const u = new URL(r.url);
  const same = u.origin === self.location.origin;
  const font = /fonts\\.(googleapis|gstatic)\\.com$/.test(u.hostname);
  if (!same && !font) return;
  e.respondWith((async () => {
    try {
      const res = await fetch(r);
      if (res && (res.ok || res.type === "opaque")) { const c = await caches.open(CACHE); c.put(r, res.clone()); }
      return res;
    } catch (err) {
      const hit = await caches.match(r, {ignoreSearch: true});
      if (hit) return hit;
      if (r.mode === "navigate") return (await caches.match("./offline.html")) || Response.error();
      return Response.error();
    }
  })());
});
''')
open(f"{OUT}/offline.html","w").write('''<!DOCTYPE html><html lang="he" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>אין חיבור</title><link rel="stylesheet" href="assets/style.css"></head>
<body><main><h1>אין חיבור לאינטרנט</h1><p>הדף הזה עוד לא נשמר במכשיר. דפים שכבר פתחת זמינים גם בלי אינטרנט.</p><p><a href="./index.html">לדף הבית</a></p></main></body></html>''')
# inject into every html page
n=0
for dp,dn,fn in os.walk(OUT):
  dn[:]=[d for d in dn if d not in(".git","tools")]
  for f in fn:
    if not f.endswith(".html"): continue
    p=os.path.join(dp,f); rel=os.path.relpath(OUT,dp); up="" if rel=="." else rel+"/"
    t=open(p,errors="ignore").read()
    if "manifest.webmanifest" in t or "</head>" not in t: continue
    tag=f'<link rel="manifest" href="{up}manifest.webmanifest"><meta name="theme-color" content="#2f5bd3"><link rel="apple-touch-icon" href="{up}assets/icons/apple-touch-icon.png"><meta name="apple-mobile-web-app-capable" content="yes"><script>if("serviceWorker" in navigator)navigator.serviceWorker.register("{up}sw.js").catch(()=>{{}});</script>'
    t=t.replace("</head>",tag+"</head>",1); open(p,"w").write(t); n+=1
print("injected",n)

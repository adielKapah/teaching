import json,os,re,shutil,subprocess,html,glob,base64
S="/home/user/stage"; OUT="/home/claude/teaching"; IT=f"{S}/items"
items=json.load(open(f"{S}/classified.json"))
AREAS={"foundations":("cs-foundations","מדמ\"ח יסודות (י–י\"א)","C#: מבוא, תנאים, לולאות, מחרוזות, מערכים, פעולות ומחלקות"),
 "cs12":("cs-12","מדמ\"ח י\"ב","מבני נתונים ו־OOP: רקורסיה, יעילות, תור, שרשרת חוליות, עצים ובגרות"),
 "web":("web","תכנות בסביבת האינטרנט","צד לקוח, צד שרת, מסד נתונים ופרויקט"),
 "data-science":("data-science","מבוא למדעי הנתונים ולמידת מכונה","pandas, EDA, KNN, מדדים, SVM, פרספטרון ותלקיט"),
 "math-371":("math-371","מתמטיקה 371","שאלון 35371: דפי עבודה, שאלות ותשובות"),
 "training":("training","השתלמויות וערכות הוראה","ערכה לכל השתלמות: סייבר, למידת מכונה, טלפונים חכמים, אפליקציות נתונים ועוד"),
 "misc":("misc","שונות","חומרים שלא שויכו לקורס")}
ROLE_HE={"explain":"הסבר","worksheet":"דף עבודה","homework":"שיעורי בית","slides":"מצגת","live-code":"קוד חי","guide":"מדריך למורה","plan":"תכנון","solutions":"פתרונות","booklet":"חוברת","exam":"מבחן / בוחן","review":"חזרה","index":"אינדקס","doc":"מסמך"}
ROLE_ORDER=["index","plan","explain","slides","live-code","worksheet","booklet","homework","review","exam","solutions","guide","doc"]
def esc(s): return html.escape(s,quote=True)
# ---------- assign paths ----------
import collections as _c
_sc=_c.defaultdict(_c.Counter)
for x in items:
  if x.get("series"): _sc[(x["area"],x["topic"])][x["series"]]+=1
SERDIR={}
for k,cnt in _sc.items():
  if len(cnt)<2: continue
  main=cnt.most_common(1)[0][0]; j=1
  for ser in sorted(cnt):
    if ser==main: continue
    m=re.match(r"יחידה (\d+)",ser)
    if m: SERDIR[(k,ser)]=f"unit-{int(m.group(1)):02d}"
    else: j+=1; SERDIR[(k,ser)]=f"part-{j}"
used=set()
def lesson_key(l): return "" if not l else ("lesson-"+"-".join(f"{n:02d}" for n in l))
for x in items:
  if x["area"]=="home":
    x["dir"]="archive"; x["name"]=x.get("archive_name","home-page"); continue
  ad=AREAS[x["area"]][0]
  d=f"{ad}/{x['topic']}" if x["area"]!="training" else f"{ad}/{x['topic']}"
  sd=SERDIR.get(((x["area"],x["topic"]),x.get("series")))
  if sd: d+=f"/{sd}"
  if x["sub"]: d+=f"/{x['sub']}"
  base="-".join(p for p in [lesson_key(x["lesson"]),("course-index" if x["role"]=="index" else x["role"])] if p) or "doc"
  if x["title"]=="מעבדת מבני נתונים": base="data-structures-lab"
  if x["title"]=="מעבדת תנאים": base="conditions-lab"
  n=base;i=2
  while f"{d}/{n}" in used: n=f"{base}-{i}";i+=1
  used.add(f"{d}/{n}"); x["dir"]=d; x["name"]=n
for x in items:
  x["page"]=(f"{x['dir']}/{x['name']}/index.html" if x["type"] in("Web","Design") else f"{x['dir']}/{x['name']}.html").lstrip("/")
byid={x["id"]:x for x in items}
def rel(frm,to):
  return os.path.relpath(to,os.path.dirname(frm) or ".")
LINK=re.compile(r'https://claude\.ai/(?:code/)?artifact/(?:[^"\'\s<>)]*-)?([A-Za-z0-9]{22})\b')
def rewrite(txt,frm):
  def f(m):
    t=byid.get(m.group(1))
    return rel(frm,t["page"]) if t else m.group(0)
  return LINK.sub(f,txt)
def crumbs(x):
  depth=x["page"].count("/")
  up="../"*depth
  parts=[f'<a href="{up}index.html">דף הבית</a>']
  if x["area"] in AREAS:
    ad,an,_=AREAS[x["area"]]; parts.append(f'<a href="{up}{ad}/index.html">{esc(an)}</a>')
    parts.append(f'<a href="{up}{ad}/{x["topic"]}/index.html">{esc(x["topic_name"])}</a>')
  return up,' › '.join(parts)
def page(title,body,up,crumb,extra_head=""):
  return f'''<!DOCTYPE html>
<html lang="he" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><link rel="stylesheet" href="{up}assets/style.css">{extra_head}</head>
<body><main>
<nav class="crumbs">{crumb}</nav>
{body}
</main></body></html>
'''
# ---------- converters ----------
def conv_doc(x):
  src=f"{IT}/{x['slug']}"
  parts=sorted(glob.glob(f"{src}/doc.part*.docx")) or ([f"{src}/doc.docx"] if os.path.exists(f"{src}/doc.docx") else [])
  outp=f"{OUT}/{x['page']}"; os.makedirs(os.path.dirname(outp),exist_ok=True)
  up,cr=crumbs(x)
  frag=""
  for p in parts:
    tmp="/tmp/_nb.docx"; subprocess.run(["python3","-I","/home/user/scripts/nbsp.py",p,tmp],check=True)
    r=subprocess.run(["pandoc","-f","docx+styles","-t","html","--no-highlight","--lua-filter","/home/user/scripts/code.lua",tmp],capture_output=True,text=True)
    frag+=r.stdout
  dl=""
  if len(parts)==1:
    shutil.copy(parts[0],f"{OUT}/{x['dir']}/{x['name']}.docx"); dl=f'<p class="dl">⬇ <a href="{x["name"]}.docx" download>הורדה כקובץ Word</a></p>'
  elif parts:
    links=[]
    for i,p in enumerate(parts,1):
      shutil.copy(p,f"{OUT}/{x['dir']}/{x['name']}.part{i}.docx"); links.append(f'<a href="{x["name"]}.part{i}.docx" download>חלק {i}</a>')
    dl='<p class="dl">⬇ הורדה כקובץ Word: '+" · ".join(links)+'</p>'
  elif os.path.exists(f"{src}/doc.pdf"):
    shutil.copy(f"{src}/doc.pdf",f"{OUT}/{x['dir']}/{x['name']}.pdf"); dl=f'<p class="dl">⬇ <a href="{x["name"]}.pdf">PDF</a></p>'
  # drop duplicate leading h1 if equals title; keep content
  body=dl+frag
  if not frag.lstrip().startswith("<h1"): body=f"<h1>{esc(x['title'])}</h1>"+body
  open(outp,"w").write(rewrite(page(x["title"],body,up,cr),x["page"]))
VIEWER_JS=r'''
const slides=[...document.querySelectorAll('.deck > section')];let i=0;slides.forEach((s,k)=>s.style.counterSet='page '+(k+1));
const stage=document.querySelector('.deck');const ctr=document.getElementById('ctr');
function fit(){var nar=window.innerWidth<900&&window.innerWidth<window.innerHeight;document.body.classList.toggle('list',nar);document.documentElement.style.setProperty('--z',((window.innerWidth-16)/1920).toFixed(4));if(nar){stage.style.transform='';stage.parentElement.style.height='';stage.parentElement.style.width='';slides.forEach(s=>s.style.display='flex');return;}if(document.body.classList.contains('grid')){stage.style.transform='';return;}const w=window.innerWidth-16,h=window.innerHeight-64;const s=Math.min(w/1920,h/1080);stage.style.transform=`scale(${s})`;stage.parentElement.style.height=(1080*s)+'px';stage.parentElement.style.width=(1920*s)+'px';}
function show(n){i=Math.max(0,Math.min(slides.length-1,n));if(document.body.classList.contains('list')){ctr.textContent=slides.length+' שקפים';return;}slides.forEach((s,k)=>s.style.display=k===i?'flex':'none');ctr.textContent=(i+1)+' / '+slides.length;location.hash=i+1;}
document.getElementById('prev').onclick=()=>show(i-1);document.getElementById('next').onclick=()=>show(i+1);
document.getElementById('all').onclick=()=>{document.body.classList.toggle('grid');if(document.body.classList.contains('grid')){slides.forEach(s=>s.style.display='flex');}else show(i);fit();};
document.addEventListener('keydown',e=>{if(e.key==='ArrowLeft'||e.key===' '||e.key==='PageDown')show(i+1);if(e.key==='ArrowRight'||e.key==='PageUp')show(i-1);});
let sx=null;stage.parentElement.addEventListener('touchstart',e=>sx=e.touches[0].clientX);stage.parentElement.addEventListener('touchend',e=>{if(sx===null)return;const dx=e.changedTouches[0].clientX-sx;if(Math.abs(dx)>40)show(dx<0?i-1:i+1);sx=null;});
window.addEventListener('resize',function(){fit();show(i);});window.addEventListener('pageshow',function(){fit();show(i);});window.addEventListener('load',function(){fit();show(i);});requestAnimationFrame(function(){fit();show(i);});fit();show((parseInt(location.hash.slice(1))||1)-1);
'''
def conv_slides(x):
  src=f"{IT}/{x['slug']}/project"
  dj=json.load(open(f"{src}/deck.json"))
  css=open(f"{src}/deck.css").read() if os.path.exists(f"{src}/deck.css") else ""
  fonts="".join(f'<link rel="stylesheet" href="{esc(f["href"])}">' for f in dj.get("faces",{}).values() if f.get("href","").startswith("https://fonts.googleapis.com/"))
  outp=f"{OUT}/{x['page']}"; od=os.path.dirname(outp); os.makedirs(od,exist_ok=True)
  secs=[]
  blobdir=None
  for sid in dj.get("order",[]):
    p=f"{src}/slides/{sid}.html"
    if not os.path.exists(p): continue
    h=open(p).read()
    if "/_blob/" in h:
      blobdir=f"{x['name']}-img"
      h=re.sub(r'(src|href)="/_blob/([0-9a-f]+)"',lambda m:f'{m.group(1)}="{blobdir}/{m.group(2)}"',h)
    secs.append(h)
  if blobdir and os.path.isdir(f"{src}/_blob"):
    os.makedirs(f"{od}/{blobdir}",exist_ok=True)
    allh="\n".join(secs); ren={}
    for fn in os.listdir(f"{src}/_blob"):
      b=open(f"{src}/_blob/{fn}","rb").read(16)
      ext=".png" if b.startswith(b"\x89PNG") else ".jpg" if b[:3]==b"\xff\xd8\xff" else ".gif" if b[:3]==b"GIF" else ".webp" if b[8:12]==b"WEBP" else ".svg" if b.lstrip().startswith(b"<") else ""
      shutil.copy(f"{src}/_blob/{fn}",f"{od}/{blobdir}/{fn}{ext}"); ren[fn]=fn+ext
    secs=[re.sub(rf'{re.escape(blobdir)}/([0-9a-f]+)"',lambda m:f'{blobdir}/{ren.get(m.group(1),m.group(1))}"',h) for h in secs]
  up,cr=crumbs(x)
  topic_href=f"{up}{AREAS[x['area']][0]}/{x['topic']}/index.html" if x["area"] in AREAS else f"{up}index.html"
  doc=f'''<!DOCTYPE html>
<html lang="he" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(x['title'])}</title>{fonts}
<style>
html,body{{margin:0;padding:0;background:#2b2b30;overflow-x:hidden}}
#vbar{{position:fixed;top:0;left:0;right:0;height:48px;display:flex;gap:8px;align-items:center;padding:0 12px;background:#1d1d22;color:#eee;font:15px Arial,sans-serif;z-index:10;direction:rtl}}
#vbar a{{color:#9db4ff;text-decoration:none}} #vbar .t{{flex:1;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
#vbar button{{font:inherit;padding:4px 12px;border-radius:8px;border:1px solid #555;background:#2f2f36;color:#eee;cursor:pointer}}
.vwrap{{position:relative;overflow:hidden;margin:56px auto 0}}
.deck{{width:1920px;height:1080px;transform-origin:top left;position:absolute;top:0;left:0}}
.deck > section{{position:absolute;inset:0;width:1920px;height:1080px;box-sizing:border-box;overflow:hidden}}
.deck :is(h1,h2,h3,h4,h5,p,ul,ol,li,figure,blockquote,pre){{margin:0}} .deck ul,.deck ol{{padding-inline-start:1.2em}}
.deck aside{{display:none}}
body.grid .vwrap{{height:auto!important;width:auto!important;overflow:visible}} body.grid .deck{{position:static;transform:none!important;width:auto;height:auto;display:flex;flex-wrap:wrap;gap:16px;justify-content:center}}
body.grid .deck>section{{position:relative;zoom:.24}}
body.list .vwrap{{height:auto!important;width:auto!important;overflow:visible;margin-top:56px}} body.list .deck{{position:static;transform:none!important;width:auto;height:auto;display:flex;flex-direction:column;align-items:center;gap:10px;padding-bottom:16px}} body.list .deck>section{{position:relative;display:flex!important;zoom:var(--z,.2)}} body.list #prev,body.list #next,body.list #all{{display:none}} .deck{{will-change:transform}}
@media print{{#vbar{{display:none}} .vwrap{{margin:0;height:auto!important}} .deck{{transform:none!important;position:static}} .deck>section{{position:relative;display:flex!important;page-break-after:always;zoom:.5}}}}
</style><style>{css}</style></head>
<body>
<div id="vbar"><a href="{topic_href}">→ חזרה</a><span class="t">{esc(x['title'])}</span><button id="prev" title="הקודם">▶</button><span id="ctr"></span><button id="next" title="הבא">◀</button><button id="all">כל השקפים</button></div>
<div class="vwrap"><div class="deck">{''.join(secs)}</div></div>
<script>{VIEWER_JS}</script>
</body></html>
'''
  open(outp,"w").write(rewrite(doc,x["page"]))
DL_FALLBACK="const d=(await window.claude?.use?.('downloads'))||{save:async({filename,data})=>{const u=URL.createObjectURL(new Blob([data],{type:'application/zip'}));const a=document.createElement('a');a.href=u;a.download=filename;document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),4000);}};"
def conv_web(x):
  src=f"{IT}/{x['slug']}"
  od=f"{OUT}/{x['dir']}/{x['name']}"; os.makedirs(od,exist_ok=True)
  for p in glob.glob(f"{src}/**",recursive=True):
    if os.path.isfile(p):
      rp=os.path.relpath(p,src); dst=f"{od}/{rp}"; os.makedirs(os.path.dirname(dst),exist_ok=True)
      if p.endswith(".html"):
        t=open(p,errors="ignore").read()
        t=t.replace("const d=await window.claude?.use?.('downloads');if(!d)return;",DL_FALLBACK)
        t=rewrite(t,f"{x['dir']}/{x['name']}/{rp}")
        open(dst,"w").write(t)
      else: shutil.copy(p,dst)
  if not os.path.exists(f"{od}/index.html"):
    hs=[f for f in os.listdir(od) if f.endswith(".html")]
    if hs: shutil.copy(f"{od}/{hs[0]}",f"{od}/index.html")
fails=[]
for x in items:
  try:
    if x["type"]=="Docs": conv_doc(x)
    elif x["type"]=="Slides": conv_slides(x)
    elif x["type"] in("Web","Design"): conv_web(x)
    else: fails.append((x["title"],"type "+x["type"]))
  except Exception as e: fails.append((x["title"],repr(e)[:120]))
json.dump(items,open(f"{S}/built.json","w"),ensure_ascii=False,indent=0)
print("fails",len(fails)); [print(f) for f in fails[:30]]

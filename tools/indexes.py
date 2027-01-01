import json,os,html,collections,sys
sys.path.insert(0,"/home/user/scripts")
S="/home/user/stage"; OUT="/home/claude/teaching"
items=json.load(open(f"{S}/built.json"))
exec(open("/home/user/scripts/build.py").read().split("# ---------- assign paths")[0].split("items=json.load")[0])  # imports
AREAS={"foundations":("cs-foundations","מדמ\"ח יסודות (י–י\"א)","C#: מבוא, תנאים, לולאות, מחרוזות, מערכים, פעולות ומחלקות"),
 "cs12":("cs-12","מדמ\"ח י\"ב","מבני נתונים ו־OOP: רקורסיה, יעילות, תור, שרשרת חוליות, עצים ובגרות"),
 "web":("web","תכנות בסביבת האינטרנט","צד לקוח, צד שרת, מסד נתונים ופרויקט"),
 "data-science":("data-science","מבוא למדעי הנתונים ולמידת מכונה","pandas, EDA, KNN, מדדים, SVM, פרספטרון ותלקיט"),
 "math-371":("math-371","מתמטיקה 371","שאלון 35371: דפי עבודה, שאלות ותשובות"),
 "training":("training","השתלמויות וערכות הוראה","ערכה לכל השתלמות: סייבר, למידת מכונה, טלפונים חכמים, אפליקציות נתונים ועוד"),
 "misc":("misc","שונות","חומרים שלא שויכו לקורס")}
EXTRA={"data-science":'<p>מחברות Jupyter לכל בלוק נמצאות במאגר <a href="https://github.com/adielKapah/ds-course">ds-course</a>.</p>',
       "web":'<p>קבצי הקוד של היחידות נמצאים במאגר <a href="https://github.com/adielKapah/web">web</a>.</p>'}
ROLE_HE={"explain":"הסבר","worksheet":"דף עבודה","homework":"שיעורי בית","slides":"מצגת","live-code":"קוד חי","guide":"מדריך למורה","plan":"תכנון","solutions":"פתרונות","booklet":"חוברת","exam":"מבחן / בוחן","review":"חזרה","index":"אינדקס","doc":"מסמך"}
ORDER=["index","plan","explain","slides","live-code","worksheet","booklet","homework","review","exam","solutions","guide","doc"]
E=lambda s: html.escape(s,quote=True)
def pg(title,body,up,crumb):
  return f'''<!DOCTYPE html>
<html lang="he" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><link rel="stylesheet" href="{up}assets/style.css"></head>
<body><main><nav class="crumbs">{crumb}</nav>
{body}
<footer>נבנה ומתעדכן עם Claude.</footer></main></body></html>
'''
def li(x,frm):
  href=os.path.relpath(x["page"],os.path.dirname(frm))
  tag=ROLE_HE.get(x["role"],"")
  extra=""
  if x["type"]=="Docs":
    dl=os.path.relpath(f"{x['dir']}/{x['name']}.docx",os.path.dirname(frm))
    if os.path.exists(f"{OUT}/{x['dir']}/{x['name']}.docx"): extra=f' · <a href="{E(dl)}" download>Word</a>'
  return f'<li><a href="{E(href)}">{E(x["title"])}</a><span class="tag">{E(tag)}</span>{extra}</li>'
by=collections.defaultdict(lambda: collections.defaultdict(list))
for x in items:
  if x["area"] in AREAS: by[x["area"]][x["topic"]].append(x)
tnames={}
for x in items: tnames[(x["area"],x["topic"])]=x["topic_name"]
import re as _re
ISEC=json.load(open(f"{S}/index_sections.json"))
byid_all={x["id"]:x for x in items}
_L=_re.compile(r'<a href="https://claude\.ai/(?:code/)?artifact/(?:[^"]*-)?([A-Za-z0-9]{22})"([^>]*)>(.*?)</a>',_re.S)
def rew(htmlfrag,frm):
  def f(mm):
    t=byid_all.get(mm.group(1))
    if t: return f'<a href="{E(os.path.relpath(t["page"],os.path.dirname(frm)))}">{mm.group(3)}</a>'
    return mm.group(3)
  h=_L.sub(f,htmlfrag)
  return _re.sub(r'https://claude\.ai/(?:code/)?artifact/[^\s"<]*','',h)
for a in ISEC:
  for q in ISEC[a]["sections"]:
    by[a].setdefault(q["slug"],[])
    tnames[(a,q["slug"])]=q["title"]
# topic pages
for a,topics in by.items():
  ad,an,ades=AREAS[a]
  for t,xs in topics.items():
    frm=f"{ad}/{t}/index.html"
    if a in ISEC:
      mt=[q for q in ISEC[a]["sections"] if q["slug"]==t][0]
      body=f"<h1>{E(mt['title'])}</h1>"
      if mt["group"]=="oop": body+="<p><b>יחידה חמישית בחירה – OOP</b></p>"
      if mt["body"]: body+=f"<div class='idx'>{rew(mt['body'],frm)}</div>"
      ex=[x for x in xs if x.get("extra") or not mt["body"]]
      if ex: body+="<h2>חומרים נוספים</h2><ul class='files'>"+"".join(li(x,frm) for x in sorted(ex,key=lambda x:x["title"]))+"</ul>"
      os.makedirs(f"{OUT}/{ad}/{t}",exist_ok=True)
      open(f"{OUT}/{frm}","w").write(pg(mt["title"],body,"../../",f'<a href="../../index.html">דף הבית</a> › <a href="../index.html">{E(an)}</a>'))
      continue
    groups=collections.defaultdict(list)
    for x in xs: groups[(x.get("series") or "", tuple(x["lesson"]) if x["lesson"] else ())].append(x)
    smin={}
    for (ser,les) in groups:
      if les: smin[ser]=min(smin.get(ser,999),les[0])
    nser=len({k[0] for k in groups if k[1]})
    o=xs[0].get("order"); ttl=(f"{o}. " if o else "")+tnames[(a,t)]
    if xs[0].get("group")=="oop": ttl+=" (יחידה חמישית בחירה – OOP)"
    body=f"<h1>{E(ttl)}</h1><p>{len(xs)} חומרים. פתרונות ומדריכים למורה נמצאים בתיקיות solutions ו־teacher ליד השיעורים.</p>"
    cur=None
    for k in sorted(groups,key=lambda k:(len(k[1])==0, smin.get(k[0],999), k[0], k[1])):
      ser,les=k
      g=sorted(groups[k],key=lambda x:(ORDER.index(x["role"]) if x["role"] in ORDER else 99,x["title"]))
      if les and nser>1 and ser!=cur:
        body+=f"<h2>{E(ser or 'שיעורים')}</h2>"; cur=ser
      if not les:
        body+=f"<h2>חומרים נוספים</h2>"; hl="h2"; lab=None
      else:
        lab=("שיעורים "+"–".join(map(str,les)) if len(les)>1 else f"שיעור {les[0]}")
        if ser and ser.startswith("יחידה") and len(les)==1: lab="חומרי היחידה"
      if lab: body+=(f"<h3>{E(lab)}</h3>" if nser>1 else f"<h2>{E(lab)}</h2>")
      body+="<ul class='files'>"+"".join(li(x,frm) for x in g)+"</ul>"
    os.makedirs(f"{OUT}/{ad}/{t}",exist_ok=True)
    open(f"{OUT}/{frm}","w").write(pg(tnames[(a,t)],body,"../../",f'<a href="../../index.html">דף הבית</a> › <a href="../index.html">{E(an)}</a>'))
  # area page
  def card(t,xs):
    o=xs[0].get("order"); lab=(f"{o}. " if o else "")+tnames[(a,t)]
    return f'<a class="card" href="{t}/index.html"><b>{E(lab)}</b><span>{len(xs)} חומרים</span></a>'
  items_sorted=sorted(topics.items(),key=lambda kv:((kv[1][0].get("sort",500) if kv[1] else int(kv[0][:2]) if kv[0][:2].isdigit() else 500), kv[0]=="general", tnames[(a,kv[0])]))
  GH={"cs12":[("main","מבני נתונים"),("oop","יחידה חמישית בחירה – OOP"),("rest","בגרות, חזרה ותכנון")],"foundations":[("main","יחידות הלימוד לפי הסדר"),("rest","מבחנים, חזרה ותכנון")]}
  if a in ISEC:
    HEAD={"cs12":{"main":"מבני נתונים","oop":"יחידה חמישית בחירה – OOP","rest":"תכנון, בגרות וחזרה"},"foundations":{"main":"יחידות הלימוד","rest":"תכנון, חזרה ומבחנים"}}[a]
    secs="";prev=None;opened=False;k=0
    for t,xs in items_sorted:
      mt=[q for q in ISEC[a]["sections"] if q["slug"]==t][0]; g=mt["group"]
      if g!=prev:
        if opened: secs+="</div>"
        secs+=f"<h2>{E(HEAD[g])}</h2><div class='grid'>"; opened=True; prev=g
      lab=mt["title"]
      if a=="cs12" and g in("main","oop"): k+=1; lab=f"{k}. {lab}"
      secs+=f'<a class="card" href="{t}/index.html"><b>{E(lab)}</b><span>{str(len(xs))+" חומרים" if xs else "סקירה"}</span></a>'
    if opened: secs+="</div>"
  elif a in GH:
    secs=""
    for g,gl in GH[a]:
      cs="".join(card(t,xs) for t,xs in items_sorted if xs[0].get("group")==g)
      if cs: secs+=f"<h2>{E(gl)}</h2><div class='grid'>{cs}</div>"
  else:
    secs="<div class='grid'>"+"".join(card(t,xs) for t,xs in items_sorted)+"</div>"
  intro=""
  if a in ISEC:
    intro=rew(ISEC[a]["intro"],f"{ad}/index.html")
    intro=_re.sub(r"<p>[^<]*(?:האינדקס מתעדכן|מבקשים \"עדכן)[^<]*</p>","",intro)
  body=f"<h1>{E(an)}</h1><p>{E(ades)}</p>{EXTRA.get(a,'')}{secs}"+(f"<h2>על האינדקס</h2><div class='idx'>{intro}</div>" if intro.strip() else "")
  open(f"{OUT}/{ad}/index.html","w").write(pg(an,body,"../",'<a href="../index.html">דף הבית</a>'))
# home
order=["foundations","cs12","web","data-science","math-371","training","misc"]
cards="".join(f'<a class="card" href="{AREAS[a][0]}/index.html"><b>{E(AREAS[a][1])}</b><span>{E(AREAS[a][2])} · {sum(len(v) for v in by[a].values())} חומרים</span></a>' for a in order if a in by)
n=sum(1 for x in items if x["area"] in AREAS)
body=f'''<h1>חומרי הוראה</h1>
<p>מדעי המחשב, מדעי הנתונים ומתמטיקה: {n} חומרים. לכל שיעור יש הסבר, דף עבודה, שיעורי בית ומצגת, ולידם פתרונות ומדריך למורה. כל מסמך אפשר להוריד גם כקובץ Word.</p>
<div class="grid">{cards}</div>
<h2>מאגרים נוספים</h2><ul class="files"><li><a href="https://github.com/adielKapah/ds-course">ds-course</a><span class="tag">מחברות מדעי הנתונים</span></li><li><a href="https://github.com/adielKapah/web">web</a><span class="tag">קוד לתכנות באינטרנט</span></li></ul>'''
open(f"{OUT}/index.html","w").write(pg("חומרי הוראה",body,"","חומרי הוראה"))
print("ok",n)

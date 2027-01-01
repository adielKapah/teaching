# Reassign foundations/cs12 items to topics that mirror the original claude.ai index sections (H2), in index order.
import json,re,subprocess,html as H
S="/home/user/stage"
items=json.load(open(f"{S}/classified.json"))
m=json.load(open(f"{S}/manifest.json")); slug_of={x["id"]:x["slug"] for x in m}
byid={x["id"]:x for x in items}
INDEX={"foundations":"NJcq8Jqx4DeAG4aCKvTPUW","cs12":"FdqpPebi7xebymWak81mTZ"}
KW=[("OOP א","oop-a"),("OOP ב","oop-b"),("OOP ג","oop-c"),("לבדוק","to-sort"),("חזרה על מחלקות","classes-review"),("תקופת","bagrut-period"),("מצב","status"),("Math","math-random-char"),("while","while-loop"),("for","for-loop"),("תבניות","method-patterns"),("פעולות","methods"),("מחרוזות","strings"),("דו-ממדי","arrays-2d"),("דו־ממדי","arrays-2d"),("מערך","arrays"),("מחלקות","classes"),("תנאים","conditions"),("מבוא","intro"),("רקורסיה","recursion"),("יעילות","efficiency"),("תור","queue"),("שרשרת","linked-list"),("עצים","binary-trees"),("שלב 4","bagrut-review"),("תכנון","planning"),("כללי","grade-10-general"),("מבחנים","exams"),("חזרה","review")]
def kw(t):
  u=re.match(r"יחידה (\d+)",t)
  for k,v in KW:
    if k in t: return (f"unit-{int(u.group(1)):02d}-" if u else "")+v
  return "section"
def sections(area):
  sl=slug_of[INDEX[area]]
  h=subprocess.run(["pandoc","-f","docx","-t","html",f"{S}/items/{sl}/doc.docx"],capture_output=True,text=True).stdout
  parts=re.split(r'(<h2[^>]*>.*?</h2>)',h,flags=re.S)
  intro=parts[0]; secs=[]
  for i in range(1,len(parts),2):
    title=H.unescape(re.sub(r"\s+"," ",re.sub(r"<[^>]+>","",parts[i]))).strip()
    body=parts[i+1] if i+1<len(parts) else ""
    secs.append((title,body))
  return intro,secs
LINK=re.compile(r'https://claude\.ai/(?:code/)?artifact/(?:[^"\'\s<>)]*-)?([A-Za-z0-9]{22})')
out_secs={}
for area,iid in INDEX.items():
  intro,secs=sections(area)
  intro=re.sub(r"<h1[^>]*>.*?</h1>","",intro,flags=re.S)
  placed=set(); meta=[]
  for n,(title,body) in enumerate(secs,1):
    slug=f"{n:02d}-{kw(title)}"
    grp="main"
    if area=="cs12":
      grp="oop" if title.startswith("OOP") else ("rest" if re.search(r"תכנון|תקופת|חזרה$|^חזרה |לבדוק",title) and not title.startswith("חזרה על") else "main")
    else:
      grp="main" if title.startswith("יחידה") else "rest"
    for i in LINK.findall(body):
      x=byid.get(i)
      if x and x["area"]==area and i not in placed and i!=iid:
        placed.add(i); x["topic"]=slug; x["topic_name"]=title; x["order"]=n; x["sort"]=n; x["group"]=grp; x["series"]=None
    meta.append({"slug":slug,"title":title,"order":n,"group":grp,"body":body})
  # not linked from the index
  EXTRA_RULES=[(r"מערכים עם פעולות","arrays"),(r"^רקורסיה","recursion"),(r"שאלות חזרה למבחן|סיכום נושאים למבחן","review"),(r"Visual Studio|תוכנית לימודים|דף פקודות","planning")]
  for x in items:
    if x["area"]!=area or x["id"] in placed or x["id"]==iid: continue
    for pat,key in EXTRA_RULES:
      if re.search(pat,x["title"]):
        cand=[mt for mt in meta if mt["slug"].endswith("-"+key)]
        if cand:
          mt=cand[0]; x["topic"]=mt["slug"]; x["topic_name"]=mt["title"]; x["order"]=x["sort"]=mt["order"]; x["group"]=mt["group"]; x["series"]=None; x["extra"]=True; placed.add(x["id"])
        break
  rest=[x for x in items if x["area"]==area and x["id"] not in placed and x["id"]!=iid]
  for x in items:
    if x["id"]==iid: x["area"]="home"; x["archive_name"]=f"index-{area}"
  n=len(secs)+1; slug=f"{n:02d}-more"
  for x in rest:
    x["topic"]=slug; x["topic_name"]="חומרים נוספים"; x["order"]=n; x["sort"]=n; x["group"]="rest"; x["series"]=None
  if rest: meta.append({"slug":slug,"title":"חומרים נוספים","order":n,"group":"rest","body":None})
  out_secs[area]={"intro":intro,"sections":meta,"index_id":iid}
  print(area,len(secs),"sections; placed",len(placed),"; extra",len(rest),[x["title"][:40] for x in rest])
for x in items:
  if x["id"]=="NeGMz2fMhf4jcsAHdqY71Y": x["archive_name"]="home-page"
json.dump(items,open(f"{S}/classified.json","w"),ensure_ascii=False,indent=0)
json.dump(out_secs,open(f"{S}/index_sections.json","w"),ensure_ascii=False)

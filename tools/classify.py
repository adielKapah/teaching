import json,re,sys
S="/home/user/stage"
m=json.load(open(f"{S}/manifest.json"))
fm=json.load(open(f"{S}/folders_all.json"))
FOLD={"966848b5-914e-4911-84f0-ceed03fc188c":"training","c9b0edaa-c820-48c4-8a7b-49ae84270ecf":"cs12","52d0a059-a84c-4423-b3ae-497e161c2651":"foundations","e9d2169f-e3f2-48dd-a4eb-8ab4f354f53c":"data-science","fa1727d8-6195-4607-9d4c-f9a87484e55d":"foundations","782ce453-97fb-4ef3-b13c-4dae01a88541":"math-371","3892f44d-4133-4560-aa9a-4dca4ade5be7":"web"}
EXTRA_EXCL={"סיכום שיעור: מקום הדלקת נרות שבת – הלכות":"community"}
# kits under training/ (checked first, by title)
KITS=[
 ("ai-api-csharp","AI API ב־C#",r"AI API"),
 ("smartphones-maui","חלופת טלפונים חכמים (MAUI)",r"טלפונים חכמים|MAUI"),
 ("android-java","פיתוח אנדרואיד ב־Java",r"אנדרואיד"),
 ("cyber-os","הגנת סייבר ומערכות הפעלה",r"סייבר|מצגת יחידה \d+:|קרא ושפוט"),
 ("ml-deep-learning","למידת מכונה ולמידה עמוקה",r"למידת מכונה ולמידה עמוקה|בוחן סיום, יחידה|מחוון בוחן סיום|^דף עבודה, יחידה|^מדריך למורה, יחידה|^פתרונות, יחידה|^מבחן [אבג]:|Keras|מטלת ביצוע: מסווג|^עבודה: מיני פרויקט"),
 ("ai-unit5","נושאי ליבה בבינה מלאכותית (יחידה 5)",r"מבוא ווקטורים|מרחק ודמיון|מרכוז ופיזור|התפלגות נורמלית|יחסים בין משתנים|למידה לא מונחית|הערכת אשכולות|Nearest Centroid|KNN ומבט על|מדדי ביצוע וולידציה|נושאי ליבה בבינה|^עבודה [123]:|מחוון והערכה – עבודה|בחינה בעל-פה|בחינת דמה בעל-פה"),
 ("data-apps","אפליקציות משולבות נתונים",r"אפליקציות משולבות נתונים|^יחידה \d+: |^מטלה [123]: |פרויקט הגמר: מדריך"),
 ("oop-unit5","תכנות מונחה עצמים (יחידה 5)",r"תמ\"ע יחידה 5|תכנות מונחה עצמים ב־C#"),
 ("ds-pedagogy","פדגוגיה של מבני נתונים",r"^מבני נתונים י\"ב – (חומרים|מצגות)"),
 ("computational-models","מודלים חישוביים",r"מודלים חישוביים"),
 ("teacher-prep","הכנה להוראה",r"מסלול הכנה להוראת|מסלול לימוד עצמי למורה|איך מתחילים ללמד"),
]
AREA_RULES=[
 ("web",r"צד לקוח|צד שרת|^יחידה 3 – מסד נתונים|^יחידה 4 – פרויקט|תכנות בסביבת האינטרנט"),
 ("math-371",r"371|הסתברות"),
 ("cs12",r"סריקות|צבירה|גובה, מקסימום|בניית עץ|שרשראות|מצביעים|סיכום ובוחן|בדיקה עצמית|מסלולים וחיפוש|עצים|עץ בינארי|שרשרת|חוליה|חוליות|תור|Queue|רקורסיה|יעילות|גנריות|OOP|מבני נתונים|י\"ב|סימולציה|בגרויות|תחנות"),
 ("foundations",r"מערכ|תבניות למערכים|תנאי|switch|לולא|for|while|מחרוזות|string|String|מערך|פעולות|משתנים|899371|כיתה י|יחידה \d+ –|מבחן|Visual Studio|C#|מבוא|Math|מחלקות|תרגול"),
]
TOPICS={
 "foundations":[("intro","מבוא",r"מבוא|משתנים|Visual Studio|פקודות"),("conditions","תנאים",r"תנאי|switch"),("loops-for","לולאת for",r"for"),("loops-while","לולאת while",r"while"),("loops-for","לולאת for",r"לולא"),("math-random-char","Math, Random ו־char",r"Math|Random"),("strings","מחרוזות",r"מחרוז|string|String"),("arrays-methods","מערכים עם פעולות",r"מערכים עם פעולות"),("methods","פעולות",r"פעולות|פעולה|Top-Down"),("arrays-2d","מערך דו־ממדי",r"דו־ממדי|דו-ממדי"),("arrays","מערכים",r"מערך|מערכ"),("classes","מחלקות",r"מחלקות|מחלקה"),("exams","מבחנים, חזרה ובגרות",r"סימולציה|תחנות|בגרויות|מבחן|בוחן|חזרה|בגרות|תבניות|899371|סדנ|מעקב|שאלות"),("planning","תכנון הוראה",r"תוכנית|לוח|תכנון")],
 "cs12":[("oop-a","OOP א'",r"OOP א"),("oop-b","OOP ב'",r"OOP ב"),("oop-c","OOP ג'",r"OOP ג"),("classes-review","חזרה על מחלקות",r"חזרה על מחלקות"),("bagrut-period","תקופת בגרויות",r"תקופת בגרויות|בדיקה עצמית"),("trees2","עצים בינאריים",r"מסלולים וחיפוש|פרמטר שיורד|קיים ולכל|רקורסיביות|סריקות|צבירה|גובה, מקסימום|בניית עץ"),("recursion","רקורסיה",r"^רקורסיה|רקורסיה,|רקורסיה –|רקורסיה \(|לרקורסיה"),("efficiency","יעילות",r"יעילות"),("short-chain","שרשרת מקוצרת",r"שרשרת מקוצרת|לשרשרת המקוצרת"),("queue","תור",r"תור|Queue"),("linked-list","שרשרת חוליות",r"שרשראות|מצביעים|סיכום ובוחן|שרשרת|חוליה|חוליות|גנריות"),("binary-trees","עצים בינאריים",r"עצים|עץ"),("bagrut","בגרות, סימולציות ומבחנים",r"בגרות|סימולציה|מבחן|בוחן|תחנות|חזרה|חצי בחינה|תבניות|משבצות"),("labs","מעבדות וקוד חי",r"מעבדת|קוד חי"),("planning","תכנון הוראה",r"תוכנית|לוח|מפת")],
 "web":[("unit1-client","יחידה 1: צד לקוח",r"צד לקוח"),("unit2-server","יחידה 2: צד שרת",r"צד שרת"),("unit3-database","יחידה 3: מסד נתונים",r"מסד נתונים"),("unit4-project","יחידה 4: פרויקט",r"פרויקט"),("planning","תכנון הוראה",r"תוכנית")],
 "data-science":[],"math-371":[],
}
def lesson_of(t):
  for p in [r"שיעורים (\d+)\s*[–-]\s*(\d+)",r"שיעור (\d+)",r"יחידה (\d+)",r"בלוק (\d+)",r"פרק (\d+)"]:
    mm=re.search(p,t)
    if mm: return tuple(int(g) for g in mm.groups())
  return None
ROLE=[("guide","מדריך למורה",r"מדריך למורה|מדריך –|מדריך,"),("plan","תכנון",r"תוכנית|מפת הנושאים|לוח הוראה|תכנון שיעורים"),
 ("solutions","פתרונות",r"פתרונ|מחוון|תשובות|עם פתר"),("slides","מצגת",r"מצגת|מצגות"),("live-code","קוד חי",r"קוד חי|קובצי הרצה|^מעבדת"),
 ("homework","שיעורי בית",r"שיעורי בית"),("worksheet","דף עבודה",r"דף עבודה|דף תרגול|דפים לתלמיד|דף פתיחה|תרגול"),("booklet","חוברת",r"חוברת"),
 ("explain","הסבר",r"הסבר|סיכום"),("exam","מבחן",r"מבחן|בוחן|סימולציה"),("review","חזרה",r"חזרה"),("index","אינדקס",r"אינדקס|דף הבית")]
def role_of(t,typ):
  if typ=="Slides": return "slides"
  for r,_,p in ROLE:
    if re.search(p,t): 
      if r=="slides" and typ!="Slides": continue
      return r
  return "doc"
SUB={"guide":"teacher","plan":"teacher","solutions":"solutions"}
out=[];unm=[]
for x in m:
  if x["title"].startswith("סיכום שיעור: מקום הדלקת נרות"): x["exclude"]="community"
  if x["exclude"]: continue
  t=x["title"]; area=None; topic=None
  for slug,name,p in KITS:
    if re.search(p,t): area="training"; topic=(slug,name); break
  if not area:
    f=FOLD.get(fm.get(x["slug"]))
    if f and f!="training": area=f
    elif f=="training": area="training"; topic=("smartphones-maui","חלופת טלפונים חכמים (MAUI)")
  if not area:
    for a,p in AREA_RULES:
      if re.search(p,t): area=a; break
  if t=="דף הבית – כל החומרים": area="home"
  if not area: area="misc"; unm.append(t)
  if not topic:
    for slug,name,p in TOPICS.get(area,[]):
      if re.search(p,t): topic=(slug,name); break
  if not topic and area=="data-science":
    mm=re.search(r"בלוק (\d+)",t)
    if mm: topic=(f"block{int(mm.group(1)):02d}",f"בלוק {mm.group(1)}")
  if topic and topic[0]=="trees2": topic=("binary-trees","עצים בינאריים")
  if topic and topic[0]=="bagrut-period": topic=("bagrut","בגרות, סימולציות ומבחנים")
  if not topic: topic=("general","כללי")
  r=role_of(t,x["type"])
  x.update(area=area,topic=topic[0],topic_name=topic[1],lesson=lesson_of(t),role=r,sub=SUB.get(r,""))
  out.append(x)
ORDERMAP={
 "foundations":[("intro","מבוא"),("math-random-char","Math, Random ו־char"),("conditions","תנאים ו־bool"),("loops-for","לולאת for"),("loops-while","לולאת while"),("methods","פעולות ותבניות עם פעולות"),("strings","מחרוזות"),("arrays","מערך חד־ממדי"),("arrays-methods","מערכים עם פעולות"),("arrays-2d","מערך דו־ממדי"),("classes","מחלקות"),("exams","מבחנים, חזרה ובגרות"),("planning","תכנון הוראה"),("general","כללי")],
 "cs12":[("classes-review","חזרה על מחלקות"),("recursion","רקורסיה"),("efficiency","יעילות"),("queue","תור"),("linked-list","שרשרת חוליות"),("short-chain","שרשרת מקוצרת"),("binary-trees","עצים בינאריים"),("oop-a","OOP א': ירושה, בנאים ותכנון"),("oop-b","OOP ב': פולימורפיזם והסבות"),("oop-c","OOP ג': static, מופשטות ושאלות"),("bagrut","בגרות, סימולציות ותקופת בגרויות"),("labs","מעבדות וקוד חי"),("planning","תכנון הוראה"),("general","כללי")]}
GROUP={"cs12":{"oop-a":"oop","oop-b":"oop","oop-c":"oop","bagrut":"rest","labs":"rest","planning":"rest","general":"rest"},"foundations":{"exams":"rest","planning":"rest","general":"rest"}}
for x in out:
  om=ORDERMAP.get(x["area"])
  if om:
    keys=[k for k,_ in om]
    i=keys.index(x["topic"]) if x["topic"] in keys else len(keys)-1
    x["topic_name"]=om[i][1]; x["topic"]=f"{i+1:02d}-{om[i][0]}"; x["order"]=i+1
    x["group"]=GROUP.get(x["area"],{}).get(om[i][0],"main")
ROLEWORDS=re.compile(r"^(דף עבודה|דף תרגול|פתרונות|מדריך למורה|חוברת עבודה|מצגת|הסבר|שיעורי בית|דף פתיחה|פתרונות דף העבודה|מחוון|בוחן|מבחן)$")
def series_of(t):
  m=re.match(r"^(יחידה \d+ – [^:]+)",t)
  if m: return m.group(1).strip()
  m=re.match(r"^(.*?)[,]?\s*שיעור(?:ים)?\s+\d",t)
  if m:
    s=m.group(1).strip(" ,–-:")
    if not s or ROLEWORDS.match(s) or s.startswith("תקופת בגרויות"): return "" if not s.startswith("תקופת") else "תקופת בגרויות"
    return s
  return None
def norm_series(s,t,x):
  if s is None: return None
  if re.search(r"תקופת ה?בגרויות",t) or x["topic"].endswith("bagrut"): return "תקופת בגרויות"
  s=re.sub(r"^(דף עבודה|דף חזרה ובוחן|פתרונות ומחוון|פתרון ומחוון – בוחן|פתרון ומחוון|פתרונות|בוחן|דף חזרה)\s*[–-]\s*","",s)
  s=re.sub(r"^קוד חי ל־?","",s); s=re.sub(r"^בוחן\s+","",s)
  s={"שרשרת המקוצרת":"שרשרת מקוצרת"}.get(s,s)
  if s=="" : return x["topic_name"]
  return s
for x in out:
  x["series"]=norm_series(series_of(x["title"]),x["title"],x) if x["lesson"] else None
for x in out:
  mm=re.match(r"(?:block|unit)(\d+)",x["topic"])
  x["sort"]=x.get("order") or (int(mm.group(1)) if mm else (900 if x["topic"] in("general","planning") else 500))
json.dump(out,open(f"{S}/classified.json","w"),ensure_ascii=False,indent=0)
json.dump(m,open(f"{S}/manifest.json","w"),ensure_ascii=False,indent=0)
import collections
c=collections.Counter((x["area"],x["topic"]) for x in out)
for k,v in sorted(c.items()): print(v,k)
print("UNMATCHED",unm)

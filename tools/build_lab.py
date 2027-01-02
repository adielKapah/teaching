#!/usr/bin/env python3
"""אוסף את כל הקוד החי שבאתר לתוך מעבדת מבני הנתונים.

הרצה משורש המאגר:   python3 -I tools/build_lab.py
מקור הקוד: כפתורי "הורדת הפרויקט" (data-z) בדפי live-code. אחרי שמוסיפים או משנים דף קוד חי, מריצים שוב.
הסקריפט גם בונה את המעבדה לתלמידים (lab/index.html): אותו דף, בלי השיעורים ובלי כלי המורה.
השיעורים שפתוחים לתלמידים נמצאים ב-lab/lessons.json. המורה מעדכן אותו מתוך המעבדה, והסקריפט רק מרענן בו קוד שהשתנה.
הלשונית נקבעת לפי MAP. דף חדש שלא מופיע ב-MAP נכנס ללשונית בשם כותרת הדף.
"""
import base64, glob, gzip, html, io, json, os, re, sys, zipfile

LAB = 'cs-12/01-planning/data-structures-lab/index.html'
STUDENTS, OPEN = 'lab/index.html', 'lab/lessons.json'
OOP = 'מחלקות ועצמים (OOP)'
MAP = [  # תחילת הנתיב של הדף, לשונית, או לשונית/תת־לשונית. הסדר כאן הוא הסדר בתפריט
    ('cs-foundations/04-', 'מבוא: משתנים, קלט ופלט'),
    ('cs-foundations/05-', 'Math, Random ותווים'),
    ('cs-foundations/07-', None),  # for ו-while באותו דף
    ('cs-foundations/08-', None),
    ('cs-foundations/09-', 'פעולות'),
    ('cs-foundations/11-', 'מחרוזות'),
    ('cs-foundations/12-unit-09-arrays/live-code-2/', 'מערך'),
    ('cs-foundations/12-unit-09-arrays/lesson-04-08-live-code/', 'מערך'),
    ('cs-foundations/12-unit-09-arrays/live-code/', 'מערך/מערכים עם פעולות'),
    ('cs-12/02-', 'חזרה על מחלקות'),
    ('cs-12/08-', OOP + "/OOP א': ירושה והכלה"),
    ('cs-12/09-', OOP + "/OOP ב': פולימורפיזם"),
    ('cs-12/10-', OOP + "/OOP ג': static, מופשטות וממשקים"),
    ('cs-12/03-', 'רקורסיה'),
    ('cs-12/04-', 'יעילות'),
    ('cs-12/06-linked-list/lesson-01-04-live-code/', 'רשימה מקושרת/שרשרת חוליות: יסודות'),
    ('cs-12/06-linked-list/lesson-01-04-live-code-2/', 'רשימה מקושרת/שרשרת מקוצרת'),
    ('cs-12/05-', 'תור'),
    ('cs-12/07-', 'עץ בינארי'),
    ('cs-foundations/15-bagrut-review/live-code-5/', 'חזרה לבגרות/סדנת מעקב'),
    ('cs-foundations/15-bagrut-review/live-code-4/', 'חזרה לבגרות/סדנת מערך, מחרוזות ומחלקות'),
    ('cs-foundations/15-bagrut-review/live-code-2/', 'חזרה לבגרות/תחנות חיזוק'),
    ('cs-foundations/15-bagrut-review/live-code/', 'חזרה לבגרות/פתרונות בגרויות'),
]
BUILTIN = re.compile(r'^(Node|BinNode|Queue|Stack)\.cs$')  # המעבדה מכירה אותן לבד
text = lambda s: html.unescape(re.sub(r'<[^>]+>', '', s)).strip()
norm = lambda s: s.lstrip('\ufeff').replace('\r\n', '\n').strip() + '\n'


def lessons(root):
    pages = [p.replace(os.sep, '/') for p in glob.glob('**/*live-code*/index.html', root_dir=root, recursive=True)]
    rank = lambda p: next((i for i, (k, _) in enumerate(MAP) if p.startswith(k)), 999)
    out, seen = [], set()
    for p in sorted(pages, key=lambda p: (rank(p), p)):
        s = open(os.path.join(root, p), encoding='utf-8').read()
        title = text((re.search(r'<title>(.*?)</title>', s, re.S) or ['', p])[1])
        topic = MAP[rank(p)][1] if rank(p) < 999 else title
        head, code, item = '', None, []
        for m in re.finditer(r'<h[1-4]\b[^>]*>(.*?)</h[1-4]>|data-z="([^"]+)"|<code\b[^>]*>(.*?)</code>', s, re.S):
            if m[1] is not None: head = text(m[1])
            elif m[2]:
                z = zipfile.ZipFile(io.BytesIO(base64.b64decode(m[2])))
                fs = {n.split('/')[-1]: norm(z.read(n).decode('utf-8')) for n in z.namelist() if n.endswith('.cs')}
                name = z.namelist()[0].split('/')[0]
                fs = {k: v for k, v in fs.items() if not BUILTIN.match(k)}
                rest = sorted(k for k in fs if k != 'Program.cs')
                code = '\n'.join(f'// ===== {k} =====\n{fs[k]}' for k in rest + ['Program.cs']) if rest else fs['Program.cs']
                item.append((name, head, code))
            elif m[3].count('\n') > 15 and 'data-z="' not in s:  # דף בלי פרויקט להורדה
                item.append((re.sub(r'\W+', '-', p.split('/')[-3] + '-' + str(len(item) + 1)), head, norm(html.unescape(re.sub(r'<[^>]+>', '', m[3])))))
        for name, h, c in item:
            t = topic or ('לולאת while' if re.match(r'(לולאת )?while', h) else 'לולאת for')
            n = re.sub(r'^.*?(?=(שיעור|תחנה) \d+:)', '', h)
            if name in seen: sys.exit(f'שם פרויקט כפול: {name} ({p})')
            seen.add(name); out.append([n, c, name, t])
    return out


def one(pattern, new, s, n=1):
    out, k = re.subn(pattern, lambda m: new, s, flags=re.S)
    if k < 1 or n and k != n: sys.exit(f'המעבדה לתלמידים: לא נמצא {pattern[:50]}')
    return out


def students(s):
    """הדף של המורה, בלי השיעורים, הדוגמאות וכלי המורה."""
    s = one(r'<html lang="he" dir="rtl">', '<html lang="he" dir="rtl" data-students>', s)
    s = one(r'<title>מעבדת[^<]*</title>', '<title>מעבדת מבני נתונים לתלמידים</title>', s)
    s = one(r'<!--teacher-->.*?<!--/teacher-->', '', s, 0)
    s = one(r'(?<=<script type="text/plain" id="pack">)[^<]*(?=</script>)', '', s)
    s = one(r'\nconst EX = \[\n.*?\n\];\nEX\.unshift\(.*?`\]\);\n', '\nconst EX = [];\n', s)
    s = one(r'\nEX\.push\([^\n]*', '', s)
    for k in ('LIB', 'OOP', 'MAT'): s = one(rf'\nconst {k} = \[[^\n]*', f'\nconst {k} = [];', s)
    return s.replace('../../../', '../')


def main():
    L = lessons('.')
    pack = base64.b64encode(gzip.compress(json.dumps(L, ensure_ascii=False).encode(), 9, mtime=0)).decode()
    s = open(LAB, encoding='utf-8').read()
    new, k = re.subn(r'(<script type="text/plain" id="pack">)[^<]*(</script>)', lambda m: m[1] + pack + m[2], s)
    if k != 1: sys.exit('לא נמצא המקום לשיעורים בקובץ המעבדה')
    if new != s: open(LAB, 'w', encoding='utf-8').write(new)
    os.makedirs('lab', exist_ok=True)
    page = students(new)
    open(STUDENTS, 'w', encoding='utf-8').write(page)
    d = json.load(open(OPEN, encoding='utf-8')) if os.path.exists(OPEN) else {'lessons': [], 'menu': {}}
    code = {'P' + x[2]: x[1] for x in L}
    for x in d['lessons']: x[2] = code.get(x[0], x[2])
    open(OPEN, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1) + '\n')
    print(f'{len(d["lessons"])} שיעורים פתוחים לתלמידים')
    print(f'{len(L)} שיעורים, {len(pack) // 1024}KB', '' if new != s else '(בלי שינוי)')


if __name__ == '__main__': main()

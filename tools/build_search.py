"""Builds search-index.json for the site search (search box on the home page).
Run from the repo root after adding, renaming or removing material:
    python3 -I tools/build_search.py
"""
import os, re, json, html
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = {'.git', 'assets', 'tools', 'archive', 'misc'}
SKIP_FILES = {'offline.html', 'index.html'}
entries = []
def _title(path):
    try:
        s = open(path, encoding='utf-8', errors='ignore').read(4000)
        m = re.search(r'<title>(.*?)</title>', s, re.S)
        return html.unescape(re.sub(r'\s+', ' ', m.group(1))).strip() if m else ''
    except OSError:
        return ''
def dir_trail(rel):
    parts = rel.split('/')[:-1]
    out = []
    for i in range(1, min(len(parts), 2) + 1):
        tt = _title(os.path.join(ROOT, *parts[:i], 'index.html'))
        if tt: out.append(tt)
    return out
for dp, dn, fn in os.walk(ROOT):
    rel_dir = os.path.relpath(dp, ROOT)
    top = rel_dir.split(os.sep)[0]
    dn[:] = sorted(d for d in dn if d not in SKIP_DIRS and not d.startswith('.') and not d.endswith('-img') and d != 'media')
    if rel_dir == '.':
        continue
    for f in sorted(fn):
        if not f.endswith('.html'):
            continue
        rel = os.path.join(rel_dir, f).replace(os.sep, '/')
        if f == 'index.html' and not rel.endswith('live-code/index.html') and rel.count('/') > 2:
            continue
        t = open(os.path.join(dp, f), encoding='utf-8', errors='ignore').read(20000)
        m = re.search(r'<title>(.*?)</title>', t, re.S)
        title = html.unescape(re.sub(r'\s+', ' ', m.group(1))).strip() if m else f
        crumbs = re.search(r'<nav class="crumbs">(.*?)</nav>', t, re.S)
        trail = []
        if crumbs:
            trail = [html.unescape(re.sub(r'<[^>]+>', '', x)).strip() for x in re.findall(r'<a[^>]*>(.*?)</a>', crumbs.group(1), re.S)]
            trail = [x for x in trail if x and x != 'דף הבית']
        if not trail:
            trail = dir_trail(rel)
        kind = ''
        if '/solutions/' in rel: kind = 'פתרונות'
        elif '/teacher/' in rel: kind = 'למורה'
        elif 'live-code' in rel: kind = 'קוד חי'
        elif rel.endswith('-slides.html') or '/slides' in rel: kind = 'מצגת'
        elif 'class="lock"' in t and 'Google Drive' in t and len(t) < 6000: kind = 'מבחן ב-Drive'
        entries.append({'t': title, 'p': rel, 'c': ' › '.join(trail), 'k': kind})
json.dump(entries, open(os.path.join(ROOT, 'search-index.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(len(entries), 'pages in search-index.json')

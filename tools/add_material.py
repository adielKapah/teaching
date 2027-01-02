#!/usr/bin/env python3
"""Add one new material to the site.

  python3 -I tools/add_material.py doc    <file.docx>  <dest-without-extension> "<title>"
  python3 -I tools/add_material.py slides <deck-dir>   <dest-without-extension> "<title>"

dest is relative to the repo root, for example cs-12/05-queue/lesson-05-worksheet
or cs-12/05-queue/solutions/lesson-05-solutions.

doc:    writes <dest>.html (Word converted, code kept as code blocks) and copies <dest>.docx.
slides: <deck-dir> holds slides/*.html (one <section> of 1920x1080 per file, sorted by name)
        and optionally deck.css; writes <dest>.html with the arrows / all-slides / print viewer.

Every page gets the breadcrumbs, the shared style and the install-as-app (PWA) lines.
The topic's index.html is NOT changed: add the link in the right lesson row by hand.
"""
import html, os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(ROOT, "tools")
esc = lambda s: html.escape(s, quote=True)


def h1_of(index_path):
    try:
        m = re.search(r"<h1[^>]*>(.*?)</h1>", open(index_path, encoding="utf-8").read(), re.S)
        return html.unescape(re.sub(r"<[^>]+>", "", m.group(1))).strip() if m else None
    except OSError:
        return None


def head_and_crumbs(dest):
    depth = dest.count("/")
    up = "../" * depth
    parts = [f'<a href="{up}index.html">דף הבית</a>']
    segs = dest.split("/")[:-1]
    for k in range(1, len(segs) + 1):
        d = "/".join(segs[:k])
        if segs[k - 1] in ("solutions", "teacher"):
            continue
        t = h1_of(os.path.join(ROOT, d, "index.html"))
        if t:
            parts.append(f'<a href="{up}{d}/index.html">{esc(t)}</a>')
    pwa = (f'<link rel="manifest" href="{up}manifest.webmanifest"><meta name="theme-color" content="#2f5bd3">'
           f'<link rel="apple-touch-icon" href="{up}assets/icons/apple-touch-icon.png">'
           f'<meta name="apple-mobile-web-app-capable" content="yes">'
           f'<script>if("serviceWorker" in navigator)navigator.serviceWorker.register("{up}sw.js").catch(()=>{{}});</script>')
    topic = f"{up}{'/'.join(s for s in segs if s not in ('solutions', 'teacher'))}/index.html" if segs else f"{up}index.html"
    return up, " › ".join(parts), pwa, topic


def do_doc(src, dest, title):
    up, crumb, pwa, _ = head_and_crumbs(dest)
    with tempfile.TemporaryDirectory() as td:
        tmp = os.path.join(td, "nb.docx")
        subprocess.run([sys.executable, "-I", os.path.join(TOOLS, "nbsp.py"), src, tmp], check=True)
        r = subprocess.run(["pandoc", "-f", "docx+styles", "-t", "html", "--no-highlight",
                            "--lua-filter", os.path.join(TOOLS, "code.lua"),
                            "--extract-media", td, tmp],
                           capture_output=True, text=True, check=True)
        name = os.path.basename(dest)
        out = os.path.join(ROOT, dest + ".html")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        # pictures go to <name>-img next to the page, so pages in one folder never share file names
        media, img_dir = os.path.join(td, "media"), os.path.join(ROOT, dest + "-img")
        shutil.rmtree(img_dir, ignore_errors=True)
        if os.path.isdir(media):
            shutil.copytree(media, img_dir)
        frag = r.stdout.replace(f'src="{media}/', f'src="{name}-img/')
    shutil.copy(src, os.path.join(ROOT, dest + ".docx"))
    body = f'<p class="dl">⬇ <a href="{name}.docx" download>הורדה כקובץ Word</a></p>' + frag
    if not frag.lstrip().startswith("<h1"):
        body = f"<h1>{esc(title)}</h1>" + body
    open(out, "w", encoding="utf-8").write(f'''<!DOCTYPE html>
<html lang="he" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><link rel="stylesheet" href="{up}assets/style.css">{pwa}</head>
<body><main>
<nav class="crumbs">{crumb}</nav>
{body}
</main></body></html>
''')
    return out


def do_slides(deck, dest, title):
    sys.path.insert(0, TOOLS)
    up, crumb, pwa, topic = head_and_crumbs(dest)
    css_p = os.path.join(deck, "deck.css")
    css = open(css_p, encoding="utf-8").read() if os.path.exists(css_p) else ""
    sd = os.path.join(deck, "slides")
    secs = [open(os.path.join(sd, f), encoding="utf-8").read() for f in sorted(os.listdir(sd)) if f.endswith(".html")]
    viewer = open(os.path.join(TOOLS, "build.py"), encoding="utf-8").read()
    js = re.search(r"VIEWER_JS=r'''(.*?)'''", viewer, re.S).group(1)
    style = re.search(r"<style>\n(html,body.*?)</style>", viewer, re.S).group(1).replace("{{", "{").replace("}}", "}")
    out = os.path.join(ROOT, dest + ".html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write(f'''<!DOCTYPE html>
<html lang="he" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>{pwa}
<style>
{style}</style><style>{css}</style></head>
<body>
<div id="vbar"><a href="{topic}">→ חזרה</a><span class="t">{esc(title)}</span><button id="prev" title="הקודם">▶</button><span id="ctr"></span><button id="next" title="הבא">◀</button><button id="all">כל השקפים</button></div>
<div class="vwrap"><div class="deck">{''.join(secs)}</div></div>
<script>{js}</script>
</body></html>
''')
    return out


if __name__ == "__main__":
    if len(sys.argv) != 5 or sys.argv[1] not in ("doc", "slides"):
        sys.exit(__doc__)
    kind, src, dest, title = sys.argv[1:]
    dest = dest.strip("/").removesuffix(".html")
    print((do_doc if kind == "doc" else do_slides)(src, dest, title))

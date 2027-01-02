#!/usr/bin/env python3
"""Make one ready-to-print PDF (A4, black on white, page numbers) from pages of the site.

  python3 -I tools/make_pdf.py <out.pdf> <page.html> [<page.html> ...] [--two-up]

Pages are printed in the order given; each one starts on a new sheet side and has its own page numbers.
--two-up puts two pages on each side of the paper, for half the paper.
Needs google-chrome (or chromium) and pypdf. Nothing is read into the chat, so it costs almost no tokens.
"""
import os, re, shutil, subprocess, sys, tempfile
from pypdf import PdfReader, PdfWriter, PageObject, Transformation

CSS = """<style>
@page{size:A4;margin:13mm 14mm 15mm;@bottom-center{content:counter(page);font-size:9pt}}
html,body,main{background:#fff!important;color:#000!important;max-width:none!important;margin:0!important;padding:0!important;box-shadow:none!important}
body{font-size:11pt!important;line-height:1.45!important}
.crumbs,.dl,.plans,nav,button{display:none!important}
pre,code{background:#fff!important;color:#000!important}
pre{border:1px solid #999!important;white-space:pre-wrap!important;font-size:9.5pt!important}
pre,tr,img{break-inside:avoid} h1,h2,h3,h4{break-after:avoid;color:#000!important} img{max-width:100%}
a{color:#000!important;text-decoration:none!important}
</style></head>"""


def main():
    two = "--two-up" in sys.argv
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) < 2:
        sys.exit(__doc__)
    chrome = next((c for c in map(shutil.which, ("google-chrome", "chromium", "chromium-browser")) if c), None)
    if not chrome:
        sys.exit("Chrome was not found")
    out, pages, w = args[0], args[1:], PdfWriter()
    for p in pages:
        t = open(p, encoding="utf-8").read()
        t = re.sub(r"<script.*?</script>", "", t, flags=re.S).replace("</head>", CSS, 1)
        tmp = os.path.join(os.path.dirname(os.path.abspath(p)), ".print-tmp.html")  # beside the page, so pictures load
        with tempfile.TemporaryDirectory() as td:
            pdf = os.path.join(td, "p.pdf")
            try:
                open(tmp, "w", encoding="utf-8").write(t)
                subprocess.run([chrome, "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                                f"--user-data-dir={td}/c", f"--print-to-pdf={pdf}", "file://" + tmp],
                               check=True, capture_output=True, timeout=180)
            finally:
                if os.path.exists(tmp):
                    os.remove(tmp)
            sheets = PdfReader(pdf).pages
            if not two:
                for s in sheets:
                    w.add_page(s)
            else:
                W, H = 841.89, 595.28
                for i in range(0, len(sheets), 2):
                    big = PageObject.create_blank_page(width=W, height=H)
                    for j, s in enumerate(sheets[i:i + 2]):  # right to left: the first page goes on the right
                        k = H / float(s.mediabox.height)
                        sw = float(s.mediabox.width) * k
                        big.merge_transformed_page(s, Transformation().scale(k).translate((W / 2 if j == 0 else 0) + (W / 2 - sw) / 2, 0))
                    w.add_page(big)
    w.compress_identical_objects()
    w.write(out)
    print(out, len(w.pages), "pages", os.path.getsize(out) // 1024, "KB")


main()

#!/usr/bin/env python3
"""Build the site, then render the free migration checklist PDF and the OG image with Playwright + system Chrome.
Output: ../dist/downloads/books-migration-checklist.pdf, ../dist/og/og-default.png."""
import os, tempfile, html as H
import build
from content import *

DIST = os.path.abspath(build.DIST); TMP = tempfile.mkdtemp(prefix="bcc-")
e = H.escape
CSS = """@page{size:Letter;margin:0.6in 0.6in 0.7in}body{font-family:system-ui,-apple-system,'Segoe UI',Roboto,sans-serif;color:#18231e;font-size:10.5pt;line-height:1.42}
h1{font-size:19pt;color:#1f3a34;margin:0 0 4px}h2{font-size:12.5pt;color:#1f3a34;margin:14px 0 4px;border-bottom:1.5px solid #1f6f5c;padding-bottom:2px}
h3{font-size:11pt;margin:10px 0 2px}.sub{color:#55625b;margin:0 0 8px}.note{background:#eaf3ef;border-left:4px solid #1f6f5c;padding:6px 10px;font-size:9pt}
ul{margin:4px 0;padding-left:16px}li{margin:3px 0}.src{color:#55625b;font-size:8pt;word-break:break-all;display:block}
.box{padding-left:0}.box li{list-style:none;margin:5px 0}.box li::before{content:'\\2610';margin-right:8px;color:#1f6f5c;font-size:12pt}
.vendor{break-inside:avoid-page}.foot{margin-top:12px;font-size:8pt;color:#55625b}"""

def checklist_pdf_html():
    def box(lst): return '<ul class="box">' + "".join(f"<li>{e(t)}</li>" for t in lst) + "</ul>"
    def fl(lst): return "<ul>" + "".join(f"<li>{e(t)}<span class='src'>{e(SRC[ids[0]][0])}, {e(SRC[ids[0]][2])}: {e(SRC[ids[0]][1])}</span></li>" for t, ids in lst) + "</ul>"
    vendors = "".join(f'<div class="vendor"><h3>{e(g["short"])}</h3>{fl(g["facts"])}</div>' for g in build.MIGS.values())
    return f"""<h1>QuickBooks exit checklist</h1>
<p class="sub">Before, during and after a move off QuickBooks, with each vendor's official steps &middot; checked {CHECKED_TXT}</p>
<p class="note"><strong>Not accounting or tax advice.</strong> Confirm every step with the vendor and your accountant. The general checklist is our own practical list; the vendor steps summarize each vendor's official page, linked under each item.</p>
<h2>Before you switch</h2>{box(CHECK_BEFORE)}
<h2>During the move</h2>{box(CHECK_DURING)}
<h2>After the move</h2>{box(CHECK_AFTER)}
<h2>What each vendor says</h2>{vendors}
<p>Compare yearly prices with sources: {e(build.BASE)}/ &middot; All prices: {e(build.BASE)}/prices/</p>
<p class="foot">Free from {build.SITE} ({e(build.BASE)}), run by {OPERATOR}, {EMAIL}. &copy; {OPERATOR}; free to print and share unchanged. {e(TRADEMARKS)}</p>"""

def main():
    from playwright.sync_api import sync_playwright
    os.makedirs(os.path.join(DIST, "og"), exist_ok=True); os.makedirs(os.path.join(DIST, "downloads"), exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        f = os.path.join(TMP, "checklist.html")
        open(f, "w", encoding="utf-8").write(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>QuickBooks exit checklist</title><style>{CSS}</style></head><body>{checklist_pdf_html()}</body></html>')
        pg = b.new_page(); pg.goto("file://" + f); pg.emulate_media(media="print")
        pg.pdf(path=os.path.join(DIST, "downloads", "books-migration-checklist.pdf"), format="Letter", print_background=True, prefer_css_page_size=True); pg.close()
        f = os.path.join(TMP, "og.html")
        open(f, "w").write("""<!doctype html><html><head><meta charset="utf-8"><style>html,body{margin:0;width:1200px;height:630px}body{background:#1f3a34;display:flex;align-items:center;justify-content:center;font-family:system-ui,sans-serif}
.c{width:1120px;height:550px;background:#f6f8f6;border-radius:28px;border:10px solid #f2c14e;box-sizing:border-box;padding:56px;display:flex;flex-direction:column;justify-content:center}
.k{color:#1f6f5c;font-size:30px;margin:0 0 18px;font-weight:600}.t{font-size:62px;color:#1f3a34;font-weight:800;margin:0 0 20px;line-height:1.1}.s{font-size:30px;color:#18231e;margin:0 0 28px}.g{color:#55625b;font-size:24px;letter-spacing:2px}</style></head>
<body><div class="c"><p class="k">official US list prices &middot; every figure sourced</p><p class="t">QuickBooks went up. What would Xero, Zoho Books or Wave cost you?</p><p class="s">Free yearly cost calculator + migration checklists</p><p class="g">BOOKS COST CALCULATOR &middot; FREE &middot; RUNS IN YOUR BROWSER</p></div></body></html>""")
        pg = b.new_page(viewport={"width": 1200, "height": 630}); pg.goto("file://" + f); pg.screenshot(path=os.path.join(DIST, "og", "og-default.png")); pg.close()
        b.close()
    print("pdf + og ok:", sorted(os.listdir(os.path.join(DIST, "downloads"))))

if __name__ == "__main__":
    build.main(); main()

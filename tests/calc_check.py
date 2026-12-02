#!/usr/bin/env python3
"""Headless Chrome check of the calculator: window.BCC_compute must equal src/calc.py for many scenarios; the server-rendered
default table must equal what the JS renders; UI interactions update the table to the Python result; no console errors;
no requests to other hosts; no cookies or storage written.
Usage: python3 tests/calc_check.py [base_url]  (default http://127.0.0.1:8798)"""
import itertools, json, os, sys
from urllib.parse import urlparse
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import calc as C
from playwright.sync_api import sync_playwright

BASE = (sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8798").rstrip("/")
host = urlparse(BASE).netloc
fails = []

def scenarios():
    out = []
    for plan, users, pay, billing in itertools.product(["simple-start", "essentials", "plus", "advanced"], [1, 3, 7, 30], [False, True], ["monthly", "annual"]):
        out.append(dict(C.DEFAULTS, qboPlan=plan, users=users, payroll=pay, employees=4, contractors=2, billing=billing, billpay=True, inventory=True))
    out += [dict(C.DEFAULTS, current="qbd", qbdAnnual="1,349.99", users=4, payroll=True, employees=3),
            dict(C.DEFAULTS, current="qbd", qbdAnnual="", users=2),
            dict(C.DEFAULTS, qboOverride="$115.50", qboPayroll="wf-elite", qboPayrollExtra="12.5", payroll=True, employees=10, zohoPayroll="zp-professional", billing="annual"),
            dict(C.DEFAULTS, qboOverride="abc", users="2.7", employees="-3", payroll=True),
            dict(C.DEFAULTS, xeroPlan="early", zohoPlan="free", wavePlan="starter", users=3),
            dict(C.DEFAULTS, today="2026-12-15"), dict(C.DEFAULTS, today="2026-11-30")]
    return out

def norm(x): return json.loads(json.dumps(x))

with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    ctx = b.new_context(); pg = ctx.new_page()
    errs, foreign = [], []
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda ex: errs.append(str(ex)))
    pg.on("request", lambda r: foreign.append(r.url) if urlparse(r.url).netloc != host else None)
    def table(): return pg.eval_on_selector_all("#c-rows tr", "rs => rs.map(r => Array.from(r.children).map(c => c.textContent))")
    def notes(): return pg.eval_on_selector_all("#c-notes li", "ls => ls.map(l => l.textContent)")

    for path in ("/", "/compare/quickbooks-online-vs-xero/", "/compare/quickbooks-online-vs-zoho-books/", "/compare/quickbooks-online-vs-wave/"):
        pg.goto(BASE + path, wait_until="domcontentloaded")
        server = table()
        pg.wait_for_selector("[data-calc][data-ready='1']")
        if table() != server: fails.append(f"server-rendered table differs from JS render on {path}: {server} vs {table()}")
    pg.goto(BASE + "/"); pg.wait_for_selector("[data-calc][data-ready='1']")
    n = 0
    for s in scenarios():
        js = pg.evaluate("s => window.BCC_compute(s)", s)
        if norm(js) != norm(C.compute(s)):
            fails.append(f"JS != Python for {s}: {js} vs {C.compute(s)}"); break
        n += 1
    for v in (0, 5, 1234.5, -20.004, 99999.999, 0.005):
        if pg.evaluate("v => window.BCC_money(v)", v) != C.money(v): fails.append(f"money({v}) differs")

    # UI flow: Essentials, 6 users, Bill Pay, payroll with 8 employees, yearly billing, then Desktop
    pg.select_option("#c-qboplan", "essentials"); pg.fill("#c-users", "6"); pg.check("#c-billpay"); pg.check("#c-payroll")
    pg.fill("#c-emp", "8"); pg.fill("#c-con", "1"); pg.select_option("#c-qbopay", "wf-premium"); pg.select_option("#c-billing", "annual")
    today = pg.evaluate("(() => { const d = new Date(); return d.getFullYear() + '-' + String(d.getMonth()+1).padStart(2,'0') + '-' + String(d.getDate()).padStart(2,'0'); })()")
    s = dict(C.DEFAULTS, qboPlan="essentials", users="6", billpay=True, payroll=True, employees="8", contractors="1", qboPayroll="wf-premium", billing="annual", today=today)
    rows = C.compute(s)
    want = [[r["name"], r["plan"], C.money(r["base"]), C.money(r["users"] + r["addons"]), C.money(r["payroll"]), C.money(r["total"]),
             "\u2014" if r["diff"] is None else (C.money(-r["diff"]) + " less" if r["diff"] <= 0 else C.money(r["diff"]) + " more")] for r in rows]
    if table() != want: fails.append(f"UI table != Python: {table()} vs {want}")
    if not any("Essentials includes 3 user(s); you entered 6." in x for x in notes()): fails.append("missing users-over-plan note")
    if pg.is_hidden("#c-emp"): fails.append("payroll fields hidden after enabling payroll")
    pg.select_option("#c-current", "qbd")
    if not pg.is_hidden("#c-qboplan") or pg.is_hidden("#c-qbd"): fails.append("Desktop toggle didn't switch fields")
    if "Enter your QuickBooks Desktop renewal" not in pg.text_content("#c-summary"): fails.append("Desktop prompt missing")
    pg.fill("#c-qbd", "1500")
    if pg.text_content("#c-rows tr[data-vendor='qbd'] td.tot") != "$1,500": fails.append("Desktop renewal not used")
    if pg.evaluate("document.cookie") != "": fails.append("cookie written")
    if pg.evaluate("localStorage.length + sessionStorage.length") != 0: fails.append("storage written")
    if errs: fails.append(f"console errors: {errs[:3]}")
    if foreign: fails.append(f"requests to other hosts: {foreign[:3]}")
    pg.screenshot(path="/tmp/bcc-calc.png", full_page=False)
    b.close()
print(f"calc_check: {n} scenarios compared;", "PASS" if not fails else "FAIL"); [print("  -", f) for f in fails]
sys.exit(1 if fails else 0)

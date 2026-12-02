#!/usr/bin/env python3
"""Static site builder for Books Cost Calculator (traffic build #8). Output: ../dist. No Functions, no env vars at runtime."""
import json, os, shutil, html as H
from content import *
import calc as C

ROOT = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(ROOT, "..", "dist")
BASE = os.environ.get("SITE_BASE", "https://books-cost-calculator.pages.dev").rstrip("/")
SITE = "Books Cost Calculator"
UPDATED, UPDATED_TXT = CHECKED, CHECKED_TXT
e = H.escape
PAGES = []
ORG = {"@type": "Organization", "name": OPERATOR, "email": EMAIL, "url": BASE + "/"}
V = PRICES["vendors"]
HOOK = "QuickBooks Online went up. See what Xero, Zoho Books and Wave would cost you."
CALC_SCRIPTS = ("/assets/prices-data.js", "/assets/calc.js")

def write(path, content):
    fp = os.path.join(DIST, path.lstrip("/"))
    if path.endswith("/"): fp = os.path.join(fp, "index.html")
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    open(fp, "w", encoding="utf-8").write(content)

def ld(o): return '<script type="application/ld+json">' + json.dumps(o, ensure_ascii=False).replace("</", "<\\/") + "</script>"
def crumbs_ld(c):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": BASE + p} for i, (n, p) in enumerate(c)]}
def faq_ld(qas):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qas]}
def article_ld(path, title, desc, cites=()):
    o = {"@context": "https://schema.org", "@type": "Article", "headline": title, "description": desc, "mainEntityOfPage": BASE + path,
         "datePublished": UPDATED, "dateModified": UPDATED, "author": ORG, "publisher": ORG, "image": BASE + "/og/og-default.png", "inLanguage": "en-US"}
    if cites: o["citation"] = sorted(set(cites))
    return o
def howto_ld(name, desc, steps, path):
    return {"@context": "https://schema.org", "@type": "HowTo", "name": name, "description": desc, "url": BASE + path, "inLanguage": "en-US",
            "step": [{"@type": "HowToStep", "position": i + 1, "name": n, "text": t} for i, (n, t) in enumerate(steps)]}
def app_ld(path, name, desc):
    return {"@context": "https://schema.org", "@type": "WebApplication", "name": name, "description": desc, "url": BASE + path,
            "applicationCategory": "BusinessApplication", "operatingSystem": "Any (runs in the browser)", "browserRequirements": "Requires JavaScript",
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}, "publisher": ORG}

def faq_html(qas): return "<h2>Questions</h2>" + "".join(f"<h3>{e(q)}</h3><p>{e(a)}</p>" for q, a in qas)
def honest(): return f'<p class="note"><strong>Not accounting or tax advice.</strong> {e(DISCLAIMER)}</p><p class="small">{e(TRADEMARKS)}</p>'
def checked(): return f'<p class="small">Prices and facts checked against the linked official pages on {UPDATED_TXT}. Vendors change prices; follow the links for the current figures.</p>'
def link(sid): return f'<a href="{e(SRC[sid][1])}" rel="noopener">{e(SRC[sid][0])}</a>'
def cite(ids): return '<span class="src">Source: ' + "; ".join(f"{link(i)} ({e(SRC[i][2])})" for i in ids) + "</span>"
def srcline(sid): return f'<span class="src">{link(sid)}, {e(SRC[sid][2])}. Checked {UPDATED_TXT}.</span>'
def facts(lst): return '<ul class="facts">' + "".join(f"<li>{e(t)} {cite(ids)}</li>" for t, ids in lst) + "</ul>"
def m(v): return C.money(v)

def bf_light():
    return f"""<aside class="shop" aria-label="Our other tools"><p><strong>Bill customers by card through Stripe?</strong> <a href="{BUCKFIX}/" rel="noopener">BuckFix</a> emails a branded card-update link after a failed Stripe subscription invoice and charges a percentage only when the invoice was paid through that link. Our free <a href="{DECODER}/" rel="noopener">Decline Decoder</a> explains card decline codes. Both are run by {OPERATOR}, which also runs {SITE}. They're our own products, not affiliate links, and they have nothing to do with QuickBooks, Xero, Zoho or Wave. See our <a href="/disclosure/">disclosure</a>.</p></aside>"""

DESC_TAILS = [" Free, runs in your browser.", " Free."]
def pad_desc(desc, path):
    if path == "/404.html" or len(desc) >= 120: return desc
    for tail in DESC_TAILS:
        if len(desc) + len(tail) <= 160: return desc + tail
    return desc

def page(path, title, desc, body, crumbs=None, schema=None, priority="0.6", scripts=(), ogtype="article"):
    desc = pad_desc(desc, path)
    crumbs = crumbs or [("Home", "/")]
    PAGES.append((path, priority))
    url = BASE + path
    blocks = ([crumbs_ld(crumbs)] if len(crumbs) > 1 else []) + (schema or [])
    ch = ""
    if len(crumbs) > 1:
        ch = '<nav class="crumbs" aria-label="Breadcrumb">' + " &rsaquo; ".join(
            (f'<a href="{p}">{e(n)}</a>' if i < len(crumbs) - 1 else e(n)) for i, (n, p) in enumerate(crumbs)) + "</nav>"
    sc = "".join(f'<script src="{s}" defer></script>' for s in scripts)
    full = title if (SITE in title or len(title) + len(SITE) + 3 > 65) else f"{title} | {SITE}"
    og = BASE + "/og/og-default.png"
    write(path, f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(full)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:site_name" content="{SITE}">
<meta property="og:type" content="{ogtype}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(title)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{og}">
<meta name="theme-color" content="#1f3a34">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/style.css">
{"".join(ld(b) for b in blocks)}
{sc}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site"><div class="wrap">
<a class="brand" href="/">Books <span>Cost</span> Calculator</a>
<nav class="top" aria-label="Main"><a href="/#calculator">Calculator</a><a href="/quickbooks-online-price-increase/">QBO price change</a><a href="/compare/">Compare</a><a href="/migrate/">Migration checklists</a><a href="/prices/">All prices</a></nav>
</div></header>
<main id="main"><div class="wrap">
{ch}
{body}
</div></main>
<footer class="site"><div class="wrap">
<p><a href="/about/">About</a><a href="/privacy/">Privacy</a><a href="/terms/">Terms</a><a href="/disclosure/">Disclosure</a><a href="/how-we-check/">How we check prices</a><a href="mailto:{EMAIL}">{EMAIL}</a></p>
<p>&copy; 2026 {OPERATOR}. {SITE} is run by {OPERATOR}. Not accounting or tax advice; confirm with the vendor and your accountant. {e(TRADEMARKS)} No cookies, no tracking.</p>
</div></footer>
</body>
</html>
""")

# ------------------------------------------------------------------ calculator widget
def opts(items, sel):
    return "".join(f'<option value="{e(v)}"{" selected" if v == sel else ""}>{e(l)}</option>' for v, l in items)

def rows_html(rows):
    out = []
    for r in rows:
        diff = "&mdash;" if r["diff"] is None else (f'{m(-r["diff"])} less' if r["diff"] <= 0 else f'{m(r["diff"])} more')
        cls = "" if r["diff"] is None else (' class="less"' if r["diff"] <= 0 else ' class="more"')
        out.append(f'<tr data-vendor="{r["id"]}"><th scope="row">{e(r["name"])}</th><td>{e(r["plan"])}</td><td>{m(r["base"])}</td><td>{m(r["users"] + r["addons"])}</td>'
                   f'<td>{m(r["payroll"])}</td><td class="tot">{m(r["total"])}</td><td{cls}>{diff}</td></tr>')
    return "".join(out)
def notes_html(rows):
    li = []
    for r in rows:
        li += [f"<li>{e(r['name'])}: {e(n)}</li>" for n in r["notes"]]
        if r.get("promo") is not None:
            li.append(f"<li>{e(r['name'])}: first year with the current new-customer offer would be about {m(r['promo'])} (see the offer terms on the vendor's page; not used in the totals).</li>")
    return "".join(li)

def calc_widget(defaults=None, heading="Yearly cost calculator"):
    d = dict(C.DEFAULTS); d.update(defaults or {})
    rows = C.compute(d)
    q, x, z, w = V["qbo"], V["xero"], V["zoho"], V["wave"]
    qplans = [(p["id"], f'{p["name"]}: ${p["monthly"]}/mo list, {p["users"]} user{"s" if p["users"] > 1 else ""}') for p in q["plans"]]
    auto = [("auto", "Suggested match")]
    return f"""<section class="calc" id="calculator" data-calc aria-labelledby="calc-h">
<h2 id="calc-h">{e(heading)}</h2>
<p class="small">Runs in your browser. Nothing you enter is sent anywhere or saved. US list prices, before tax, checked {UPDATED_TXT}; sources are below.</p>
<noscript><p class="note">The calculator needs JavaScript. The table shows the default example (QuickBooks Online Plus, 3 users), and every price is listed on <a href="/prices/">the prices page</a>.</p></noscript>
<div class="calcopts">
<fieldset><legend>What you use now</legend>
<label for="c-current">Current software</label><select id="c-current">{opts([("qbo", "QuickBooks Online"), ("qbd", "QuickBooks Desktop")], d["current"])}</select>
<div data-show="c-current=qbo"><label for="c-qboplan">QuickBooks Online plan</label><select id="c-qboplan">{opts(qplans, d["qboPlan"])}</select>
<label for="c-qboover">Your actual monthly price, if different (optional)</label><input type="text" inputmode="decimal" id="c-qboover" autocomplete="off" placeholder="e.g. 115">
<span class="lbl">QuickBooks add-ons you pay for</span>
<label class="cb"><input type="checkbox" id="c-billpay"> Bill Pay Elite ($45/mo; included in Advanced)</label>
<label class="cb"><input type="checkbox" id="c-inventory"> Enhanced inventory ($40/mo; included in Plus and Advanced)</label></div>
<div data-show="c-current=qbd" hidden><label for="c-qbd">Your yearly QuickBooks Desktop renewal, in dollars</label><input type="text" inputmode="decimal" id="c-qbd" autocomplete="off" placeholder="From your Intuit invoice">
<p class="small">We couldn't read a reliable Desktop price from Intuit's site, so enter yours.</p></div>
<label for="c-users">People who need a login (not counting your accountant)</label><input type="number" id="c-users" min="1" max="100" value="{d["users"]}">
</fieldset>
<fieldset><legend>Payroll</legend>
<label class="cb"><input type="checkbox" id="c-payroll"> Include payroll</label>
<div data-show="c-payroll" hidden>
<label for="c-emp">Employees paid each month</label><input type="number" id="c-emp" min="0" max="500" value="{d["employees"]}">
<label for="c-con">Contractors paid each month</label><input type="number" id="c-con" min="0" max="500" value="{d["contractors"]}">
<label for="c-qbopay">QuickBooks payroll plan</label><select id="c-qbopay">{opts([(p["id"], f'{p["name"]}: ${p["base"]}/mo + ${p["perEmployee"]}/employee') for p in q["payroll"]], d["qboPayroll"])}</select>
<label for="c-qbopayx">Other QuickBooks payroll fees per month (contractors, state filing), if any</label><input type="text" inputmode="decimal" id="c-qbopayx" autocomplete="off" placeholder="0">
<label for="c-zohopay">Zoho Payroll plan</label><select id="c-zohopay">{opts([(p["id"], p["name"]) for p in z["payroll"]], d["zohoPayroll"])}</select>
</div></fieldset>
<fieldset><legend>Alternatives</legend>
<label for="c-billing">Billing for Zoho Books and Wave</label><select id="c-billing">{opts([("monthly", "Monthly"), ("annual", "Yearly (lower rate)")], d["billing"])}</select>
<label for="c-xeroplan">Xero plan</label><select id="c-xeroplan">{opts(auto + [(p["id"], f'{p["name"]}: ${p["monthly"]}/mo') for p in x["plans"]], d["xeroPlan"])}</select>
<label for="c-zohoplan">Zoho Books plan</label><select id="c-zohoplan">{opts(auto + [(p["id"], f'{p["name"]}: ${p["monthly"]}/mo or ${p["annualMonthly"]}/mo yearly, {p["users"]} user{"s" if p["users"] > 1 else ""}') for p in z["plans"]], d["zohoPlan"])}</select>
<label for="c-waveplan">Wave plan</label><select id="c-waveplan">{opts(auto + [("starter", "Starter: $0"), ("pro", "Pro: $19/mo or $190/yr")], d["wavePlan"])}</select>
<p class="small">"Suggested match" is our rough pairing by plan level, not a feature-for-feature equivalent. Check features on each vendor's site.</p>
</fieldset>
</div>
<p class="summary" id="c-summary" aria-live="polite">Your current setup: {m(rows[0]["total"])} a year at list prices, before tax.</p>
<div class="tablewrap"><table class="results"><thead><tr><th scope="col">Software</th><th scope="col">Plan</th><th scope="col">Plan / yr</th><th scope="col">Extra users &amp; add-ons / yr</th><th scope="col">Payroll / yr</th><th scope="col">Total / yr</th><th scope="col">vs. what you use now</th></tr></thead>
<tbody id="c-rows">{rows_html(rows)}</tbody></table></div>
<ul class="cnotes" id="c-notes">{notes_html(rows)}</ul>
<p class="small">Totals use regular list prices, not promotions, and exclude sales tax, payment processing fees and third-party apps. <a href="/prices/">See every figure with its source</a>.</p>
</section>"""

def price_sources():
    items = []
    for vid in ("qbo", "xero", "zoho", "wave"):
        v = V[vid]
        promo = f' <strong>Current offer:</strong> {e(v["promo"]["text"])}' if v.get("promo") else ""
        items.append(f'<li><strong>{e(v["name"])}</strong>: {e(v["billing"])} {e(v["tax"])} {e(v["usersNote"])}{promo} {srcline(v["plans"][0]["source"])}</li>')
    items.append(f'<li><strong>QuickBooks Desktop</strong>: price unavailable. {e(V["qbd"]["unavailable"])} {srcline("qbd_enterprise")}</li>')
    return '<ul class="facts">' + "".join(items) + "</ul>"

# ------------------------------------------------------------------ price tables
def plan_table(vid):
    v = V[vid]
    if vid == "zoho":
        head = "<tr><th>Plan</th><th>Billed monthly</th><th>Billed yearly (per month)</th><th>Users included</th></tr>"
        body = "".join(f'<tr><td>{e(p["name"])}</td><td>${p["monthly"]}/mo</td><td>${p["annualMonthly"]}/mo</td><td>{p["users"]}</td></tr>' for p in v["plans"])
    elif vid == "wave":
        head = "<tr><th>Plan</th><th>Billed monthly</th><th>Billed yearly</th><th>Users</th></tr>"
        body = "".join(f'<tr><td>{e(p["name"])}</td><td>${p["monthly"]}/mo</td><td>{"$" + str(p["annualTotal"]) + "/yr" if p.get("annualTotal") else "$0"}</td><td>No per-user price listed</td></tr>' for p in v["plans"])
    elif vid == "xero":
        head = "<tr><th>Plan</th><th>Billed monthly</th><th>Users</th><th>Notes</th></tr>"
        body = "".join(f'<tr><td>{e(p["name"])}</td><td>${p["monthly"]}/mo</td><td>Unlimited</td><td>{e(p.get("limits", ""))}</td></tr>' for p in v["plans"])
    else:
        head = "<tr><th>Plan</th><th>Billed monthly</th><th>Users included</th></tr>"
        body = "".join(f'<tr><td>{e(p["name"])}</td><td>${p["monthly"]}/mo</td><td>{p["users"]}</td></tr>' for p in v["plans"])
    srcs = sorted({p["source"] for p in v["plans"]} | ({v["usersSource"]} if v.get("usersSource") else set()))
    promo = f'<p class="small"><strong>Promotion, not used in our totals:</strong> {e(v["promo"]["text"])}</p>' if v.get("promo") else ""
    return (f'<div class="tablewrap"><table><caption>{e(v["name"])} US list prices</caption><thead>{head}</thead><tbody>{body}</tbody></table></div>'
            f'<p class="small">{e(v["billing"])} {e(v["tax"])} {e(v["usersNote"])}</p>{promo}' + "".join(srcline(s) for s in srcs))

def payroll_table(vid):
    v = V[vid]
    rows = []
    for p in v["payroll"]:
        if vid == "zoho":
            price = f'${p["base"]}/mo + ${p["perEmployee"]}/employee monthly; ${p["baseAnnual"]}/mo + ${p["perEmployeeAnnual"]}/employee billed yearly'
        else:
            price = f'${p["base"]}/mo + ${p["perEmployee"]}/employee' + (f' + ${p["perContractor"]}/contractor' if p["perContractor"] else "")
        rows.append(f'<tr><td>{e(p["name"])}</td><td>{e(price)}</td><td>{link(p["source"])}</td></tr>')
    note = f'<p class="small">{e(v["payrollNote"])}</p>' if v.get("payrollNote") else ""
    return f'<div class="tablewrap"><table><thead><tr><th>Payroll</th><th>US list price</th><th>Source (checked {UPDATED_TXT})</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>{note}'

# ------------------------------------------------------------------ pages
HOME_QAS = [
    ("Did QuickBooks Online prices go up in 2026?", "Intuit says the monthly prices for QuickBooks Online Essentials, Plus and Advanced change for renewals on or after August 1, 2026, while Free, Lite, Ledger and Simple Start stay the same. Check your own invoice for your new price."),
    ("Where do these prices come from?", f"Each vendor's official US pricing page, read on {UPDATED_TXT}. Every figure links to its source on the prices page. We don't use reseller or review-site prices."),
    ("Why isn't QuickBooks Desktop priced?", "We couldn't read a reliable Desktop price from Intuit's site, so the calculator asks for your own renewal amount."),
    ("Are promotions included?", "No. Totals use regular list prices. Current new-customer offers are shown separately because they end, and the calculator only mentions them while they're running."),
    ("Is this accounting advice?", "No. It's a price comparison. Plans differ in features, limits and support. Confirm prices with each vendor and talk to your accountant before switching."),
]

def build_home():
    q = V["qbo"]
    qrow = " &middot; ".join(f'{e(p["name"])} ${p["monthly"]}/mo' for p in q["plans"])
    body = f"""<h1>QuickBooks Online price increase calculator</h1>
<p class="hook">{e(HOOK)}</p>
<p class="lede">Enter your QuickBooks plan, users, add-ons and payroll. The calculator shows your yearly cost next to Xero, Zoho Books and Wave at today's US list prices, with a source link and check date for every figure.</p>
{calc_widget()}
<h2>Where the figures come from</h2>{price_sources()}
<h2>What Intuit says changed</h2>{facts(FACT_INCREASE[:4])}
<p>Current QuickBooks Online list prices: {qrow}. {srcline("qbo_pricing")}</p>
<p><a href="/quickbooks-online-price-increase/">Read the cited QuickBooks Online price change explainer</a>.</p>
<h2>Compare plan by plan</h2><div class="grid">
<a class="card" href="/compare/quickbooks-online-vs-xero/"><h3>QuickBooks Online vs Xero</h3><p>Unlimited users on every Xero plan; payroll through Gusto.</p></a>
<a class="card" href="/compare/quickbooks-online-vs-zoho-books/"><h3>QuickBooks Online vs Zoho Books</h3><p>Monthly or yearly billing; extra users priced per user.</p></a>
<a class="card" href="/compare/quickbooks-online-vs-wave/"><h3>QuickBooks Online vs Wave</h3><p>A $0 Starter plan and a $19/mo Pro plan.</p></a></div>
<h2>Thinking of moving?</h2><div class="grid">
<a class="card" href="/migrate/quickbooks-desktop-to-quickbooks-online/"><h3>Desktop to QuickBooks Online</h3><p>What moves, what doesn't, and the steps.</p></a>
<a class="card" href="/migrate/quickbooks-desktop-to-xero/"><h3>QuickBooks to Xero</h3><p>Conversion date, Jet Convert, setup help.</p></a>
<a class="card" href="/migrate/quickbooks-to-zoho-books/"><h3>QuickBooks to Zoho Books</h3><p>Zoho's free migration offer and the steps.</p></a>
<a class="card" href="/migrate/quickbooks-to-wave/"><h3>QuickBooks to Wave</h3><p>Opening balances by journal entry.</p></a>
<a class="card" href="/migration-checklist/"><h3>Free checklist PDF</h3><p>A printable before, during and after checklist.</p></a></div>
{bf_light()}{faq_html(HOME_QAS)}{checked()}{honest()}"""
    desc = "Compare your QuickBooks Online or Desktop cost with Xero, Zoho Books and Wave per year at official US list prices, each figure linked to its source."
    page("/", "QuickBooks Price Increase Calculator: QBO vs Xero, Zoho, Wave", desc, body, None,
         [{"@context": "https://schema.org", "@type": "WebSite", "name": SITE, "url": BASE + "/", "publisher": ORG, "inLanguage": "en-US"},
          {"@context": "https://schema.org", **ORG}, app_ld("/", "QuickBooks price increase and exit calculator", desc), faq_ld(HOME_QAS)],
         priority="1.0", scripts=CALC_SCRIPTS, ogtype="website")

INC_QAS = [
    ("Which QuickBooks Online plans changed price?", "Intuit names Essentials, Plus and Advanced, for renewals on or after August 1, 2026. It says Free, Lite, Ledger and Simple Start stay the same."),
    ("When does my price change?", "Intuit says the exact date depends on your subscription. Recent subscribers keep their price for the first six months, and promotional pricing runs until the promotion ends."),
    ("What were the old prices?", NO_HISTORY),
    ("Will prices go up again?", "We only report what Intuit has published. We haven't seen an official announcement of another change; check Intuit's pricing page and your billing emails."),
]
def build_increase():
    rows = "".join(f'<tr><td>{e(p["name"])}</td><td>${p["monthly"]}/mo</td><td>{p["users"]}</td><td>{"Changed for renewals on or after Aug 1, 2026" if p["id"] in ("essentials", "plus", "advanced") else "Unchanged, per Intuit"}</td></tr>' for p in V["qbo"]["plans"])
    body = f"""<h1>QuickBooks Online price increase: what Intuit actually said</h1>
<p class="lede">Only facts Intuit has published, each linked to the source. No guesses about future prices.</p>
<h2>The change</h2>{facts(FACT_INCREASE)}
<h2>Today's QuickBooks Online list prices</h2>
<div class="tablewrap"><table><thead><tr><th>Plan</th><th>US list price</th><th>Users</th><th>August 2026 change</th></tr></thead><tbody>{rows}</tbody></table></div>
<p class="small">{e(V["qbo"]["billing"])} {e(V["qbo"]["tax"])} <strong>Promotion, not shown in the table:</strong> {e(V["qbo"]["promo"]["text"])}</p>{srcline("qbo_pricing")}{srcline("qbo_changes")}
<h2>Why there's no before-and-after table</h2><p>{e(NO_HISTORY)}</p>
<h2>QuickBooks Desktop</h2>{facts(FACT_DESKTOP)}
<h2>How to check your own new price</h2><ol class="steps">
<li>Find Intuit's price-change email and your latest QuickBooks invoice.</li>
<li>Note your plan, add-ons, payroll and per-employee fees.</li>
<li>Enter them in the <a href="/#calculator">calculator</a>, using the "your actual monthly price" box if you pay something different from list.</li>
<li>Look at the alternatives' features as well as their prices, and talk to your accountant before you switch.</li></ol>
<p><a class="btn" href="/#calculator">Compare your yearly cost</a></p>
{faq_html(INC_QAS)}{bf_light()}{checked()}{honest()}"""
    desc = "What Intuit says about the August 2026 QuickBooks Online price change: which plans, when it applies, the six-month rule, with links to Intuit's own pages."
    page("/quickbooks-online-price-increase/", "QuickBooks Online Price Increase 2026: What Intuit Said", desc, body,
         [("Home", "/"), ("QuickBooks Online price increase", "/quickbooks-online-price-increase/")],
         [article_ld("/quickbooks-online-price-increase/", "QuickBooks Online price increase: what Intuit actually said", desc, [SRC["qbo_changes"][1], SRC["qbo_pricing"][1], SRC["qbd_stopsell"][1]]), faq_ld(INC_QAS)], priority="0.9")

COMPARES = {
    "xero": {"slug": "quickbooks-online-vs-xero", "name": "Xero", "mig": "/migrate/quickbooks-desktop-to-xero/", "plan": "growing",
             "points": [("Users", "QuickBooks Online plans include 1, 3, 5 or 25 users. Xero says every plan includes unlimited general users.", ["qbo_pricing", "xero_users"]),
                        ("Plan limits", "Xero's Early plan allows 20 invoices and 5 bills.", ["xero_pricing"]),
                        ("Payroll", "Xero Payroll is powered by Gusto, priced per employee or contractor.", ["xero_pricing"]),
                        ("Tax and billing", "Xero's prices exclude applicable taxes and renew monthly. Intuit's pricing page doesn't say whether tax is included.", ["xero_pricing", "qbo_pricing"])]},
    "zoho": {"slug": "quickbooks-online-vs-zoho-books", "name": "Zoho Books", "mig": "/migrate/quickbooks-to-zoho-books/", "plan": "standard",
             "points": [("Users", "Zoho Books plans include 1 to 15 users. Extra users are $3 per user per month, or $2.50 billed yearly.", ["zoho_pricing"]),
                        ("Billing", "Zoho lets you choose monthly billing or a lower monthly rate billed yearly. QuickBooks Online is billed monthly.", ["zoho_pricing", "qbo_pricing"]),
                        ("Free plan", "Zoho's Free plan is for businesses with revenue under $50K for the financial year.", ["zoho_pricing"]),
                        ("Payroll", "Zoho Payroll is a separate Zoho product with its own price per employee.", ["zoho_payroll"]),
                        ("Tax", "Zoho's prices exclude local taxes.", ["zoho_pricing"])]},
    "wave": {"slug": "quickbooks-online-vs-wave", "name": "Wave", "mig": "/migrate/quickbooks-to-wave/", "plan": "pro",
             "points": [("Plans", "Wave has a $0 Starter plan and a Pro plan at $19/mo or $190/yr. Automatic bank imports are part of Pro.", ["wave_pricing"]),
                        ("Users", "Wave's pricing page says Pro lets you add users but doesn't list a per-user price or limit.", ["wave_pricing"]),
                        ("Payroll", "Wave Payroll in the US is $40/mo plus $6 per active employee and $6 per contractor paid.", ["wave_payroll"]),
                        ("Moving history", "Wave says it doesn't carry over QuickBooks transaction history. You enter opening balances instead.", ["wave_switch"]),
                        ("Tax", "Wave says the Pro price is plus applicable taxes.", ["wave_pricing"])]},
}
def build_compare(vid):
    c = COMPARES[vid]; path = f"/compare/{c['slug']}/"
    pts = facts([(f"{k}: {t}", ids) for k, t, ids in c["points"]])
    plan_key = {"xero": "xeroPlan", "zoho": "zohoPlan", "wave": "wavePlan"}[vid]
    qas = [(f"Is {c['name']} cheaper than QuickBooks Online?", f"At US list prices on {UPDATED_TXT}, it depends on your plan, users and payroll. Use the calculator on this page with your own numbers. Plans aren't feature-for-feature equivalents."),
           (f"Can I move from QuickBooks to {c['name']}?", f"Yes, {c['name']} publishes steps for switching from QuickBooks. See our checklist, which links to {c['name']}'s own instructions."),
           ("Are these prices current?", f"They were read from each vendor's official page on {UPDATED_TXT}. Follow the source links for today's figures.")]
    body = f"""<h1>QuickBooks Online vs {e(c['name'])}: yearly cost at list prices</h1>
<p class="lede">Side-by-side US list prices from Intuit's and {e(c['name'])}{"'" if c['name'].endswith("s") else "'s"} own pricing pages, plus a calculator for your own setup.</p>
{calc_widget({plan_key: c["plan"]}, f"QuickBooks Online vs {c['name']} calculator")}
<h2>Key differences, from official pages</h2>{pts}
<h2>QuickBooks Online prices</h2>{plan_table("qbo")}
<h2>{e(c['name'])} prices</h2>{plan_table(vid)}
<h2>Payroll</h2><h3>QuickBooks</h3>{payroll_table("qbo")}<h3>{e(c['name'])}</h3>{payroll_table(vid)}
<h2>What the price doesn't tell you</h2><ul><li>Features, limits and integrations differ by plan. Check the apps and reports you rely on.</li><li>Your bank, payment processor and accountant may prefer one system.</li><li>Moving takes time. See the <a href="{c['mig']}">migration checklist</a>.</li></ul>
{faq_html(qas)}{bf_light()}{checked()}{honest()}"""
    desc = f"QuickBooks Online vs {c['name']}: plan prices, included users, payroll and billing terms from official US pricing pages, plus a yearly cost calculator."
    page(path, f"QuickBooks Online vs {c['name']}: Yearly Cost Compared", desc, body,
         [("Home", "/"), ("Compare", "/compare/"), (f"QuickBooks Online vs {c['name']}", path)],
         [article_ld(path, f"QuickBooks Online vs {c['name']}", desc, [SRC[i][1] for k, t, ids in c["points"] for i in ids]), faq_ld(qas)], priority="0.8", scripts=CALC_SCRIPTS)

def build_compare_index():
    items = [{"@type": "ListItem", "position": i + 1, "url": f"{BASE}/compare/{COMPARES[v]['slug']}/", "name": f"QuickBooks Online vs {COMPARES[v]['name']}"} for i, v in enumerate(COMPARES)]
    cards = "".join(f'<a class="card" href="/compare/{c["slug"]}/"><h3>QuickBooks Online vs {e(c["name"])}</h3><p>Prices, users, payroll and billing, with sources.</p></a>' for c in COMPARES.values())
    body = f"""<h1>Compare QuickBooks Online with Xero, Zoho Books and Wave</h1><p class="lede">Each comparison uses US list prices from the vendors' official pages, checked {UPDATED_TXT}.</p><div class="grid">{cards}</div>
<p><a class="btn" href="/#calculator">Open the calculator</a> <a class="btn ghost" href="/prices/">See every price</a></p>{checked()}{honest()}"""
    page("/compare/", "Compare QuickBooks Online Alternatives by Price", "QuickBooks Online compared with Xero, Zoho Books and Wave on list price, users, payroll and billing, using official US pricing pages.", body,
         [("Home", "/"), ("Compare", "/compare/")], [{"@context": "https://schema.org", "@type": "ItemList", "itemListElement": items}], priority="0.7", ogtype="website")

def checklist_html():
    def ul(lst): return '<ul class="check">' + "".join(f"<li>{e(t)}</li>" for t in lst) + "</ul>"
    return f"""<h3>Before you switch</h3>{ul(CHECK_BEFORE)}<h3>During the move</h3>{ul(CHECK_DURING)}<h3>After the move</h3>{ul(CHECK_AFTER)}
<p class="small">These general steps are our own practical list, not vendor instructions. Your accountant may add more.</p>"""

MIGS = {
    "quickbooks-desktop-to-quickbooks-online": {"title": "QuickBooks Desktop to QuickBooks Online migration checklist", "short": "Desktop to QuickBooks Online",
        "facts": MIG_QBO, "intro": "Intuit has a built-in path from Desktop to QuickBooks Online. Here's what its help articles say moves, what doesn't, and a checklist around it.",
        "pricing": "/quickbooks-online-price-increase/", "extra": FACT_DESKTOP},
    "quickbooks-desktop-to-xero": {"title": "QuickBooks Desktop (or Online) to Xero migration checklist", "short": "QuickBooks to Xero",
        "facts": MIG_XERO, "intro": "Xero publishes a three-step path off QuickBooks. Here's what it says, plus a checklist for the parts that are up to you.",
        "pricing": "/compare/quickbooks-online-vs-xero/", "extra": FACT_DESKTOP[:1]},
    "quickbooks-to-zoho-books": {"title": "QuickBooks to Zoho Books migration checklist", "short": "QuickBooks to Zoho Books",
        "facts": MIG_ZOHO, "intro": "Zoho offers free migration help to Zoho Books from QuickBooks Online and Desktop. Here's what its page says, plus a checklist.",
        "pricing": "/compare/quickbooks-online-vs-zoho-books/", "extra": []},
    "quickbooks-to-wave": {"title": "QuickBooks to Wave migration checklist", "short": "QuickBooks to Wave",
        "facts": MIG_WAVE, "intro": "Wave's switching guide starts fresh with opening balances rather than importing history. Here are its steps and a checklist.",
        "pricing": "/compare/quickbooks-online-vs-wave/", "extra": []},
}
def build_migration(slug):
    g = MIGS[slug]; path = f"/migrate/{slug}/"
    steps = [("Price it", "Compare your yearly cost with the calculator, using your own invoice."), ("Pick a cutover date", "Agree a date with your accountant."),
             ("Export everything", "Save reports and lists from QuickBooks."), ("Move the data", "Follow the vendor's official steps linked on this page."),
             ("Check it ties out", "Compare trial balances and reconcile the first month."), ("Cancel last", "Cancel the old subscription only after everything matches.")]
    extra = f"<h2>Background</h2>{facts(g['extra'])}" if g["extra"] else ""
    body = f"""<h1>{e(g['title'])}</h1><p class="lede">{e(g['intro'])}</p>
<h2>What the vendor says</h2>{facts(g['facts'])}
<h2>Checklist</h2>{checklist_html()}
<p><a class="btn" href="/downloads/books-migration-checklist.pdf">Download the free checklist PDF</a> <a class="btn ghost" href="{g['pricing']}">Compare prices first</a></p>
{extra}
<h2>Six steps at a glance</h2><ol class="steps">{"".join(f"<li><strong>{e(n)}.</strong> {e(t)}</li>" for n, t in steps)}</ol>
<p class="small">We don't offer a migration service. For hands-on help, use the vendor's own options linked above or an accountant.</p>
{bf_light()}{checked()}{honest()}"""
    desc = f"{g['short']}: what the vendor's official instructions say moves and what doesn't, plus a before, during and after checklist and a free PDF."
    page(path, g["title"] if len(g["title"]) <= 65 else g["short"] + " Migration Checklist", desc, body,
         [("Home", "/"), ("Migration checklists", "/migrate/"), (g["short"], path)],
         [howto_ld(g["title"], desc, steps, path), article_ld(path, g["title"], desc, [SRC[i][1] for t, ids in g["facts"] for i in ids])], priority="0.8")

def build_migrate_index():
    cards = "".join(f'<a class="card" href="/migrate/{s}/"><h3>{e(g["short"])}</h3><p>{e(g["intro"])}</p></a>' for s, g in MIGS.items())
    items = [{"@type": "ListItem", "position": i + 1, "url": f"{BASE}/migrate/{s}/", "name": g["title"]} for i, (s, g) in enumerate(MIGS.items())]
    body = f"""<h1>Leaving QuickBooks: migration checklists</h1><p class="lede">Each checklist pairs the vendor's own instructions (linked and dated) with a practical before, during and after list.</p><div class="grid">{cards}</div>
<p><a class="btn" href="/migration-checklist/">Get the free checklist PDF</a></p>{checked()}{honest()}"""
    page("/migrate/", "QuickBooks Migration Checklists: Online, Xero, Zoho, Wave", "Checklists for moving from QuickBooks Desktop or Online to QuickBooks Online, Xero, Zoho Books or Wave, built on each vendor's official steps.", body,
         [("Home", "/"), ("Migration checklists", "/migrate/")], [{"@context": "https://schema.org", "@type": "ItemList", "itemListElement": items}], priority="0.7", ogtype="website")

def build_checklist_page():
    body = f"""<h1>Free QuickBooks exit checklist (PDF)</h1><p class="lede">One printable page set: what to export, what to set up and how to check that the books tie out, with the vendor-specific steps for QuickBooks Online, Xero, Zoho Books and Wave.</p>
<p><a class="btn" href="/downloads/books-migration-checklist.pdf">Download the PDF</a></p><p class="small">No email or signup needed. It's a plain PDF file, free to print and share.</p>
<h2>What's inside</h2>{checklist_html()}<h2>Vendor steps</h2><ul class="links">{"".join(f'<li><a href="/migrate/{s}/">{e(g["short"])}</a></li>' for s, g in MIGS.items())}</ul>{checked()}{honest()}"""
    page("/migration-checklist/", "Free QuickBooks Exit Checklist PDF", "A free printable checklist for leaving QuickBooks: exports, setup, opening balances and tie-out checks, with vendor steps for QBO, Xero, Zoho Books and Wave.", body,
         [("Home", "/"), ("Checklist PDF", "/migration-checklist/")], [article_ld("/migration-checklist/", "Free QuickBooks exit checklist", "Printable migration checklist.")], priority="0.7")

def build_prices():
    rows = []
    def add(vendor, item, price, billing, promo, tax, sid):
        rows.append(f"<tr><td>{e(vendor)}</td><td>{e(item)}</td><td>{e(price)}</td><td>{e(billing)}</td><td>{e(promo)}</td><td>{e(tax)}</td><td>{link(sid)}<br><span class='small'>Checked {UPDATED_TXT}</span></td></tr>")
    for vid in ("qbo", "xero", "zoho", "wave"):
        v = V[vid]; promo = "Regular price. Separate offer: " + v["promo"]["text"] if v.get("promo") else "Regular price"
        for p in v["plans"]:
            if vid == "zoho": price, bill = f'${p["monthly"]}/mo; ${p["annualMonthly"]}/mo billed yearly', "Monthly or yearly"
            elif vid == "wave" and p.get("annualTotal"): price, bill = f'${p["monthly"]}/mo; ${p["annualTotal"]}/yr billed yearly', "Monthly or yearly"
            else: price, bill = f'${p["monthly"]}/mo', "Monthly"
            add(v["name"], p["name"] + (f' ({p["users"]} users)' if p.get("users") else ""), price, bill, promo, v["tax"], p["source"])
        for a in v.get("addons", []):
            add(v["name"], a["name"], f'${a["monthly"]}/mo', "Monthly", "Regular price", v["tax"], a["source"])
        if v.get("extraUser"):
            xu = v["extraUser"]; add(v["name"], "Extra user", f'${xu["monthly"]}/user/mo; ${xu["annualMonthly"]}/user/mo billed yearly', "Monthly or yearly", "Regular price", v["tax"], xu["source"])
        for p in v.get("payroll", []):
            pr = f'${p["base"]}/mo + ${p["perEmployee"]}/employee' + (f' + ${p["perContractor"]}/contractor' if p["perContractor"] else "")
            if p.get("baseAnnual"): pr += f'; ${p["baseAnnual"]}/mo + ${p["perEmployeeAnnual"]}/employee billed yearly'
            add(v["name"], p["name"], pr, "Monthly" + (" or yearly" if p.get("baseAnnual") else ""), "Regular price", v["tax"] if vid != "qbo" else "Not stated", p["source"])
    add("QuickBooks Desktop", "Pro Plus, Premier Plus, Enterprise", "Unavailable: enter your own renewal", "-", "-", "-", "qbd_enterprise")
    body = f"""<h1>Every price we use, with its source</h1>
<p class="lede">US list prices from official vendor pages, all checked {UPDATED_TXT}. The same figures are in a machine-readable file: <a href="/data/prices.json">prices.json</a>.</p>
<div class="tablewrap"><table class="prices"><thead><tr><th>Vendor</th><th>Item</th><th>US list price</th><th>Billing</th><th>Promotional?</th><th>Tax</th><th>Source</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>
<h2>Unavailable figures</h2><p>{e(V["qbd"]["unavailable"])}</p><p>{e(V["qbo"]["payrollNote"])} {e(V["wave"]["usersNote"])}</p>
<p>When a figure is unavailable, the calculator asks you for your own number instead of guessing.</p>{checked()}{honest()}"""
    page("/prices/", "QuickBooks, Xero, Zoho Books and Wave US Prices, Sourced", f"Every US list price behind the calculator: QuickBooks Online, Xero, Zoho Books and Wave plans, add-ons and payroll, each with its official source and check date.", body,
         [("Home", "/"), ("All prices", "/prices/")], [article_ld("/prices/", "Sourced US accounting software prices", "Price table with sources.", [s[1] for s in SRC.values()])], priority="0.7")

def build_method():
    rows = "".join(f'<tr><td><a href="{e(u)}" rel="noopener">{e(t)}</a></td><td>{e(p)}</td><td>{UPDATED_TXT}</td></tr>' for t, u, p in SRC.values())
    body = f"""<h1>How we check prices</h1><ul>
<li>Every price comes from the vendor's own public US pricing page. We don't use reseller, review-site or reporting figures for prices.</li>
<li>Each figure is stored with its source link and the date we read it, in <a href="/data/prices.json">prices.json</a>. A script re-reads the source pages and confirms each figure still appears before we update the date.</li>
<li>We show regular list prices in totals and list promotions separately, with their end date when the vendor gives one.</li>
<li>We note whether each price is billed monthly or yearly, and what the vendor says about tax.</li>
<li>If we can't read a price (blocked page, JavaScript-only, region-gated or unclear), we don't guess. We mark it unavailable and let you enter your own number.</li>
<li>We don't project future prices. Price history appears only when Intuit has published it.</li>
<li>Found a wrong or outdated price? Email <a href="mailto:{EMAIL}">{EMAIL}</a> with the official link.</li></ul>
<h2>Sources</h2><div class="tablewrap"><table><thead><tr><th>Source</th><th>Publisher</th><th>Checked</th></tr></thead><tbody>{rows}</tbody></table></div>{honest()}"""
    page("/how-we-check/", "How We Check Accounting Software Prices", f"How {SITE} reads, stores and re-checks official US prices for QuickBooks Online, Xero, Zoho Books and Wave.", body,
         [("Home", "/"), ("How we check prices", "/how-we-check/")], None, priority="0.3")

def build_about():
    body = f"""<h1>About {SITE}</h1><p>{SITE} is a free calculator that compares what you pay for QuickBooks with Xero, Zoho Books and Wave at official US list prices, with checklists for switching. It's run by {OPERATOR}.</p>
<h2>Independence</h2><p>{e(TRADEMARKS)} We don't use affiliate links and no vendor pays us. Some pages mention BuckFix and Decline Decoder, also run by {OPERATOR}; see our <a href="/disclosure/">disclosure</a>.</p>
<h2>Accuracy</h2><p>{e(DISCLAIMER)} See <a href="/how-we-check/">how we check prices</a>.</p><h2>Contact</h2><p><a href="mailto:{EMAIL}">{EMAIL}</a></p>"""
    page("/about/", "About", f"About {SITE}: a free QuickBooks vs Xero, Zoho Books and Wave cost calculator run by {OPERATOR}.", body, [("Home", "/"), ("About", "/about/")],
         [{"@context": "https://schema.org", "@type": "AboutPage", "name": "About", "url": BASE + "/about/", "publisher": ORG}], priority="0.3", ogtype="website")

def build_disclosure():
    body = f"""<h1>Disclosure</h1><p class="small">Effective {UPDATED_TXT}.</p>
<p>{SITE} is run by {OPERATOR}. {OPERATOR} also runs <a href="{BUCKFIX}/" rel="noopener">BuckFix</a>, a failed-payment recovery service for Stripe accounts, and <a href="{DECODER}/" rel="noopener">Decline Decoder</a>, a free card decline-code reference. Some pages link to both.</p>
<ul><li>Those are links to our own products, not affiliate links.</li><li>We may earn money if you use BuckFix: it charges a percentage of invoices recovered through its card-update link, as described on its site.</li>
<li>We have no relationship with Intuit, Xero, Zoho or Wave. We earn nothing if you choose any of them, and there are no affiliate or referral links on this site.</li>
<li>We don't sell a migration service.</li><li>The calculator's results are the same whatever you choose.</li></ul><p>Questions: <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>"""
    page("/disclosure/", "Disclosure", f"How {SITE} makes money (it doesn't, directly), no affiliate links, and its relationship to BuckFix and Decline Decoder, also run by {OPERATOR}.", body, [("Home", "/"), ("Disclosure", "/disclosure/")], None, priority="0.2", ogtype="website")

def build_privacy():
    body = f"""<h1>Privacy Policy</h1><p class="small">Effective {UPDATED_TXT}.</p>
<p>This policy covers {SITE} (the "site"), run by {OPERATOR} ("we", "us"). It is written to meet the California Consumer Privacy Act (as amended by the CPRA) and the California Online Privacy Protection Act.</p>
<h2>The short version</h2><ul><li>No accounts, no forms, no email collection.</li><li><strong>No cookies</strong>, no analytics, no ad pixels, no tracking. That's why there's no cookie banner.</li><li>The calculator runs entirely in your browser. The numbers you enter are not sent to us or stored.</li><li>We don't sell or share personal information or use it for targeted ads.</li></ul>
<h2>What is collected</h2><p>Our host (Cloudflare) receives standard technical data whenever any website is visited, such as IP address, browser type, the page requested and the time, to deliver pages and protect against abuse. We don't use it to identify or profile you. CCPA categories: identifiers (IP address) and internet activity (pages requested), for security and operating the site only.</p>
<h2>Email</h2><p>We don't collect emails. If you email us, we use your message only to reply. If we ever add updates by email, we'll update this policy first and ask for clear, confirmed opt-in.</p>
<h2>Links</h2><p>Pages link to vendors' official pages, which have their own privacy policies, and to BuckFix and Decline Decoder, run by {OPERATOR} under their own privacy policies.</p>
<h2>Children</h2><p>The site is for adults and businesses and is not directed to children under 13. We don't knowingly collect personal information from children under 13 (COPPA). If you believe a child has sent us personal information, email us and we'll delete it.</p>
<h2>Your California rights</h2><p>California residents may ask to know, delete or correct personal information we hold, and to opt out of sale or sharing (we do neither). We won't treat you differently for asking. Email <a href="mailto:{EMAIL}">{EMAIL}</a>; an authorized agent may ask for you, and we may need to verify the request. We don't track, so Do Not Track and Global Privacy Control signals have nothing to switch off.</p>
<h2>Changes</h2><p>We'll post changes here with a new effective date.</p><h2>Contact</h2><p>{OPERATOR}, <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>"""
    page("/privacy/", "Privacy Policy", f"Privacy policy for {SITE}: no forms, no cookies, no tracking; the calculator runs in your browser. CCPA and COPPA details.", body, [("Home", "/"), ("Privacy", "/privacy/")], None, priority="0.2", ogtype="website")

def build_terms():
    body = f"""<h1>Terms of Use</h1><p class="small">Effective {UPDATED_TXT}.</p>
<p>These terms apply to {SITE} (the "site"), run by {OPERATOR}. By using the site you agree to them.</p>
<h2>Not accounting or tax advice: no reliance</h2><p>Everything on the site, including the calculator, comparisons, checklists and the PDF, is general information, not accounting, tax, legal or financial advice. {e(DISCLAIMER)} Don't rely on the site when deciding to buy, cancel or switch software; the vendor's own terms and your accountant's advice govern. You are responsible for your decisions and your books.</p>
<h2>Prices</h2><p>Prices are US list prices read from vendors' public pages on the date shown. They can change at any time, may exclude tax and fees, and may not match your contract or invoice. We make no promise that any price, comparison or calculation is complete, current or error-free. We may change or remove content at any time.</p>
<h2>Trademarks and no affiliation</h2><p>{e(TRADEMARKS)}</p>
<h2>Acceptable use</h2><p>Don't scrape the site in bulk, overload it, or present its content as a vendor's own statement. You may print and share the checklist PDF unchanged, with attribution. Content is &copy; {OPERATOR}.</p>
<h2>Our products</h2><p>Some links go to BuckFix and Decline Decoder, run by {OPERATOR}, which have their own terms. See our <a href="/disclosure/">disclosure</a>.</p>
<h2>Disclaimer and limits</h2><p>The site is provided "as is" and "as available," without warranties of any kind, to the extent the law allows. To the extent the law allows, {OPERATOR} is not liable for any indirect, incidental or consequential loss, lost data, fees, penalties, or loss arising from reliance on site content, prices or calculations. Our total liability for any claim about this free site is limited to $0, or the lowest amount the law allows.</p>
<h2>Law</h2><p>These terms are governed by the laws of the State of California, without regard to conflict-of-law rules.</p><h2>Contact</h2><p><a href="mailto:{EMAIL}">{EMAIL}</a>.</p>"""
    page("/terms/", "Terms of Use", f"Terms of use for {SITE}: general information, not accounting or tax advice, no reliance, prices can change, no affiliation with any vendor.", body, [("Home", "/"), ("Terms", "/terms/")], None, priority="0.2", ogtype="website")

def build_404():
    global PAGES
    keep = list(PAGES)
    page("/404.html", "Page not found", "This page could not be found.", '<h1>Page not found</h1><p>Try the <a href="/#calculator">calculator</a>, the <a href="/compare/">comparisons</a> or the <a href="/migrate/">migration checklists</a>.</p>')
    PAGES = keep
    fp = os.path.join(DIST, "404.html"); s = open(fp).read().replace('content="index,follow,max-image-preview:large"', 'content="noindex"'); open(fp, "w").write(s)

HEADERS = """/*
  Content-Security-Policy: default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data:; font-src 'self'; connect-src 'self'; manifest-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'; object-src 'none'; upgrade-insecure-requests
  Strict-Transport-Security: max-age=31536000; includeSubDomains
  X-Content-Type-Options: nosniff
  X-Frame-Options: DENY
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: accelerometer=(), camera=(), geolocation=(), gyroscope=(), magnetometer=(), microphone=(), payment=(), usb=(), browsing-topics=(), interest-cohort=()
  Cross-Origin-Opener-Policy: same-origin

/404.html
  X-Robots-Tag: noindex

/404
  X-Robots-Tag: noindex

/assets/*
  Cache-Control: public, max-age=3600

/data/*
  Cache-Control: public, max-age=3600

/og/*
  Cache-Control: public, max-age=86400

/downloads/*
  Cache-Control: public, max-age=3600

/llms.txt
  Content-Type: text/plain; charset=utf-8

https://:version.{proj}.pages.dev/*
  X-Robots-Tag: noindex
"""

def build_static():
    os.makedirs(os.path.join(DIST, "assets"), exist_ok=True); os.makedirs(os.path.join(DIST, "data"), exist_ok=True)
    for f in ("style.css", "calc.js"):
        shutil.copy(os.path.join(ROOT, "assets", f), os.path.join(DIST, "assets", f))
    open(os.path.join(DIST, "assets", "prices-data.js"), "w", encoding="utf-8").write("window.BCC_PRICES = " + json.dumps(PRICES, ensure_ascii=False) + ";\n")
    shutil.copy(os.path.join(ROOT, "prices.json"), os.path.join(DIST, "data", "prices.json"))
    open(os.path.join(DIST, "favicon.svg"), "w").write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#1f3a34"/><rect x="14" y="10" width="36" height="44" rx="5" fill="none" stroke="#f2c14e" stroke-width="4"/><path d="M22 22h20M22 32h8M36 32h6M22 42h8M36 42h6" stroke="#fff" stroke-width="4" stroke-linecap="round"/></svg>')
    proj = BASE.split("//")[1].split(".")[0]
    open(os.path.join(DIST, "_headers"), "w").write(HEADERS.replace("{proj}", proj))
    open(os.path.join(DIST, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")
    urls = "".join(f"<url><loc>{BASE}{p}</loc><lastmod>{UPDATED}</lastmod><priority>{pr}</priority></url>\n" for p, pr in PAGES)
    open(os.path.join(DIST, "sitemap.xml"), "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "</urlset>\n")
    llms = [f"# {SITE}", "", f"> Free calculator comparing the yearly cost of QuickBooks Online or Desktop with Xero, Zoho Books and Wave at official US list prices (checked {UPDATED_TXT}), with cited migration checklists. Not accounting or tax advice. Run by {OPERATOR}; not affiliated with any vendor.", "",
            "## Pages", "", f"- [Calculator]({BASE}/)", f"- [QuickBooks Online price increase: what Intuit said]({BASE}/quickbooks-online-price-increase/)",
            f"- [All prices with sources]({BASE}/prices/) (machine-readable: {BASE}/data/prices.json)"] + \
           [f"- [QuickBooks Online vs {c['name']}]({BASE}/compare/{c['slug']}/)" for c in COMPARES.values()] + \
           [f"- [{g['title']}]({BASE}/migrate/{s}/)" for s, g in MIGS.items()] + \
           [f"- [Checklist PDF]({BASE}/downloads/books-migration-checklist.pdf)", "", "## Optional", "", f"- [How we check prices]({BASE}/how-we-check/)", f"- [About]({BASE}/about/)", f"- [Privacy]({BASE}/privacy/)", f"- [Terms]({BASE}/terms/)", ""]
    open(os.path.join(DIST, "llms.txt"), "w").write("\n".join(llms))

def main():
    if os.path.isdir(DIST): shutil.rmtree(DIST)
    os.makedirs(DIST)
    build_home(); build_increase(); build_compare_index()
    for v in COMPARES: build_compare(v)
    build_migrate_index()
    for s in MIGS: build_migration(s)
    build_checklist_page(); build_prices()
    build_method(); build_about(); build_disclosure(); build_privacy(); build_terms(); build_404(); build_static()
    print(f"built {len(PAGES)} pages into {os.path.abspath(DIST)}")

if __name__ == "__main__":
    main()

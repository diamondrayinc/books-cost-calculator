"""Yearly cost engine. Mirrors assets/calc.js exactly (tests/calc_check.py compares them)."""
import json, math, os, re
P = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "prices.json")))
V = P["vendors"]
AUTO = {"simple-start": ("early", "standard", "pro"), "essentials": ("growing", "standard", "pro"),
        "plus": ("established", "professional", "pro"), "advanced": ("established", "premium", "pro"),
        "qbd": ("growing", "professional", "pro")}
DEFAULTS = {"current": "qbo", "qboPlan": "plus", "qboOverride": "", "qbdAnnual": "", "users": 3,
            "billpay": False, "inventory": False, "payroll": False, "employees": 5, "contractors": 0,
            "qboPayroll": "wf-payroll", "qboPayrollExtra": "", "zohoPayroll": "zp-standard", "billing": "monthly",
            "xeroPlan": "auto", "zohoPlan": "auto", "wavePlan": "auto", "today": "2026-11-20"}

def num(x):
    t = str("" if x is None else x).replace(",", "").replace("$", "").strip()
    if not re.fullmatch(r"[+-]?(\d+\.?\d*|\.\d+)", t): return None
    v = float(t)
    return v if v >= 0 else None
def intv(x):
    v = num(x)
    return int(v // 1) if v is not None else 0
def r2(x): return math.floor(x * 100 + 1e-9 + 0.5) / 100
def find(lst, i): return next(p for p in lst if p["id"] == i)

def compute(s):
    users = max(1, intv(s["users"])); emp = intv(s["employees"]); con = intv(s["contractors"])
    pay = bool(s["payroll"]); annual = s["billing"] == "annual"
    rows = []
    # current
    if s["current"] == "qbd":
        a = num(s["qbdAnnual"])
        rows.append({"id": "qbd", "name": "QuickBooks Desktop (your renewal)", "plan": "Your figure", "base": r2(a) if a is not None else None,
                     "users": 0, "addons": 0, "payroll": 0, "total": r2(a) if a is not None else None,
                     "notes": ["Desktop price unavailable from Intuit's site; enter your renewal amount (include Desktop payroll if you pay for it)."]})
        key = "qbd"
    else:
        q = V["qbo"]; plan = find(q["plans"], s["qboPlan"]); key = plan["id"]; notes = []
        ov = num(s["qboOverride"])
        base = (ov if ov is not None else plan["monthly"]) * 12
        if ov is not None: notes.append("Using your own monthly price.")
        if users > plan["users"]: notes.append(f"{plan['name']} includes {plan['users']} user(s); you entered {users}.")
        add = 0
        for aid in ("billpay", "inventory"):
            if s[aid]:
                ad = find(q["addons"], aid)
                if plan["id"] in ad["for"]: add += ad["monthly"] * 12
                elif plan["id"] in ad["included"]: notes.append(f"{ad['name']} is included in {plan['name']}.")
        pr = 0
        if pay:
            t = find(q["payroll"], s["qboPayroll"]); ex = num(s["qboPayrollExtra"]) or 0
            pr = (t["base"] + t["perEmployee"] * emp + ex) * 12
        rows.append({"id": "qbo", "name": "QuickBooks Online", "plan": plan["name"], "base": r2(base), "users": 0, "addons": r2(add),
                     "payroll": r2(pr), "total": r2(base + add + pr), "notes": notes})
    xp, zp, wp = AUTO[key]
    # xero
    x = V["xero"]; plan = find(x["plans"], xp if s["xeroPlan"] == "auto" else s["xeroPlan"]); notes = []
    if plan.get("limits"): notes.append(plan["limits"])
    base = plan["monthly"] * 12; pr = 0
    if pay:
        t = x["payroll"][0]; pr = (t["base"] + t["perEmployee"] * emp + t["perContractor"] * con) * 12
    promo = None; pm = x["promo"]
    if pm and (pm["endsOn"] is None or s["today"] <= pm["endsOn"]):
        promo = r2(base + pr - plan["monthly"] * pm["percentOff"] / 100 * pm["firstMonths"])
    rows.append({"id": "xero", "name": "Xero", "plan": plan["name"], "base": r2(base), "users": 0, "addons": 0, "payroll": r2(pr),
                 "total": r2(base + pr), "promo": promo, "notes": notes})
    # zoho
    z = V["zoho"]; plan = find(z["plans"], zp if s["zohoPlan"] == "auto" else s["zohoPlan"]); notes = []
    if plan.get("limits"): notes.append(plan["limits"])
    base = (plan["annualMonthly"] if annual else plan["monthly"]) * 12
    extra = max(0, users - plan["users"]); uc = 0
    if extra:
        if plan["id"] == "free": notes.append("The Free plan has 1 user and can't add more; pick a paid plan.")
        else: uc = extra * (z["extraUser"]["annualMonthly"] if annual else z["extraUser"]["monthly"]) * 12
    pr = 0
    if pay:
        t = find(z["payroll"], s["zohoPayroll"])
        pr = ((t["baseAnnual"] if annual else t["base"]) + (t["perEmployeeAnnual"] if annual else t["perEmployee"]) * emp) * 12
        if con: notes.append("Zoho Payroll's page lists no separate contractor price.")
    rows.append({"id": "zoho", "name": "Zoho Books", "plan": plan["name"] + (" (billed yearly)" if annual else " (billed monthly)"),
                 "base": r2(base), "users": r2(uc), "addons": 0, "payroll": r2(pr), "total": r2(base + uc + pr), "notes": notes})
    # wave
    w = V["wave"]; plan = find(w["plans"], wp if s["wavePlan"] == "auto" else s["wavePlan"]); notes = []
    if plan.get("limits"): notes.append(plan["limits"])
    if plan["id"] == "pro": base = plan["annualTotal"] if annual else plan["monthly"] * 12
    else: base = 0
    if users > 1: notes.append("Wave lists no per-user price; confirm user access with Wave.")
    pr = 0
    if pay:
        t = w["payroll"][0]; pr = (t["base"] + t["perEmployee"] * emp + t["perContractor"] * con) * 12
    promo = None; pm = w["promo"]
    if plan["id"] == "pro" and not annual and pm and (pm["endsOn"] is None or s["today"] <= pm["endsOn"]):
        promo = r2(base + pr - (plan["monthly"] - pm["promoMonthly"]) * pm["firstMonths"])
    rows.append({"id": "wave", "name": "Wave", "plan": plan["name"] + (" (billed yearly)" if annual and plan["id"] == "pro" else ""),
                 "base": r2(base), "users": 0, "addons": 0, "payroll": r2(pr), "total": r2(base + pr), "promo": promo, "notes": notes})
    cur = rows[0]["total"]
    for rw in rows:
        rw["diff"] = None if (cur is None or rw is rows[0]) else r2(rw["total"] - cur)
    return rows

if __name__ == "__main__":
    for r in compute(DEFAULTS): print(r)

def money(v):
    if v is None: return "enter a figure"
    neg = v < 0; a = abs(v); whole = int(a + 1e-9); cents = math.floor((a - whole) * 100 + 0.5)
    if cents == 100: whole += 1; cents = 0
    return ("-$" if neg else "$") + f"{whole:,}" + (f".{cents:02d}" if cents else "")

/* Books Cost Calculator. Runs only in your browser: no network requests, no storage, no cookies.
   Mirrors src/calc.py; prices come from window.BCC_PRICES (built from src/prices.json). */
(function () {
  "use strict";
  var P = window.BCC_PRICES; if (!P) return;
  var V = P.vendors;
  var AUTO = {"simple-start": ["early", "standard", "pro"], "essentials": ["growing", "standard", "pro"],
    "plus": ["established", "professional", "pro"], "advanced": ["established", "premium", "pro"], "qbd": ["growing", "professional", "pro"]};

  function num(x) {
    var t = String(x == null ? "" : x).replace(/,/g, "").replace(/\$/g, "").trim();
    if (t === "" || !/^[+-]?(\d+\.?\d*|\.\d+)$/.test(t)) return null;
    var v = parseFloat(t); return v >= 0 ? v : null;
  }
  function intv(x) { var v = num(x); return v === null ? 0 : Math.floor(v); }
  function r2(x) { return Math.floor(x * 100 + 1e-9 + 0.5) / 100; }
  function find(l, id) { for (var i = 0; i < l.length; i++) if (l[i].id === id) return l[i]; return null; }

  function compute(s) {
    var users = Math.max(1, intv(s.users)), emp = intv(s.employees), con = intv(s.contractors);
    var pay = !!s.payroll, annual = s.billing === "annual", rows = [], key, plan, notes, base, pr, add, t, promo, pm;
    if (s.current === "qbd") {
      var a = num(s.qbdAnnual);
      rows.push({id: "qbd", name: "QuickBooks Desktop (your renewal)", plan: "Your figure", base: a === null ? null : r2(a), users: 0, addons: 0, payroll: 0,
        total: a === null ? null : r2(a), notes: ["Desktop price unavailable from Intuit's site; enter your renewal amount (include Desktop payroll if you pay for it)."]});
      key = "qbd";
    } else {
      var q = V.qbo; plan = find(q.plans, s.qboPlan); key = plan.id; notes = [];
      var ov = num(s.qboOverride);
      base = (ov !== null ? ov : plan.monthly) * 12;
      if (ov !== null) notes.push("Using your own monthly price.");
      if (users > plan.users) notes.push(plan.name + " includes " + plan.users + " user(s); you entered " + users + ".");
      add = 0;
      ["billpay", "inventory"].forEach(function (aid) {
        if (!s[aid]) return; var ad = find(q.addons, aid);
        if (ad["for"].indexOf(plan.id) >= 0) add += ad.monthly * 12;
        else if (ad.included.indexOf(plan.id) >= 0) notes.push(ad.name + " is included in " + plan.name + ".");
      });
      pr = 0;
      if (pay) { t = find(q.payroll, s.qboPayroll); var ex = num(s.qboPayrollExtra) || 0; pr = (t.base + t.perEmployee * emp + ex) * 12; }
      rows.push({id: "qbo", name: "QuickBooks Online", plan: plan.name, base: r2(base), users: 0, addons: r2(add), payroll: r2(pr), total: r2(base + add + pr), notes: notes});
    }
    var auto = AUTO[key];
    // Xero
    var x = V.xero; plan = find(x.plans, s.xeroPlan === "auto" ? auto[0] : s.xeroPlan); notes = [];
    if (plan.limits) notes.push(plan.limits);
    base = plan.monthly * 12; pr = 0;
    if (pay) { t = x.payroll[0]; pr = (t.base + t.perEmployee * emp + t.perContractor * con) * 12; }
    promo = null; pm = x.promo;
    if (pm && (pm.endsOn === null || s.today <= pm.endsOn)) promo = r2(base + pr - plan.monthly * pm.percentOff / 100 * pm.firstMonths);
    rows.push({id: "xero", name: "Xero", plan: plan.name, base: r2(base), users: 0, addons: 0, payroll: r2(pr), total: r2(base + pr), promo: promo, notes: notes});
    // Zoho Books
    var z = V.zoho; plan = find(z.plans, s.zohoPlan === "auto" ? auto[1] : s.zohoPlan); notes = [];
    if (plan.limits) notes.push(plan.limits);
    base = (annual ? plan.annualMonthly : plan.monthly) * 12;
    var extra = Math.max(0, users - plan.users), uc = 0;
    if (extra) {
      if (plan.id === "free") notes.push("The Free plan has 1 user and can't add more; pick a paid plan.");
      else uc = extra * (annual ? z.extraUser.annualMonthly : z.extraUser.monthly) * 12;
    }
    pr = 0;
    if (pay) {
      t = find(z.payroll, s.zohoPayroll);
      pr = ((annual ? t.baseAnnual : t.base) + (annual ? t.perEmployeeAnnual : t.perEmployee) * emp) * 12;
      if (con) notes.push("Zoho Payroll's page lists no separate contractor price.");
    }
    rows.push({id: "zoho", name: "Zoho Books", plan: plan.name + (annual ? " (billed yearly)" : " (billed monthly)"), base: r2(base), users: r2(uc), addons: 0, payroll: r2(pr), total: r2(base + uc + pr), notes: notes});
    // Wave
    var w = V.wave; plan = find(w.plans, s.wavePlan === "auto" ? auto[2] : s.wavePlan); notes = [];
    if (plan.limits) notes.push(plan.limits);
    base = plan.id === "pro" ? (annual ? plan.annualTotal : plan.monthly * 12) : 0;
    if (users > 1) notes.push("Wave lists no per-user price; confirm user access with Wave.");
    pr = 0;
    if (pay) { t = w.payroll[0]; pr = (t.base + t.perEmployee * emp + t.perContractor * con) * 12; }
    promo = null; pm = w.promo;
    if (plan.id === "pro" && !annual && pm && (pm.endsOn === null || s.today <= pm.endsOn)) promo = r2(base + pr - (plan.monthly - pm.promoMonthly) * pm.firstMonths);
    rows.push({id: "wave", name: "Wave", plan: plan.name + (annual && plan.id === "pro" ? " (billed yearly)" : ""), base: r2(base), users: 0, addons: 0, payroll: r2(pr), total: r2(base + pr), promo: promo, notes: notes});
    var cur = rows[0].total;
    rows.forEach(function (rw, i) { rw.diff = (cur === null || i === 0) ? null : r2(rw.total - cur); });
    return rows;
  }
  window.BCC_compute = compute;

  function money(v) {
    if (v === null || v === undefined) return "enter a figure";
    var neg = v < 0, a = Math.abs(v), whole = Math.floor(a + 1e-9), cents = Math.floor((a - whole) * 100 + 0.5);
    if (cents === 100) { whole += 1; cents = 0; }
    var s = String(whole).replace(/\B(?=(\d{3})+(?!\d))/g, ",");
    return (neg ? "-$" : "$") + s + (cents ? "." + (cents < 10 ? "0" : "") + cents : "");
  }
  window.BCC_money = money;
  function today() {
    var d = new Date(), m = d.getMonth() + 1, day = d.getDate();
    return d.getFullYear() + "-" + (m < 10 ? "0" : "") + m + "-" + (day < 10 ? "0" : "") + day;
  }

  var root = document.querySelector("[data-calc]"); if (!root) return;
  function el(id) { return document.getElementById(id); }
  function val(id) { var e = el(id); return e ? (e.type === "checkbox" ? e.checked : e.value) : ""; }
  function state() {
    return {current: val("c-current"), qboPlan: val("c-qboplan"), qboOverride: val("c-qboover"), qbdAnnual: val("c-qbd"), users: val("c-users"),
      billpay: val("c-billpay"), inventory: val("c-inventory"), payroll: val("c-payroll"), employees: val("c-emp"), contractors: val("c-con"),
      qboPayroll: val("c-qbopay"), qboPayrollExtra: val("c-qbopayx"), zohoPayroll: val("c-zohopay"), billing: val("c-billing"),
      xeroPlan: val("c-xeroplan"), zohoPlan: val("c-zohoplan"), wavePlan: val("c-waveplan"), today: today()};
  }
  function td(tr, text, cls) { var c = document.createElement("td"); c.textContent = text; if (cls) c.className = cls; tr.appendChild(c); return c; }
  function render() {
    var s = state(), rows = compute(s);
    root.querySelectorAll("[data-show]").forEach(function (e) {
      var k = e.getAttribute("data-show").split("="), v = String(val(k[0]));
      e.hidden = k.length > 1 ? v !== k[1] : v !== "true";
    });
    var tb = el("c-rows"); while (tb.firstChild) tb.removeChild(tb.firstChild);
    var nl = el("c-notes"); while (nl.firstChild) nl.removeChild(nl.firstChild);
    rows.forEach(function (r) {
      var tr = document.createElement("tr"); tr.setAttribute("data-vendor", r.id);
      var th = document.createElement("th"); th.scope = "row"; th.textContent = r.name; tr.appendChild(th);
      td(tr, r.plan); td(tr, money(r.base)); td(tr, money(r.users + r.addons)); td(tr, money(r.payroll));
      td(tr, money(r.total), "tot");
      td(tr, r.diff === null ? "\u2014" : (r.diff <= 0 ? money(-r.diff) + " less" : money(r.diff) + " more"), r.diff === null ? "" : (r.diff <= 0 ? "less" : "more"));
      tb.appendChild(tr);
      r.notes.forEach(function (n) { var li = document.createElement("li"); li.textContent = r.name + ": " + n; nl.appendChild(li); });
      if (r.promo !== undefined && r.promo !== null) { var li = document.createElement("li"); li.textContent = r.name + ": first year with the current new-customer offer would be about " + money(r.promo) + " (see the offer terms on the vendor's page; not used in the totals)."; nl.appendChild(li); }
    });
    el("c-summary").textContent = rows[0].total === null ? "Enter your QuickBooks Desktop renewal amount to compare." :
      "Your current setup: " + money(rows[0].total) + " a year at list prices, before tax.";
  }
  root.addEventListener("input", render); root.addEventListener("change", render);
  render();
  root.setAttribute("data-ready", "1");
})();

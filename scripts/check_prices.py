#!/usr/bin/env python3
"""Weekly refresh helper: fetch each official source page once (normal document
fetch, descriptive UA) and confirm every figure's evidence text still appears.
Prints PASS/FAIL per figure. It never edits prices.json: a person updates the
figures and the 'checked' date after reading the pages.
Usage: python3 scripts/check_prices.py            (live fetch)
       python3 scripts/check_prices.py --dir DIR  (offline: DIR/<source_id>.txt)"""
import html, json, re, sys, time, urllib.request, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
UA = "Mozilla/5.0 (books-cost-calculator price check; support@liteflow.app)"

def text_of(raw):
    s = re.sub(r'<(script|style|svg|nav|header|footer)\b.*?</\1>', '', raw, flags=re.S | re.I)
    t = re.sub(r'<[^>]+>', ' ', s)
    return html.unescape(re.sub(r'\s+', ' ', t))

def figures(d):
    for vid, v in d["vendors"].items():
        for group in ("plans", "addons", "payroll"):
            for item in v.get(group, []):
                if item.get("evidence"):
                    yield f'{vid}/{group}/{item["id"]}', item["source"], item["evidence"]
        if v.get("usersEvidence"):
            yield f"{vid}/users", v["usersSource"], v["usersEvidence"]
        if v.get("extraUser"):
            yield f"{vid}/extraUser", v["extraUser"]["source"], v["extraUser"]["evidence"]

def main():
    d = json.loads((ROOT / "src/prices.json").read_text())
    offline = sys.argv[2] if len(sys.argv) > 2 and sys.argv[1] == "--dir" else None
    cache, fails, retried = {}, 0, set()
    def load(sid):
        if offline:
            return (pathlib.Path(offline) / f"{sid}.txt").read_text()
        req = urllib.request.Request(d["sources"][sid]["url"], headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=40) as r:
                return text_of(r.read().decode("utf-8", "ignore"))
        except Exception as e:  # unreadable: report, never guess
            print(f"UNREADABLE {sid}: {e}")
            return ""
        finally:
            time.sleep(1)
    for fid, sid, ev in figures(d):
        if sid not in cache: cache[sid] = load(sid)
        ok = re.search(ev, cache[sid]) is not None
        if not ok and not offline and sid not in retried:  # pages sometimes serve a variant; re-read once, politely
            retried.add(sid); time.sleep(5); cache[sid] = load(sid)
            ok = re.search(ev, cache[sid]) is not None
        fails += not ok
        print(("PASS " if ok else "FAIL ") + fid + " <- " + sid)
    print(f"{'ALL PASS' if not fails else str(fails) + ' FAILED'} (prices.json checked {d['checked']})")
    sys.exit(1 if fails else 0)

if __name__ == "__main__":
    main()

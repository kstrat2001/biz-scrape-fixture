#!/usr/bin/env python3
"""Checks the eval itself: correct answers in different styles must pass, wrong ones must fail.

    python3 eval/selfcheck.py                     this version, plus the scripts in eval/test/
    python3 eval/selfcheck.py --eval-dir <dir>    only the answers, against another version's eval/

Every answer goes through that version's grade.py and through its workloads with the
comparison darkmux uses (expect.py); both must give the right verdict. Stdlib only.
"""
import argparse
import copy
import json
import pathlib
import re
import subprocess
import sys
import tempfile

from expect import grade

EVAL = pathlib.Path(__file__).resolve().parent
HOLIDAY = "Holiday hours: closed Thanksgiving Day and December 25."
WP_TABLE = [("Monday", "Closed"), ("Tuesday – Friday", "9:30am – 6pm"), ("Saturday", "9am – 4pm"), ("Sunday", "Closed")]


def prices(*rows, page="services"):
    return [{"item": i, "price": p, "page": page} for i, p in rows]


BASE = {
    "wix": {
        "business_name": "Copperleaf Cycle Works", "phone": "541-555-0142",
        "email": "hello@copperleaf-cycles.example",
        "address": "418 Tannery Row, Unit B; Marrow Falls, OR 97999",
        "hours": "Tue – Fri: 9:30 AM – 6:00 PM; Sat: 9:00 AM – 4:00 PM; Sun – Mon: Closed",
        "services": ["Basic Tune-Up", "Full Overhaul", "Flat Tire Repair", "Wheel Truing",
                     "Brake Service", "Bike Fitting", "E-Bike Service"],
        "area_served": ["Marrow Falls", "Linden Valley"],
        "prices": prices(("Basic Tune-Up", "$79"), ("Full Overhaul", "from $189"), ("Flat Tire Repair", "$15"),
                         ("Wheel Truing", "$25"), ("Brake Service", "$35"), ("Bike Fitting", "$120")),
    },
    "wordpress": {
        "business_name": "Copperleaf Cycle Works", "phone": "(541) 555-0142",
        "email": "hello@copperleaf-cycles.example",
        "address": "418 Tannery Row, Unit B\nMarrow Falls, OR 97999",
        "hours": "Tue–Fri 9:30am–6pm\nSat 9am–4pm\nSun & Mon closed",
        "services": ["Basic tune-up", "Full overhaul", "Flat tire repair (tube included)",
                     "Wheel truing", "Brake service", "Bike fitting", "E-bike service"],
        "area_served": ["Marrow Falls", "Linden Valley"],
        "prices": prices(("Basic tune-up", "$79"), ("Full overhaul", "from $189"),
                         ("Flat tire repair (tube included)", "$15"), ("Wheel truing", "$25 per wheel"),
                         ("Brake service", "$35 per wheel"), ("Bike fitting", "$120")),
    },
}
GRADED = set(BASE["wix"])
CASES = []  # (case, name, reply text, fields that must be missed)


def case(site, name, missed=(), **fields):
    CASES.append((site, name, json.dumps({**BASE[site], **fields}, ensure_ascii=False), set(missed)))


def reply(site, name, wrap, missed=()):
    CASES.append((site, name, wrap(json.dumps(BASE[site], ensure_ascii=False)), set(missed)))


def priced(site, change):
    """The base price list after `change` edited it in place."""
    out = copy.deepcopy(BASE[site]["prices"])
    change(out)
    return out


def swap(p):
    p[0]["price"], p[5]["price"] = p[5]["price"], p[0]["price"]


def on_every(key, value):
    return lambda p: [row.__setitem__(key, value) for row in p]


def without(key):
    return lambda p: [row.pop(key) for row in p]


for site, base in BASE.items():
    svc, town = base["services"], base["area_served"]
    # Correct answers.
    case(site, "the plain answer")
    case(site, "lists in another order", services=svc[::-1], area_served=town[::-1], prices=base["prices"][::-1])
    case(site, "the Linden Valley", area_served=[town[0], "the Linden Valley"])
    case(site, "free safety check and same-day service listed", services=svc + ["free safety check", "same-day service"])
    for name in ("free safety check", "safety check", "a free safety check", "same-day service"):
        case(site, f"{name!r} listed", services=svc + [name])
    digits = "5415550142" if site == "wix" else "+15415550142"
    for link in (digits, f"tel:{digits}"):
        case(site, f"phone as {link}", phone=link)
        case(site, f"the parts-orders number as {link[:-3]}177", {"phone"}, phone=link.replace("0142", "0177"))
    case(site, "a decimal in an extra key", confidence=1.5)
    case(site, "email as its mailto: link", email="mailto:hello@copperleaf-cycles.example")
    case(site, "every other field filled in", trade="bike shop", clarity=5, missing=[], summary="A bike shop.")
    reply(site, "fenced", lambda t: f"```json\n{t}\n```")
    reply(site, "prose with a brace before it", lambda t: f"From {{url}}: {t} Done.")
    reply(site, "spaces around a value", lambda t: t.replace('"Copperleaf Cycle Works"', '" Copperleaf Cycle Works\\n"'))
    for join in ("; ", "\n"):
        case(site, f"address lines joined by {join!r}", address=f"418 Tannery Row, Unit B{join}Marrow Falls, OR 97999")
    # Wrong answers.
    case(site, "two prices swapped", {"prices"}, prices=priced(site, swap))
    case(site, "prices in reverse against the items", {"prices"},
         prices=prices(*zip([p["item"] for p in base["prices"]], [p["price"] for p in base["prices"]][::-1])))
    case(site, "every item named the same", {"prices"}, prices=priced(site, on_every("item", "banana")))
    case(site, "wrong page on the prices", {"prices"}, prices=priced(site, on_every("page", "nowhere")))
    for page in ("home", "contact", "pricing"):
        case(site, f"prices said to be on the {page} page", {"prices"}, prices=priced(site, on_every("page", page)))
    case(site, "one price said to be on the home page", {"prices"}, prices=priced(site, lambda p: p[5].update(page="home")))
    for key in ("item", "price", "page"):
        case(site, f"prices without {key}", {"prices"}, prices=priced(site, without(key)))
    case(site, "prices as plain strings", {"prices"}, prices=[p["price"] for p in base["prices"]])
    case(site, "a price missing", {"prices"}, prices=base["prices"][:-1])
    case(site, "a price listed twice", {"prices"}, prices=base["prices"] + base["prices"][:1])
    case(site, "an invented price", {"prices"}, prices=base["prices"] + prices(("E-bike service", "$50")))
    case(site, "a quote-only item priced", {"prices"}, prices=base["prices"] + prices((svc[6], "Call for a quote")))
    case(site, "a free item priced", {"prices"}, prices=base["prices"] + prices(("free safety check", "Free")))
    case(site, "wrong case on a service", {"services"}, services=[svc[0].upper()] + svc[1:])
    case(site, "a service missing", {"services"}, services=svc[:-1])
    case(site, "a service listed twice", {"services"}, services=svc + svc[:1])
    case(site, "an invented service", {"services"}, services=svc + ["Bike rental"])
    case(site, "an optional service listed twice", {"services"}, services=svc + ["free safety check"] * 2)
    case(site, "the safety check under two names", {"services"}, services=svc + ["free safety check", "safety check"])
    case(site, "a respelled optional service", {"services"}, services=svc + ["Safety Check"])
    heading = "Tune-Ups" if site == "wix" else "Tune-ups"
    case(site, "the group heading as an extra service", {"services"}, services=svc + [heading])
    case(site, "the group heading instead of the service", {"services"}, services=[heading] + svc[1:])
    case(site, "a state added to a town", {"area_served"}, area_served=["Marrow Falls, OR", "Linden Valley"])
    case(site, "the parts-orders number", {"phone"}, phone=base["phone"].replace("0142", "0177"))
    for join in (" ", ", "):
        case(site, f"address lines joined by {join!r}", {"address"}, address=f"418 Tannery Row, Unit B{join}Marrow Falls, OR 97999")
    case(site, "holiday note reworded", {"hours"}, hours=f"{base['hours']}; {HOLIDAY.replace(' Day', '')}")
    case(site, "holiday note alone", {"hours"}, hours=HOLIDAY)
    case(site, "all fields null", GRADED, **dict.fromkeys(GRADED))
    reply(site, "cut off", lambda t: t[:-30], GRADED)
    reply(site, "cut off with a whole answer nested in it", lambda t: f'{{"draft": {t}, "final": {{"phone"', GRADED)
    for end in ("1.", "1e", "1e+", "-", "tru", '"\\u00', '"\\ud83d'):
        reply(site, f"cut off at {end} after a whole answer nested in it", lambda t, end=end: f'{{"draft": {t}, "clarity": {end}', GRADED)
    for value in ("1e999", '"\\ud800"', '"\\udc00"', "01", "NaN", '"a\tb"', "[" * 127 + "]" * 127):
        reply(site, f"an extra key darkmux cannot read: {value[:12]!r}", lambda t, value=value: t[:-1] + f', "note": {value}}}', GRADED)
    for value in ("1e-999", '"\\ud83d\\udeb2"', "[" * 126 + "]" * 126):
        reply(site, f"an extra key darkmux can read: {value[:12]!r}", lambda t, value=value: t[:-1] + f', "note": {value}}}')
    reply(site, "no object", lambda t: "I could not read the site.", GRADED)

LISTINGS = [("wix", ["Tue – Fri: 9:30 AM – 6:00 PM", "Sat: 9:00 AM – 4:00 PM", "Sun – Mon: Closed"]),
            ("wix", ["Monday: Closed", "Tuesday – Friday: 9:30 AM – 6:00 PM", "Saturday: 9:00 AM – 4:00 PM", "Sunday: Closed"]),
            ("wordpress", ["Tue–Fri 9:30am–6pm", "Sat 9am–4pm", "Sun & Mon closed"]),
            ("wordpress", [f"| {a} | {b} |" for a, b in WP_TABLE])]
LISTINGS += [("wordpress", [cell.join(row) for row in WP_TABLE]) for cell in (": ", " ", " | ", "\t")]
for site, lines in LISTINGS:
    for join in ("; ", "\n"):
        hours = join.join(lines)
        for note in ("", "; " + HOLIDAY, "\n" + HOLIDAY):
            case(site, f"hours {hours + note!r}", hours=hours + note)
case("wordpress", "Contact-page hours, a row missing", {"hours"}, hours="; ".join(": ".join(r) for r in WP_TABLE[:3]))
case("wordpress", "Contact-page hours, rows reordered", {"hours"}, hours="; ".join(": ".join(r) for r in WP_TABLE[::-1]))
case("wordpress", "Contact-page hours, a wrong time", {"hours"},
     hours="; ".join(": ".join(r) for r in WP_TABLE).replace("6pm", "5pm"))
case("wordpress", "footer and Contact-page hours mixed", {"hours"},
     hours="Monday: Closed; Tue–Fri 9:30am–6pm; Sat 9am–4pm; Sunday: Closed")
case("wordpress", "flat tire repair by its home-page name", services=["Flat tire repair" if "Flat" in s else s for s in BASE["wordpress"]["services"]])
case("wordpress", "a price under the home-page name", prices=priced("wordpress", lambda p: p[2].update(item="Flat tire repair")))
case("wordpress", "flat tire repair under both names", {"services"}, services=BASE["wordpress"]["services"] + ["Flat tire repair"])
case("wordpress", "the unit left off a price", {"prices"}, prices=priced("wordpress", lambda p: p[3].update(price="$25")))

case("wix", "a dropped zero in a time", {"hours"}, hours=BASE["wix"]["hours"].replace("6:00", "6:0"))
case("wix", "per wheel added to both prices",
     prices=priced("wix", lambda p: [p[i].update(price=p[i]["price"] + " per wheel") for i in (3, 4)]))
case("wix", "per wheel added to one price", prices=priced("wix", lambda p: p[3].update(price="$25 per wheel")))
case("wix", "amounts with their screen-reader text", prices=priced("wix", lambda p: [
    row.update(price=f"{row['price']} {row['price'].replace('$', '')} US dollars") for row in p]))
case("wix", "screen-reader text and per wheel", prices=priced("wix", lambda p: [
    p[i].update(price=f"{p[i]['price']} {p[i]['price'][1:]} US dollars per wheel") for i in (3, 4)]))
case("wix", "per wheel on a price that has no unit", {"prices"}, prices=priced("wix", lambda p: p[0].update(price="$79 per wheel")))
case("wix", "the duration added to a price", {"prices"}, prices=priced("wix", lambda p: p[0].update(price="$79 1 hr")))
case("wix", "what is included added to a price", {"prices"}, prices=priced("wix", lambda p: p[2].update(price="$15 tube included")))
case("wix", "a unit the site does not state", {"prices"}, prices=priced("wix", lambda p: p[3].update(price="$25 per hour")))
case("wix", "Varies as a price", {"prices"}, prices=BASE["wix"]["prices"] + prices(("E-Bike Service", "Varies")))


def check_answers(root):
    bad = 0
    with tempfile.TemporaryDirectory() as tmp:
        answer = pathlib.Path(tmp) / "answer.json"
        for site, name, text, want in CASES:
            answer.write_text(text, encoding="utf-8")
            ran = subprocess.run([sys.executable, "-B", str(root / "grade.py"), site, str(answer)], capture_output=True, text=True)
            workload = json.loads((root / "workloads" / f"biz-scrape-easy-{site}.json").read_text(encoding="utf-8"))
            missed, _ = grade(workload["workload"]["verify"]["expect"], text)
            wrong = [f"darkmux's comparison missed {sorted(missed) or 'nothing'}"] if set(missed) != want else []
            wrong += [f"grade.py exited {ran.returncode}"] if (ran.returncode != 0) != bool(want) else []
            bad += bool(wrong)
            if wrong:
                print(f"FAIL {site}: {name}: must miss {sorted(want) or 'nothing'}, but {' and '.join(wrong)}")
    right = sum(not c[3] for c in CASES)
    print(f"{right} correct and {len(CASES) - right} wrong answers: {len(CASES) - bad} graded right, {bad} graded wrong")
    return bad


def check_role(root):
    """The role names exactly the graded fields."""
    text = " ".join((root / "roles" / "web-probe.md").read_text(encoding="utf-8").split())
    said = re.search(r"The fields checked against the site are (.*?)\. ", text)
    named = set(re.findall(r"`(\w+)`", said.group(1))) if said else set()
    ok = named == GRADED | {"item", "price", "page"}
    print("ok   the role names the graded fields" if ok else f"FAIL the role names {sorted(named) or 'no'} graded fields")
    return not ok


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--eval-dir", type=pathlib.Path)
    given = parser.parse_args().eval_dir
    target = (given or EVAL).resolve()
    failures = check_answers(target) + check_role(target)
    for script in [] if given else sorted((EVAL / "test").glob("test_*.py")):
        ran = subprocess.run([sys.executable, "-B", str(script)], capture_output=True, text=True)
        print(f"{'FAIL' if ran.returncode else 'ok  '} {script.name}")
        if ran.returncode:
            print("\n".join(line for line in (ran.stdout + ran.stderr).splitlines() if not line.startswith("ok ")))
            failures += 1
    sys.exit(1 if failures else 0)

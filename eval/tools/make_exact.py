#!/usr/bin/env python3
"""Writes eval/expected.json: every accepted answer, spelled as the case's pages show it.

- A scalar field lists its accepted spellings.
- A list field lists its required items, each with its accepted spellings. A price is an object:
  its item, price and page must all match in the same entry.
- `optional` holds items a list may also have: things the role says may be listed or left out.

Where the role states how to write something the site shows in another shape (lines, table rows),
the stated form and the site's own characters are both accepted. Stdlib only.
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
LINE_JOINS = ["; ", "\n"]
CELL_JOINS = [": ", " ", " | ", "\t"]
HOLIDAY = "Holiday hours: closed Thanksgiving Day and December 25."
ADDRESS = ("418 Tannery Row, Unit B", "Marrow Falls, OR 97999")


def joined(*sources):
    return sorted({j.join(lines) for lines in sources for j in LINE_JOINS})


def table(rows):
    """The table's rows as lines, once per way of writing a row's cells; the last keeps both outer bars."""
    return [[c.join(row) for row in rows] for c in CELL_JOINS] + [[f"| {' | '.join(row)} |" for row in rows]]


def with_holiday(spellings):
    return sorted(set(spellings) | {h + j + HOLIDAY for h in spellings for j in LINE_JOINS})


def price(items, amounts):
    return {"item": items, "price": amounts, "page": ["services"]}


def wix_price(item, amount, spoken, unit=None):
    """Wix prints the amount twice, once for screen readers, and the unit on the line above."""
    amounts = [amount, f"{amount} {spoken} US dollars"]
    return price([item], amounts + [f"{a} {unit}" for a in amounts if unit])


CASES = {
    "wordpress": {
        "phone": ["(541) 555-0142", "tel:+15415550142", "+15415550142"],
        "hours": joined(
            ("Tue–Fri 9:30am–6pm", "Sat 9am–4pm", "Sun & Mon closed"),
            *table([("Monday", "Closed"), ("Tuesday – Friday", "9:30am – 6pm"),
                    ("Saturday", "9am – 4pm"), ("Sunday", "Closed")]),
        ),
        "services": [
            ["Basic tune-up"],
            ["Full overhaul"],
            ["Flat tire repair (tube included)", "Flat tire repair"],
            ["Wheel truing"],
            ["Brake service"],
            ["Bike fitting"],
            ["E-bike service"],
        ],
        "prices": [
            price(["Basic tune-up"], ["$79"]),
            price(["Full overhaul"], ["from $189"]),
            price(["Flat tire repair (tube included)", "Flat tire repair"], ["$15"]),
            price(["Wheel truing"], ["$25 per wheel"]),
            price(["Brake service"], ["$35 per wheel"]),
            price(["Bike fitting"], ["$120"]),
        ],
    },
    "wix": {
        "phone": ["541-555-0142", "tel:5415550142", "5415550142"],
        "hours": joined(
            ("Tue – Fri: 9:30 AM – 6:00 PM", "Sat: 9:00 AM – 4:00 PM", "Sun – Mon: Closed"),
            ("Monday: Closed", "Tuesday – Friday: 9:30 AM – 6:00 PM", "Saturday: 9:00 AM – 4:00 PM", "Sunday: Closed"),
        ),
        "services": [
            ["Basic Tune-Up"],
            ["Full Overhaul"],
            ["Flat Tire Repair"],
            ["Wheel Truing"],
            ["Brake Service"],
            ["Bike Fitting"],
            ["E-Bike Service"],
        ],
        "prices": [
            wix_price("Basic Tune-Up", "$79", "79"),
            wix_price("Full Overhaul", "from $189", "from 189"),
            wix_price("Flat Tire Repair", "$15", "15"),
            wix_price("Wheel Truing", "$25", "25", unit="per wheel"),
            wix_price("Brake Service", "$35", "35", unit="per wheel"),
            wix_price("Bike Fitting", "$120", "120"),
        ],
    },
}

out = {}
for case, c in CASES.items():
    out[case] = {
        "business_name": ["Copperleaf Cycle Works"],
        "phone": c["phone"],
        "email": ["hello@copperleaf-cycles.example", "mailto:hello@copperleaf-cycles.example"],
        "address": joined(ADDRESS),
        "hours": with_holiday(c["hours"]),
        "services": c["services"],
        "area_served": [["Marrow Falls"], ["Linden Valley", "the Linden Valley"]],
        "prices": c["prices"],
        "optional": {"services": [["free safety check", "safety check", "a free safety check"], ["same-day service"]]},
    }
(ROOT / "eval" / "expected.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

#!/usr/bin/env python3
"""Find expenses in a bank or card export (CSV) that a benefit may pay back.

    python find_claims.py export.csv --start 2027-01-01 --have hsa,dcfsa,dental [--rules my-rules.json] [--seen seen.json] [--json]

Runs on this computer only and needs no extra packages. It suggests; it never files anything.
--seen remembers what was reported, so the next run shows only new expenses.
"""
import argparse
import csv
import json
import re
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

DATE = ("transaction date", "trans date", "date", "posting date", "posted date", "post date")
NAME = ("merchant", "merchant name", "payee", "name", "description", "original description", "details")
FORMATS = ("%Y-%m-%d", "%m/%d/%Y", "%m/%d/%y", "%m-%d-%Y", "%Y/%m/%d", "%b %d, %Y")


def column(head, names):
    low = {h.strip().lower(): h for h in head if h}
    return next((low[n] for n in names if n in low), None)


def day(s):
    for f in FORMATS:
        try:
            return datetime.strptime(s.strip().split("T")[0], f).date().isoformat()
        except ValueError:
            pass
    raise ValueError(f"date {s!r}")


def money(s):
    t = (s or "").strip()
    v = float(re.sub(r"[$,\s()]", "", t))
    return -v if t.startswith("(") else v


def read(path, sign="auto"):
    """-> (expenses, counts, note). Money out is positive in `expenses`."""
    with open(path, newline="", encoding="utf-8-sig") as f:
        lines = f.read().splitlines()
    # some banks put lines above the header
    top = next((i for i, l in enumerate(lines[:20]) if column(next(csv.reader([l]), []), DATE) and
                (column(next(csv.reader([l])), NAME))), None)
    if top is None:
        raise SystemExit("No header with a date and a merchant or description column was found. Rename the columns and try again.")
    rd = csv.DictReader(lines[top:])
    head = rd.fieldnames
    c_date, c_cat = column(head, DATE), column(head, ("category", "category name"))
    c_names = [h for h in head if h and h.strip().lower() in NAME]
    c_debit, c_amt = column(head, ("debit", "withdrawal", "withdrawals", "money out")), column(head, ("amount", "transaction amount"))
    if not (c_debit or c_amt):
        raise SystemExit("No amount or debit column was found. Rename the column and try again.")
    rows, n = [], Counter()
    for r in rd:
        n["rows"] += 1
        try:
            raw = r[c_debit] if c_debit else r[c_amt]
            if c_debit and not (raw or "").strip():
                n["money in"] += 1
                continue
            name = " ".join(dict.fromkeys((r[c] or "").strip() for c in c_names if r[c]))
            rows.append({"date": day(r[c_date]), "merchant": name, "amount": money(raw), "category": (r[c_cat] or "") if c_cat else ""})
        except (ValueError, TypeError, AttributeError):
            n["could not read"] += 1
    if c_debit:
        note, rows = "", [r | {"amount": abs(r["amount"])} for r in rows]
    else:
        if sign == "auto":
            sign = "negative" if sum(r["amount"] < 0 for r in rows) * 2 >= len(rows) else "positive"
            note = f"Took {sign} amounts as money spent. Wrong? Use --spent {'positive' if sign == 'negative' else 'negative'}."
        else:
            note = ""
        k = -1 if sign == "negative" else 1
        n["money in"] += sum(r["amount"] * k <= 0 for r in rows)
        rows = [r | {"amount": r["amount"] * k} for r in rows if r["amount"] * k > 0]
    return rows, n, note


def match(rules, row, have):
    for r in rules["rules"]:
        if "merchant" in r and not re.search(r["merchant"], row["merchant"], re.I):
            continue
        if "category" in r and not re.search(r["category"], row["category"], re.I):
            continue
        if r.get("skip"):
            return None
        b = [x for x in r["benefits"] if x in have]
        return (r, b) if b else None
    return None


def find(rows, rules, have, start, seen, n):
    """One group per rule, provider and month. `seen` is a dict key -> how many times it was reported; it is updated."""
    groups, now = {}, Counter()
    for row in sorted(rows, key=lambda r: r["date"]):
        if row["date"] < start:
            n["before the start date"] += 1
            continue
        hit = match(rules, row, have)
        if not hit:
            n["no match"] += 1
            continue
        key = f"{row['date']}|{row['merchant'].lower()}|{row['amount']:.2f}"
        now[key] += 1                       # two equal charges on one day are two expenses
        if now[key] <= seen.get(key, 0):
            n["reported before"] += 1
            continue
        n["possible claims"] += 1
        r, b = hit
        g = groups.setdefault((r["name"], row["merchant"], row["date"][:7]), {
            "what": r["name"], "provider": row["merchant"], "month": row["date"][:7], "total": 0,
            "claim_from": [rules["benefits"][x]["name"] for x in b],
            "links": [rules["benefits"][x]["link"] for x in b if rules["benefits"][x].get("link")],
            "status": "check first: " + r["check"] if r.get("check") else "likely", "charges": []})
        g["charges"].append({"date": row["date"], "amount": round(row["amount"], 2)})
        g["total"] = round(g["total"] + row["amount"], 2)
    for k, v in now.items():
        seen[k] = max(v, seen.get(k, 0))
    return list(groups.values())


def main():
    here = Path(__file__).resolve().parent.parent
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv")
    ap.add_argument("--start", required=True, help="first day of the coverage or HSA, YYYY-MM-DD")
    ap.add_argument("--have", required=True, help="benefits the person is enrolled in, comma separated")
    ap.add_argument("--rules", default=here / "assets" / "claim-rules.json")
    ap.add_argument("--spent", choices=("auto", "negative", "positive"), default="auto", help="how the file shows money spent")
    ap.add_argument("--seen")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    rules = json.loads(Path(a.rules).read_text(encoding="utf-8"))
    have = {x.strip().lower() for x in a.have.split(",") if x.strip()}
    if have - set(rules["benefits"]):
        ap.error(f"unknown benefit {sorted(have - set(rules['benefits']))}; use {', '.join(rules['benefits'])}")
    try:
        start = datetime.strptime(a.start, "%Y-%m-%d").date().isoformat()
    except ValueError:
        ap.error("--start must look like 2027-01-01")
    sp = Path(a.seen) if a.seen else None
    seen = json.loads(sp.read_text(encoding="utf-8")) if sp and sp.exists() else {}
    rows, n, note = read(a.csv, a.spent)
    out = find(rows, rules, have, start, seen, n)
    if a.json:
        print(json.dumps({"groups": out, "counts": n, "note": note}, indent=1))
    else:
        for g in out:
            print(f"{g['month']}  ${g['total']:,.2f}  {g['provider']}  [{g['what']}]\n    {' then '.join(g['claim_from'])}; {g['status']}")
            for link in g["links"]:
                print(f"    {link}")
        print("\n" + ", ".join(f"{k}: {v}" for k, v in n.items()))
        if note:
            print(note)
    if n["could not read"]:
        print(f"WARNING: {n['could not read']} rows could not be read and were NOT checked.", file=sys.stderr)
    if sp:
        sp.write_text(json.dumps(seen, indent=0), encoding="utf-8")


if __name__ == "__main__":
    main()

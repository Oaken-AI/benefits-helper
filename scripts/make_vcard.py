#!/usr/bin/env python3
"""Make one phone contacts file (vCard 3.0, iPhone and Android) from a JSON list.

    python make_vcard.py contacts.json benefits-contacts.vcf

[{"name": "Example Dental", "role": "Dental insurance", "company": true, "note": "Group plan",
  "phones": [{"label": "Customer service", "number": "800-555-0100", "ext": "109"}],
  "fax": "800-555-0101", "emails": ["help@example.com"],
  "links": [{"label": "Member login", "url": "https://example.com"}],
  "address": {"street": "1 Main St, Suite 2", "city": "Town", "state": "KS", "zip": "66000"}}]

For a person: "company": false (the default), and "org" for where they work. Only name is required.
"""
import json
import re
import sys
from pathlib import Path


def esc(s):
    return re.sub(r"([\\,;])", r"\\\1", str(s).strip()).replace("\n", "\\n")


def tel(s, ext=None):
    d = re.sub(r"\D", "", str(s))
    if len(d) == 11 and d[0] == "1":
        d = d[1:]
    if len(d) != 10:
        raise SystemExit(f"Not a 10-digit US phone number: {s!r}. Nothing was written.")
    return "+1" + d + (f",{re.sub(r'[^0-9]', '', str(ext))}" if ext else "")


def card(c):
    name = esc(c["name"])
    if c.get("company"):
        n, org = name + ";;;;", name        # phones show ORG as the name of a company card
    else:
        first, _, last = str(c["name"]).strip().rpartition(" ")
        n, org = f"{esc(last)};{esc(first)};;;", esc(c.get("org", ""))
    out = ["BEGIN:VCARD", "VERSION:3.0", f"FN:{name}", f"N:{n}"]
    if org:
        out.append(f"ORG:{org}")
    if c.get("company"):
        out.append("X-ABShowAs:COMPANY")
    elif c.get("role"):
        out.append(f"TITLE:{esc(c['role'])}")
    note = ". ".join(x for x in ((c.get("role") if c.get("company") else ""), c.get("note")) if x)
    if note:
        out.append(f"NOTE:{esc(note)}")
    k = 0

    def add(line, label=None):
        nonlocal k
        k += 1
        out.append(f"item{k}.{line}" if label else line)
        if label:
            out.append(f"item{k}.X-ABLabel:{esc(label)}")
    for p in c.get("phones", []):
        add("TEL;TYPE=WORK,VOICE:" + tel(p["number"], p.get("ext")), p.get("label"))
    if c.get("fax"):
        add("TEL;TYPE=WORK,FAX:" + tel(c["fax"]))
    for e in c.get("emails", []):
        add("EMAIL;TYPE=INTERNET,WORK:" + e.strip())
    for u in c.get("links", []):
        add("URL;TYPE=WORK:" + (u["url"] if "://" in u["url"] else "https://" + u["url"]), u.get("label"))
    a = c.get("address")
    if a:
        add(f"ADR;TYPE=WORK:;;{esc(a['street'])};{esc(a['city'])};{esc(a['state'])};{esc(a['zip'])};USA")
    return out + ["END:VCARD"]


def main():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    people = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    lines = [x for c in people for x in card(c)]
    Path(sys.argv[2]).write_bytes(("\r\n".join(lines) + "\r\n").encode("utf-8"))
    print(f"{len(people)} contacts written to {sys.argv[2]}")


if __name__ == "__main__":
    main()

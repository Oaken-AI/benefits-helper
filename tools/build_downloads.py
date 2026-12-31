#!/usr/bin/env python3
"""Make the download files from this repo, the same bytes every time, so anyone can rebuild and compare.

    python tools/build_downloads.py [output folder, default: dist]

benefits-helper.zip         skill in its own folder: Claude, Codex, Copilot, Cursor, Gemini CLI
benefits-helper-gemini.zip  the same files with SKILL.md at the top, as the Gemini app wants it
benefits-helper-instructions.md  one text to paste, for assistants without skills
SHA256SUMS.txt              checksums of the three
"""
import hashlib
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILES = ["SKILL.md", "LICENSE", "assets/claim-rules.json", "assets/profile-template.md", "references/rules.md",
         "assets/memory-template.md", "assets/time-table.json", "scripts/find_claims.py", "scripts/make_vcard.py", "scripts/time_saved.py"]


def data(name):
    return (ROOT / name).read_bytes().replace(b"\r\n", b"\n")     # same bytes on Windows, Mac and Linux


def pack(path, prefix):
    with zipfile.ZipFile(path, "w", zipfile.ZIP_STORED) as z:
        for f in FILES:
            i = zipfile.ZipInfo(prefix + f, (2026, 1, 1, 0, 0, 0))
            i.create_system, i.external_attr = 3, 0o644 << 16
            z.writestr(i, data(f))


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "dist"
    out.mkdir(parents=True, exist_ok=True)
    pack(out / "benefits-helper.zip", "benefits-helper/")
    pack(out / "benefits-helper-gemini.zip", "")
    (out / "benefits-helper-instructions.md").write_bytes(data("portable/benefits-helper-instructions.md"))
    names = ["benefits-helper.zip", "benefits-helper-gemini.zip", "benefits-helper-instructions.md"]
    sums = "".join(f"{hashlib.sha256((out / n).read_bytes()).hexdigest()}  {n}\n" for n in names)
    (out / "SHA256SUMS.txt").write_bytes(sums.encode())
    print(sums, end="")


if __name__ == "__main__":
    main()

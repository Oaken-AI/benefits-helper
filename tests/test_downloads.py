"""The downloads must install where the README says, and the pasted text must fit the 8,000 characters
that ChatGPT and Microsoft 365 Copilot accept."""
import re
import subprocess
import sys
import zipfile
from pathlib import Path

K = Path(__file__).resolve().parents[1]
TEXT = (K / "portable/benefits-helper-instructions.md").read_text(encoding="utf-8")


def build(out):
    subprocess.run([sys.executable, K / "tools/build_downloads.py", out], check=True, capture_output=True)
    return {p.name: p.read_bytes() for p in out.iterdir()}


def test_zip_layouts_and_same_bytes_every_time(tmp_path):
    a, b = build(tmp_path / "a"), build(tmp_path / "b")
    assert a == b and len(a) == 4
    skill = set(zipfile.ZipFile(tmp_path / "a/benefits-helper.zip").namelist())
    flat = set(zipfile.ZipFile(tmp_path / "a/benefits-helper-gemini.zip").namelist())
    assert "benefits-helper/SKILL.md" in skill and "SKILL.md" in flat
    assert skill == {"benefits-helper/" + n for n in flat}
    for link in re.findall(r"\]\(((?:assets|references)/[^)]+)\)", (K / "SKILL.md").read_text(encoding="utf-8")):
        assert link in flat                                        # nothing SKILL.md points at is missing


def test_paste_version_fits_and_needs_no_files():
    assert len(TEXT) <= 7900
    assert "scripts/" not in TEXT and "references/" not in TEXT


def test_paste_version_keeps_every_safety_rule():
    for must in ("Offered is not enrolled", "Show conflicts", "Social Security", "without the user's yes",
                 "after the HSA was established", "under 13", "Never twice"):
        assert must in TEXT, must

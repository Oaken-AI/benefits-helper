"""The time claimed must be defensible, and the coffee line must stay rare and easy to stop."""
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path

import pytest

K = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(K / "scripts"))
import time_saved as t  # noqa: E402

D = date(2027, 1, 10)


def hours(h):
    return {"minutes": h * 60 - 14, "tasks": 1, "log": []}      # one call list (15 - 1 minutes) reaches h hours


def test_minutes_come_from_the_table_less_the_users_own_time():
    d = {"minutes": 0, "tasks": 0}
    assert t.add(d, "x", {"open_site": 1, "look_up_rule": 1}, today=D) == ["Estimated time saved: about 8 minutes."]
    assert d["minutes"] == 1 + 8 - 1


def test_tiny_tasks_say_nothing():
    assert t.add({"minutes": 0, "tasks": 0}, "x", {"open_site": 1}, today=D) == []


def test_made_up_steps_are_refused():
    with pytest.raises(ValueError):
        t.add({"minutes": 0, "tasks": 0}, "x", {"saved_your_life": 1}, today=D)


def test_coffee_shows_once_per_milestone_with_direct_link():
    d = hours(42)
    out = t.add(d, "x", {"write_call_list": 1}, today=D)
    assert "You've saved about 42 hours using this tool" in out[-1] and "https://donate.stripe.com/" in out[-1]
    assert not any("coffee" in x for x in t.add(d, "x", {"write_call_list": 1}, today=D + timedelta(days=90)))


def test_coffee_waits_a_month_and_never_shows_when_urgent_or_turned_off():
    d = hours(15) | {"coffee_mark": 5, "coffee_date": (D - timedelta(days=5)).isoformat()}
    assert "coffee" not in str(t.add(d, "x", {"write_call_list": 1}, today=D))
    assert "coffee" in str(t.add(d, "x", {"write_call_list": 1}, today=D + timedelta(days=40)))
    d = hours(5)
    assert "coffee" not in str(t.add(d, "x", {"write_call_list": 1}, urgent=True, today=D))
    assert "coffee" in str(t.add(d, "x", {"open_site": 1}, today=D))            # held back, not lost
    assert "coffee" not in str(t.add(hours(80) | {"coffee_off": True}, "x", {"write_call_list": 1}, today=D))


def test_below_five_hours_no_coffee_and_total_every_ten_tasks():
    d = {"minutes": 0, "tasks": 0}
    out = [t.add(d, "x", {"find_in_document": 1}, today=D) for _ in range(20)]
    assert "coffee" not in str(out) and [i for i, o in enumerate(out, 1) if len(o) == 2] == [10, 20]


def test_command_line_keeps_the_total_and_can_be_switched_off(tmp_path):
    f = tmp_path / "t.json"
    run = lambda *a: subprocess.run([sys.executable, K / "scripts/time_saved.py", *a], capture_output=True, text=True)
    run("add", f, "Receipt", "look_up_rule=1")
    run("add", f, "Bad", "nonsense=1")
    assert "7 minutes saved over 1 tasks" in run("show", f).stdout
    run("off", f)
    assert run("add", f, "Receipt", "look_up_rule=1").stdout.strip() == "" and "over 1 tasks" in run("show", f).stdout

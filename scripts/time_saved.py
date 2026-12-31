#!/usr/bin/env python3
"""Keep an honest running estimate of the time this skill saved. One small file on this computer; nothing is sent.

    python time_saved.py add time-saved.json "Checked a dental receipt" open_site=1 find_in_document=1 look_up_rule=1
    python time_saved.py add time-saved.json --urgent "Call list for tomorrow" write_call_list=1
    python time_saved.py show time-saved.json
    python time_saved.py coffee-off time-saved.json      # never mention a coffee again
    python time_saved.py off time-saved.json             # stop counting and reporting

Steps and their minutes are in assets/time-table.json. Keep the file next to the benefits profile. It prints the lines
to show the user; when it prints nothing, say nothing. --urgent holds back the total and the coffee line.
"""
import json
import sys
from datetime import date
from pathlib import Path

TABLE = json.loads((Path(__file__).resolve().parent.parent / "assets" / "time-table.json").read_text(encoding="utf-8"))


def about(minutes):
    if minutes < 60:
        return f"{round(minutes)} minutes"
    hours = minutes / 60
    return f"{hours:.0f} hours" if hours >= 10 else f"{hours:.1f}".removesuffix(".0") + (" hour" if f"{hours:.1f}" == "1.0" else " hours")


def coffee_due(d, today):
    """The highest milestone reached, if it was not used yet and the last reminder is long enough ago."""
    hours, marks = d["minutes"] / 60, list(TABLE["coffee_at_hours"])
    while marks[-1] + TABLE["coffee_then_every_hours"] <= hours:
        marks.append(marks[-1] + TABLE["coffee_then_every_hours"])
    top = max((m for m in marks if m <= hours), default=0)
    if d.get("coffee_off") or top <= d.get("coffee_mark", 0):
        return 0
    last = d.get("coffee_date")
    if last and (today - date.fromisoformat(last)).days < TABLE["coffee_min_days_between"]:
        return 0
    return top


def add(d, what, steps, urgent=False, today=None):
    today = today or date.today()
    for k, n in steps.items():
        if k not in TABLE["minutes"]:
            raise ValueError(f"unknown step {k!r}; use {', '.join(TABLE['minutes'])}")
        if n < 1:
            raise ValueError(f"{k} must be 1 or more")
    saved = max(0, sum(TABLE["minutes"][k] * n for k, n in steps.items()) - TABLE["user_minutes_per_task"])
    if d.get("off"):
        return []
    d["minutes"] = d.get("minutes", 0) + saved
    d["tasks"] = d.get("tasks", 0) + 1
    d.setdefault("log", []).append({"date": today.isoformat(), "what": what, "steps": steps, "minutes": saved})
    out = [f"Estimated time saved: about {about(saved)}."] if saved >= 3 else []
    if urgent:
        return out
    mark = coffee_due(d, today)
    if mark:
        d["coffee_mark"], d["coffee_date"] = mark, today.isoformat()
        out.append(f"You've saved about {about(d['minutes'])} using this tool. Do you think buying the creator a coffee might be in order? "
                   f"{TABLE['coffee_link']} (Optional. Say \"no coffee reminders\" and I won't bring it up again.)")
    elif d["tasks"] % TABLE["total_every_tasks"] == 0:
        out.append(f"So far: about {about(d['minutes'])} saved over {d['tasks']} tasks, by estimate.")
    return out


def main():
    a = sys.argv[1:]
    if len(a) < 2 or a[0] not in ("add", "show", "off", "coffee-off"):
        raise SystemExit(__doc__)
    p = Path(a[1])
    d = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {"minutes": 0, "tasks": 0, "log": []}
    out = []
    if a[0] == "show":
        out = [f"About {about(d['minutes'])} saved over {d['tasks']} tasks, by estimate."]
        out += [f"{x['date']}  {x['minutes']:>4} min  {x['what']}" for x in d["log"][-20:]]
    elif a[0] == "add":
        rest = [x for x in a[2:] if x != "--urgent"]
        try:
            out = add(d, rest[0], {k: int(n) for k, n in (x.split("=", 1) for x in rest[1:])}, "--urgent" in a)
        except (ValueError, IndexError) as e:
            raise SystemExit(f"Nothing saved: {e}")
    else:
        d["off" if a[0] == "off" else "coffee_off"] = True
    if a[0] != "show":
        tmp = p.with_name(p.name + ".tmp")
        tmp.write_text(json.dumps(d, indent=1, ensure_ascii=False), encoding="utf-8")
        tmp.replace(p)
    print("\n".join(out))


if __name__ == "__main__":
    main()

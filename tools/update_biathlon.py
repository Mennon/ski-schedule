"""Rewrite the biathlon entries of RACES in data.js from the IBU datacenter.

Usage: python tools/update_biathlon.py [--season 2627] [--check]

Only "biathlon|<start>" entries in window.RACES are replaced. EVENTS and the
cross-country entries are left as they are. An IBU stage is matched to the
EVENTS entry whose date range contains its races; stages without a match are
reported and skipped, never added.

--check exits with code 1 if data.js would change, without writing it.
"""
import argparse
import json
import re
import sys
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import biathlonresults as br

DATA_JS = Path(__file__).resolve().parent.parent / "data.js"
STOCKHOLM = ZoneInfo("Europe/Stockholm")

FORMATS = [
    (r"Single Mixed Relay", "Singelmixstafett"),
    (r"Mixed Relay", "Mixstafett"),
    (r"Short Individual", "kort distans"),
    (r"Individual", "distans"),
    (r"Sprint", "sprint"),
    (r"Pursuit", "jaktstart"),
    (r"Mass Start", "masstart"),
    (r"Relay", "stafett"),
]


def season_id(today: date) -> str:
    """IBU season id, e.g. "2627" for 2026/27. A season starts in July."""
    y = today.year if today.month >= 7 else today.year - 1
    return f"{y % 100:02d}{(y + 1) % 100:02d}"


def swedish_label(desc: str) -> str:
    """'Women's 7.5km Sprint' -> 'D 7,5 km sprint'. Unknown formats keep the IBU text."""
    gender = "H " if desc.startswith("Men") else "D " if desc.startswith("Women") else ""
    fmt = next((sv for en, sv in FORMATS if re.search(en, desc)), None)
    if fmt is None:
        print(f"warning: unknown race format, keeping IBU text: {desc}", file=sys.stderr)
        return desc
    if fmt.startswith(("Singel", "Mix")):
        return fmt
    dist = re.search(r"(\d+x)?(\d+(?:\.\d+)?)\s*km", desc)
    dist_sv = ""
    if dist:
        dist_sv = (dist.group(1) or "").replace("x", "×") + dist.group(2).replace(".", ",") + " km "
    return f"{gender}{dist_sv}{fmt}".strip()


def local(start_time: str):
    t = datetime.fromisoformat(start_time.replace("Z", "+00:00")).astimezone(STOCKHOLM)
    return t.strftime("%Y-%m-%d"), f"{t.hour}.{t.minute:02d}"


def fetch_races(season: str):
    """[(date, time, label)] per IBU stage, World Cup and championships."""
    stages = []
    for ev in br.events(season, level=br.consts.LevelType.BMW_IBU_WC):
        races = []
        for r in br.competitions(ev["EventId"]):
            if not r.get("StartTime"):
                continue
            if "cancel" in str(r.get("StatusText") or "").lower():
                continue
            d, t = local(r["StartTime"])
            races.append([d, t, swedish_label(r.get("ShortDescription") or "")])
        races.sort(key=lambda x: (x[0], float(x[1])))
        stages.append((ev.get("ShortDescription"), races))
    return stages


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--season", default=season_id(date.today()))
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    text = DATA_JS.read_text(encoding="utf-8")
    events = re.findall(
        r'sport:\s*"biathlon".*?start:\s*"([\d-]+)",\s*end:\s*"([\d-]+)"', text
    )
    stages = fetch_races(args.season)
    if not stages:
        print("error: IBU returned no stages, data.js left unchanged", file=sys.stderr)
        return 2

    generated = {}
    for name, races in stages:
        if not races:
            continue
        first, last = races[0][0], races[-1][0]
        match = next((s for s, e in events if s <= first and last <= e), None)
        if match is None:
            print(f"warning: no EVENTS entry covers {name} {first}..{last}, skipped", file=sys.stderr)
            continue
        generated[match] = races

    # Rebuild the RACES block: keep comments and non-biathlon entries in place,
    # put the generated biathlon entries where the first biathlon entry was.
    m = re.search(r"window\.RACES\s*=\s*\{\n(.*?)\n\};", text, re.S)
    if not m:
        print("error: window.RACES block not found in data.js", file=sys.stderr)
        return 2
    lines, inserted = [], False
    new_entries = [
        f'  "biathlon|{start}": {json.dumps(races, ensure_ascii=False, separators=(",", ":"))}'
        for start, races in sorted(generated.items())
    ]
    for line in m.group(1).split("\n"):
        if line.lstrip().startswith('"biathlon|'):
            if not inserted:
                lines += new_entries
                inserted = True
            continue
        lines.append(line.rstrip(","))
    if not inserted:
        lines = new_entries + lines
    entry_idx = [i for i, l in enumerate(lines) if l.lstrip().startswith('"')]
    for i in entry_idx[:-1]:
        lines[i] += ","
    new_text = text[: m.start(1)] + "\n".join(lines) + text[m.end(1):]

    if new_text == text:
        print("data.js is up to date")
        return 0
    if args.check:
        print("data.js would change")
        return 1
    new_text = re.sub(
        r'window\.UPDATED\s*=\s*"[\d-]+"', f'window.UPDATED = "{date.today().isoformat()}"', new_text
    )
    DATA_JS.write_text(new_text, encoding="utf-8", newline="\n")
    print(f"data.js updated: {len(generated)} biathlon competitions")
    return 0


if __name__ == "__main__":
    sys.exit(main())

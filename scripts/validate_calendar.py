"""Reject malformed, empty or stale candidate collection feeds before publication."""

import re
import sys
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Optional


def validate(path: Path, today: Optional[date] = None) -> int:
    today = today if today is not None else date.today()
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0] != "BEGIN:VCALENDAR" or lines[-1] != "END:VCALENDAR":
        raise ValueError("Missing calendar envelope")
    if lines.count("VERSION:2.0") != 1:
        raise ValueError("Missing calendar version")
    event = None
    seen = set()
    for line in lines[1:-1]:
        if line == "BEGIN:VEVENT" and event is None:
            event = {}
        elif line == "END:VEVENT" and event is not None:
            if not all(event.get(k) for k in ("UID", "SUMMARY", "DTSTART", "DTEND", "DTSTAMP")):
                raise ValueError("Missing required collection event field")
            if event["UID"] in seen:
                raise ValueError("Duplicate collection event UID")
            seen.add(event["UID"])
            for key in ("DTSTART", "DTEND"):
                if not re.fullmatch(r"[0-9]{8}", event[key]):
                    raise ValueError("Invalid all-day collection date")
            start = datetime.strptime(event["DTSTART"], "%Y%m%d").date()
            end = datetime.strptime(event["DTEND"], "%Y%m%d").date()
            if start < today or end != start + timedelta(days=1):
                raise ValueError("Past collection or invalid all-day duration")
            datetime.strptime(event["DTSTAMP"], "%Y%m%dT%H%M%SZ")
            event = None
        elif line.startswith(("BEGIN:", "END:")):
            raise ValueError("Unexpected calendar component boundary")
        elif event is not None:
            field, sep, value = line.partition(":")
            if not sep:
                raise ValueError("Invalid collection event field")
            key = field.split(";", 1)[0]
            if key in event:
                raise ValueError("Duplicate collection event field")
            if key in ("DTSTART", "DTEND") and field != f"{key};VALUE=DATE":
                raise ValueError("Expected all-day collection date")
            event[key] = value
    if event is not None or not seen:
        raise ValueError("Calendar has no complete collection events")
    return len(seen)


if __name__ == "__main__":
    try:
        count = validate(Path(sys.argv[1]))
    except (OSError, ValueError) as exc:
        sys.exit(f"Collection calendar validation failed: {exc}")
    print(f"Validated {count} upcoming collection event(s)")

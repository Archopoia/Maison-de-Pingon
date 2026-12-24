#!/usr/bin/env python3
"""Fail if a family card or a name-tree notice has no map place.

A new card whose `place` matches the gazetteer is accepted even without a
dedicated row in data/places.json: the map resolves it at runtime, and this
script does the same check.
"""
from __future__ import annotations

import json
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def fold(s: str) -> str:
    s = unicodedata.normalize("NFKD", s or "")
    return "".join(ch for ch in s if not unicodedata.combining(ch)).lower()


def resolve(raw: str, places: dict):
    raw = (raw or "").strip()
    if not raw:
        return None
    aliases = places.get("aliases") or {}
    if raw in aliases:
        return aliases[raw]
    folded = fold(raw)
    for label, key in aliases.items():
        if fold(label) == folded:
            return key
    gaz = places.get("gazetteer") or {}
    best = None
    for key, row in gaz.items():
        for lab in (row.get("label"), row.get("labelEn"), key):
            needle = fold(lab or "")
            if len(needle) < 5:
                continue
            if needle in folded and (best is None or len(needle) > best[1]):
                best = (key, len(needle))
    return best[0] if best else None


def person_ok(person: dict, places: dict) -> bool:
    row = (places.get("people") or {}).get(person["id"])
    if row and row.get("lat") is not None and row.get("lon") is not None:
        return True
    key = resolve(person.get("place") or "", places)
    if key and key in (places.get("gazetteer") or {}):
        return True
    blob = f"{person.get('occupation') or ''}\n{person.get('summary') or ''}"
    key = resolve(blob, places)
    if key:
        return True
    seat = (places.get("branchSeats") or {}).get(person.get("branch") or "")
    return bool(seat and seat in (places.get("gazetteer") or {}))


def notice_ok(nid: str, notice: dict, places: dict) -> bool:
    row = (places.get("nameTree") or {}).get(nid)
    if row and row.get("lat") is not None and row.get("lon") is not None:
        return True
    title = ((notice.get("title") or {}).get("fr") or "") + " " + ((notice.get("summary") or {}).get("fr") or "")
    return bool(resolve(title, places))


def main() -> int:
    family = json.loads((ROOT / "data" / "family.json").read_text())
    notices = json.loads((ROOT / "pieces" / "name-tree" / "notices.json").read_text())
    places = json.loads((ROOT / "data" / "places.json").read_text())
    missing_people = [p["id"] for p in family["people"] if not person_ok(p, places)]
    missing_notices = [nid for nid, notice in notices.items() if not notice_ok(nid, notice, places)]
    extra_people = [pid for pid in (places.get("people") or {}) if pid not in {p["id"] for p in family["people"]}]
    extra_notices = [nid for nid in (places.get("nameTree") or {}) if nid not in notices]
    print(f"family cards: {len(family['people'])}")
    print(f"name-tree notices: {len(notices)}")
    print(f"placed people rows: {sum(1 for v in (places.get('people') or {}).values() if v.get('lat') is not None)}")
    print(f"placed name-tree rows: {sum(1 for v in (places.get('nameTree') or {}).values() if v.get('lat') is not None)}")
    if extra_people:
        print("stale people rows:", ", ".join(extra_people))
    if extra_notices:
        print("stale name-tree rows:", ", ".join(extra_notices))
    if missing_people or missing_notices:
        if missing_people:
            print("missing people:", ", ".join(missing_people))
        if missing_notices:
            print("missing notices:", ", ".join(missing_notices))
        return 1
    print("map coverage ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())

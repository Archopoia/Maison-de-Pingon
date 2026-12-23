#!/usr/bin/env python3
"""Fill locales/en/html.json for arbre.html's SEO static index from people.json.

Run after scripts/generate-arbre-static-index.py (or after French summaries change)
so English mode keeps translating the hidden index, and so regenerating the French
HTML does not leave the catalog behind.

Usage:
  python3 scripts/generate-arbre-static-index.py
  python3 scripts/sync_static_index_i18n.py
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from i18n_status import sha  # noqa: E402

FAMILY = ROOT / "data" / "family.json"
HTML_EN = ROOT / "locales" / "en" / "html.json"
PEOPLE_EN = ROOT / "locales" / "en" / "people.json"
HASHES = ROOT / "locales" / "en" / "hashes.json"


def dates(person: dict) -> str:
    birth = (person.get("birth") or "").strip()
    death = (person.get("death") or "").strip()
    if birth and death:
        return f"{birth} – {death}"
    if birth:
        return f"° {birth}"
    if death:
        return f"† {death}"
    return ""


def put(catalog: dict, hashes: dict, fr: str, en: str) -> bool:
    if not fr:
        return False
    changed = catalog.get(fr) != en
    catalog[fr] = en
    hashes[fr] = sha(fr)
    # Also store the html.escape form used by the generator for meta/summary text.
    esc = html.escape(fr)
    if esc != fr:
        catalog[esc] = en
        hashes[esc] = sha(esc)
    return changed


def main() -> int:
    family = json.loads(FAMILY.read_text(encoding="utf-8"))
    people_en = json.loads(PEOPLE_EN.read_text(encoding="utf-8"))
    html_en = json.loads(HTML_EN.read_text(encoding="utf-8"))
    hashes = json.loads(HASHES.read_text(encoding="utf-8")) if HASHES.exists() else {}

    n = len(family["people"])
    put(
        html_en,
        hashes,
        "Personnes de la Maison de Pingon",
        "People of the Maison de Pingon",
    )
    put(
        html_en,
        hashes,
        f"Index textuel de {n} notices, pour l’indexation. "
        "L’arbre interactif ci-dessus reste la lecture principale.",
        f"Textual index of {n} notices, for indexing. "
        "The interactive tree above remains the main reading.",
    )

    added = 0
    for person in family["people"]:
        pid = person["id"]
        pe = people_en.get(pid) or {}
        place = (person.get("place") or "").strip()
        occ_fr = (person.get("occupation") or "").strip()
        occ_en = (pe.get("occupation") or "").strip() or occ_fr
        meta_fr_bits = [b for b in (dates(person), place, occ_fr) if b]
        meta_en_bits = [b for b in (dates(person), place, occ_en) if b]
        if meta_fr_bits:
            if put(html_en, hashes, " · ".join(meta_fr_bits), " · ".join(meta_en_bits)):
                added += 1

        summary_fr = (person.get("summary") or "").strip()
        summary_en = (pe.get("summary") or "").strip()
        if not summary_fr or not summary_en:
            # Identity for name-only cards still helps the status script.
            name_parts = []
            if person.get("given"):
                name_parts.append(person["given"])
            fam = []
            if person.get("particle"):
                fam.append(person["particle"].strip())
            if person.get("family"):
                fam.append(person["family"].strip())
            if fam:
                name_parts.append(" ".join(fam))
            display = " ".join(name_parts) or pid
            link = f'<a href="arbre.html#{pid}">{html.escape(display)}</a>'
            put(html_en, hashes, link, link)
            continue

        fr_paras = [p.strip() for p in re.split(r"\n\s*\n", summary_fr) if p.strip()]
        en_paras = [p.strip() for p in re.split(r"\n\s*\n", summary_en) if p.strip()]
        for i, fp in enumerate(fr_paras):
            ep = en_paras[i] if i < len(en_paras) else (en_paras[-1] if en_paras else fp)
            if put(html_en, hashes, fp, ep):
                added += 1

        display_bits = []
        if person.get("given"):
            display_bits.append(person["given"])
        fam = []
        if person.get("particle"):
            fam.append(person["particle"].strip())
        if person.get("family"):
            fam.append(person["family"].strip())
        if fam:
            display_bits.append(" ".join(fam))
        display = " ".join(display_bits) or pid
        link = f'<a href="arbre.html#{pid}">{html.escape(display)}</a>'
        put(html_en, hashes, link, link)

    HTML_EN.write_text(json.dumps(html_en, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    HASHES.write_text(json.dumps(hashes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Synced static-index i18n ({added} units touched; {n} people)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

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


# French date / place fragments that must not leak into the English meta line.
_DATE_FR = (
    ("après ", "after "),
    ("avant le ", "before "),
    ("avant ", "before "),
    ("vers ", "about "),
    ("v. ", "c. "),
    ("teste ", "will "),
    ("mort enfant", "died in childhood"),
    ("mort jeune", "died young"),
    ("janvier", "January"),
    ("février", "February"),
    ("fevrier", "February"),
    ("mars", "March"),
    ("avril", "April"),
    ("mai", "May"),
    ("juin", "June"),
    ("juillet", "July"),
    ("août", "August"),
    ("aout", "August"),
    ("septembre", "September"),
    ("octobre", "October"),
    ("novembre", "November"),
    ("décembre", "December"),
    ("decembre", "December"),
    ("1er prairial", "1 Prairial"),
    ("1er ", "1st "),
    ("an III", "Year III"),
    ("prairial", "Prairial"),
)

_PLACE_FR = (
    (", puis ", ", then "),
    (" puis ", " then "),
    (" et ", " and "),
    ("diocèse d’", "diocese of "),
    ("diocèse d'", "diocese of "),
    ("diocèse de ", "diocese of "),
    ("diocèse ", "diocese "),
    ("horizon de ", "around "),
    ("Piémont", "Piedmont"),
    ("Pays de Vaud", "Vaud region"),
    ("Francie mérovingienne", "Merovingian Francia"),
    ("Alamannie / Souabe", "Alamannia / Swabia"),
    ("Alamannie", "Alamannia"),
    ("Souabe", "Swabia"),
    ("Padoue", "Padua"),
    ("Bologne", "Bologna"),
    ("Ligurie", "Liguria"),
    ("Bourgogne", "Burgundy"),
    ("Rhénanie", "Rhineland"),
    ("Septimanie", "Septimania"),
    ("Genève", "Geneva"),
    ("Savone", "Savona"),
    ("Novare", "Novara"),
    ("Francie", "Francia"),
    ("Malte", "Malta"),
    ("Savoie", "Savoy"),
    ("Suisse", "Switzerland"),
    ("Londres", "London"),
    ("Calabre", "Calabria"),
    ("Caserte", "Caserta"),
)


def en_date_fragment(s: str) -> str:
    out = (s or "").strip()
    for fr, en in _DATE_FR:
        out = re.sub(re.escape(fr), en, out, flags=re.IGNORECASE)
    return out


def en_place_fragment(s: str) -> str:
    out = (s or "").strip()
    # Keep Haute-Savoie as a proper département name.
    out = out.replace("Haute-Savoie", "\0HS\0")
    for fr, en in _PLACE_FR:
        out = out.replace(fr, en)
    return out.replace("\0HS\0", "Haute-Savoie")


def dates(person: dict, *, english: bool = False) -> str:
    birth = (person.get("birth") or "").strip()
    death = (person.get("death") or "").strip()
    if english:
        birth = en_date_fragment(birth)
        death = en_date_fragment(death)
    if birth and death:
        return f"{birth} – {death}"
    if birth:
        return f"° {birth}"
    if death:
        return f"† {death}"
    return ""


def en_display_name(person: dict, people_en: dict | None = None) -> str:
    """Translate descriptive labels; prefer people.json given when present."""
    pid = person.get("id") or ""
    pe = (people_en or {}).get(pid) or {}
    if pe.get("given"):
        given_en = pe["given"].strip()
    else:
        given_en = (person.get("given") or "").strip()
        given_en = re.sub(r"(?i)^fille mort-née\b", "Stillborn daughter", given_en)
        given_en = re.sub(r"(?i)^fils mort-né\b", "Stillborn son", given_en)
        given_en = re.sub(r"(?i)^enfant mort-né\b", "Stillborn child", given_en)
        given_en = re.sub(r"(?i)^enfant mort-née\b", "Stillborn child", given_en)
        given_en = re.sub(r"\bIer\b", "I", given_en)
        given_en = re.sub(r"\bdit\b", "called", given_en)
    particle = (person.get("particle") or "").strip()
    family_name = (person.get("family") or "").strip()
    already = bool(
        family_name and given_en.lower().endswith(family_name.lower())
    )
    fam = " ".join(p for p in (particle, family_name) if p)
    if already:
        return given_en or pid
    return " ".join(p for p in (given_en, fam) if p) or pid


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
        place_fr = (person.get("place") or "").strip()
        place_en = en_place_fragment(place_fr)
        occ_fr = (person.get("occupation") or "").strip()
        occ_en = (pe.get("occupation") or "").strip() or occ_fr
        meta_fr_bits = [b for b in (dates(person), place_fr, occ_fr) if b]
        meta_en_bits = [b for b in (dates(person, english=True), place_en, occ_en) if b]
        if meta_fr_bits:
            if put(html_en, hashes, " · ".join(meta_fr_bits), " · ".join(meta_en_bits)):
                added += 1

        summary_fr = (person.get("summary") or "").strip()
        summary_en = (pe.get("summary") or "").strip()
        display_fr_bits = []
        if person.get("given"):
            display_fr_bits.append(person["given"])
        fam = []
        if person.get("particle"):
            fam.append(person["particle"].strip())
        if person.get("family"):
            fam.append(person["family"].strip())
        if fam:
            display_fr_bits.append(" ".join(fam))
        display_fr = " ".join(display_fr_bits) or pid
        display_en = en_display_name(person, people_en)
        link_fr = f'<a href="arbre.html#{pid}">{html.escape(display_fr)}</a>'
        link_en = f'<a href="arbre.html#{pid}">{html.escape(display_en)}</a>'

        if not summary_fr or not summary_en:
            # Identity for name-only cards still helps the status script.
            put(html_en, hashes, link_fr, link_en)
            continue

        fr_paras = [p.strip() for p in re.split(r"\n\s*\n", summary_fr) if p.strip()]
        en_paras = [p.strip() for p in re.split(r"\n\s*\n", summary_en) if p.strip()]
        for i, fp in enumerate(fr_paras):
            ep = en_paras[i] if i < len(en_paras) else (en_paras[-1] if en_paras else fp)
            if put(html_en, hashes, fp, ep):
                added += 1

        put(html_en, hashes, link_fr, link_en)

    HTML_EN.write_text(json.dumps(html_en, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    HASHES.write_text(json.dumps(hashes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Synced static-index i18n ({added} units touched; {n} people)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

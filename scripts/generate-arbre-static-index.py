#!/usr/bin/env python3
"""Generate a crawlable static person index for arbre.html from data/family.json.

Inserts (or replaces) the marked block between:
  <!-- BEGIN arbre-static-index --> … <!-- END arbre-static-index -->
The block is visually hidden so the interactive tree is unchanged.

After regenerating, run scripts/sync_static_index_i18n.py so English mode
keeps translating the index from locales/en/people.json.
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FAMILY = ROOT / "data" / "family.json"
ARBRE = ROOT / "arbre.html"
BEGIN = "<!-- BEGIN arbre-static-index: generated from data/family.json; do not edit by hand -->"
END = "<!-- END arbre-static-index -->"


def display_name(person: dict) -> str:
    parts = []
    if person.get("given"):
        parts.append(person["given"])
    family_bits = []
    if person.get("particle"):
        family_bits.append(person["particle"].strip())
    if person.get("family"):
        family_bits.append(person["family"].strip())
    if family_bits:
        parts.append(" ".join(family_bits))
    return " ".join(parts) or person.get("id", "Sans nom")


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


def build_block(people: list[dict]) -> str:
    people_sorted = sorted(people, key=lambda p: p.get("id") or "")
    items = []
    for person in people_sorted:
        pid = person["id"]
        name = display_name(person)
        place = (person.get("place") or "").strip()
        occupation = (person.get("occupation") or "").strip()
        summary = (person.get("summary") or "").strip()
        paras = [para.strip() for para in re.split(r"\n\s*\n", summary) if para.strip()]
        meta_bits = [bit for bit in (dates(person), place, occupation) if bit]
        meta_html = (
            f'<p class="meta">{html.escape(" · ".join(meta_bits))}</p>' if meta_bits else ""
        )
        body = "".join(f"<p>{html.escape(para)}</p>" for para in paras)
        items.append(
            f'<article id="index-{html.escape(pid)}">'
            f"<h3><a href=\"arbre.html#{html.escape(pid)}\">{html.escape(name)}</a></h3>"
            f"{meta_html}{body}"
            f"</article>"
        )
    inner = "\n".join(items)
    return (
        f"{BEGIN}\n"
        '<section id="arbre-static-index" class="seo-crawl-index" aria-hidden="true">\n'
        "<h2>Personnes de la Maison de Pingon</h2>\n"
        f"<p>Index textuel de {len(people_sorted)} notices, pour l’indexation. "
        "L’arbre interactif ci-dessus reste la lecture principale.</p>\n"
        f"{inner}\n"
        "</section>\n"
        f"{END}\n"
    )


def main() -> int:
    data = json.loads(FAMILY.read_text(encoding="utf-8"))
    people = data["people"]
    block = build_block(people)
    html_text = ARBRE.read_text(encoding="utf-8")
    pattern = re.compile(
        re.escape(BEGIN) + r".*?" + re.escape(END) + r"\n?",
        re.DOTALL,
    )
    if pattern.search(html_text):
        html_text = pattern.sub(block, html_text, count=1)
    else:
        marker = "</main>"
        if marker not in html_text:
            print("arbre.html: missing </main> insertion point", file=sys.stderr)
            return 1
        html_text = html_text.replace(marker, block + marker, 1)
    ARBRE.write_text(html_text, encoding="utf-8")
    print(f"Updated {ARBRE.relative_to(ROOT)} with {len(people)} people")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Build the onomastic name-tree SVG for chapitres.html#arbre-du-nom."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "pieces" / "name-tree" / "arbre-du-nom.svg"

# Link styles (Hugues / tree.md)
STYLE = {
    "id": {"stroke": "#1e3d6e", "width": 3, "dash": None},  # identification
    "var": {"stroke": "#8f7328", "width": 2, "dash": None},  # same source/dossier
    "piste": {"stroke": "#a67c2a", "width": 2, "dash": "6 4"},  # onomastic lead
    "para": {"stroke": "#8a8f98", "width": 1.5, "dash": "2 3"},  # parallel
}

# Nodes: id -> (x, y, label, kind, reconstructed?)
# kind: person | place | both
NODES: dict[str, tuple[float, float, str, str, bool]] = {
    # Germanic / Carolingian
    "bego": (200, 70, "Bego / Beggo", "person", False),
    "begonis": (340, 40, "Begonis", "person", False),
    "bigo": (340, 70, "Bigo / Bigonem", "person", False),
    "bicgo": (340, 100, "Bicgo", "person", False),
    "bico": (200, 110, "Bico (793)", "person", False),
    "picco": (480, 70, "Picco (816)", "person", False),
    "begue": (620, 40, "Bègue / Bégon", "person", False),
    "bego-wit": (480, 110, "Bego (Savigny, SV)", "person", False),
    "bigon-it": (1160, 40, "Bigon (Italie)", "person", False),
    # Burgundian
    "bino": (200, 200, "Bino / Benno", "person", False),
    "bingo": (340, 180, "Bingo / Bingon", "person", True),
    "binningos": (340, 230, "*Binningos", "place", True),
    "binningi": (480, 230, "Binningi", "both", True),
    "bingins": (620, 210, "Bingins 1145", "place", False),
    "binnins": (760, 210, "Binnins 1204", "place", False),
    "bignins": (900, 210, "Bignins 1226", "place", False),
    "begnins": (1040, 210, "Begnins", "place", False),
    "pingo": (480, 170, "Pingo", "person", True),
    "pingon-a": (760, 160, "Pingon (α)", "person", True),
    "pinningos": (620, 250, "*Pinningos", "place", True),
    "pingos": (760, 250, "*Pingos / *Pingins", "place", True),
    "pingon-b": (900, 250, "Pingon (β)", "person", True),
    "pionneins": (1040, 260, "Pionneins", "place", False),
    "binges": (1040, 180, "Binges / Benges", "place", False),
    # Rouergue
    "begoin": (620, 340, "Begoin 1148", "place", False),
    "begonh": (760, 340, "Begonh", "place", False),
    "begon": (900, 340, "Bégon", "both", False),
    "piconum": (900, 390, "Piconum / Pigo", "place", False),
    "begonhes": (1040, 340, "Bégonhès…", "place", False),
    # Lyonnais
    "adpigo": (340, 470, "Adpigo (832)", "place", False),
    "ad-pigo": (480, 470, "ad Pigo", "place", False),
    "pigotiere": (760, 470, "La Pigotière", "place", False),
    "picotiere": (900, 470, "La Picotière", "place", False),
    # Provence / Aix
    "grimoard": (620, 560, "de Pigon / de Picon", "both", False),
    "picono": (760, 540, "de Picono 1244", "person", False),
    "pigone": (900, 540, "de Pigone 1246", "person", False),
    "picont": (760, 580, "Picont / Picon", "person", False),
    "piconus": (900, 580, "Picono / Piconus", "person", False),
    "pierre-pigon": (900, 620, "de Pigon / Pigono", "person", False),
    "pingon-aix": (1040, 560, "de Pingon", "person", False),
    "pigono-ou": (1040, 600, "Pigono ou Pingon", "person", False),
    # Savoy / Bugey
    "humbert": (900, 700, "de Pingone 1307", "person", False),
    "pingonis": (1040, 680, "Pingonis", "person", False),
    "pingon-aranc": (1040, 720, "Pingon (Aranc)", "person", False),
    "pingone": (1160, 680, "Pingone / Pingonius", "person", False),
    "pinconius": (1160, 720, "Pinconius", "person", False),
    "pigoz": (1160, 760, "pigoz / Depingon", "person", False),
    # Places
    "pigonnet": (1040, 840, "Pigonnet", "place", False),
    "mollard": (1160, 820, "Mollard Pingon", "place", False),
    "arpingon": (1160, 860, "Arpingon", "place", False),
    "repingons": (1040, 880, "Repingons", "place", False),
    "pingon-rasht": (1160, 900, "Pingon (Rasht)", "place", False),
}

EDGES: list[tuple[str, str, str]] = [
    # Germanic variants
    ("bego", "begonis", "var"),
    ("bego", "bigo", "var"),
    ("bego", "bicgo", "var"),
    ("bego", "bico", "var"),
    ("bigo", "picco", "var"),
    ("bego", "begue", "var"),
    ("bego", "bego-wit", "var"),
    ("bego", "bigon-it", "para"),
    # Burgundian
    ("bino", "bingo", "piste"),
    ("bino", "binningos", "piste"),
    ("binningos", "binningi", "var"),
    ("binningos", "bingins", "id"),
    ("bingins", "binnins", "var"),
    ("binnins", "bignins", "var"),
    ("bignins", "begnins", "var"),
    ("bingo", "pingo", "piste"),
    ("pingo", "pingon-a", "piste"),
    ("binningi", "pinningos", "piste"),
    ("pinningos", "pingos", "piste"),
    ("pingos", "pingon-b", "piste"),
    ("binningos", "pionneins", "para"),
    ("bingo", "binges", "para"),
    ("bego", "bingo", "piste"),
    # Rouergue
    ("bego", "begoin", "piste"),
    ("begoin", "begonh", "var"),
    ("begonh", "begon", "var"),
    ("piconum", "begon", "id"),
    ("begon", "begonhes", "para"),
    ("picco", "piconum", "piste"),
    # Lyonnais
    ("adpigo", "ad-pigo", "var"),
    ("adpigo", "pigotiere", "piste"),
    ("pigotiere", "picotiere", "var"),
    ("ad-pigo", "piconum", "piste"),
    ("ad-pigo", "pingo", "piste"),
    # Provence
    ("grimoard", "picono", "piste"),
    ("picono", "pigone", "id"),
    ("piconum", "picono", "piste"),
    ("picono", "pierre-pigon", "piste"),
    ("pierre-pigon", "pigono-ou", "var"),
    ("pigono-ou", "pingon-aix", "var"),
    ("pingon-a", "pingon-aix", "piste"),
    ("pingon-b", "pingon-aix", "piste"),
    # Savoy
    ("pingon-aix", "humbert", "var"),
    ("humbert", "pingonis", "var"),
    ("humbert", "pingon-aranc", "var"),
    ("pingon-aranc", "pingone", "var"),
    ("pingone", "pinconius", "var"),
    ("pingon-aranc", "pigoz", "var"),
    # Places (parallel / stock)
    ("pingon-aranc", "pigonnet", "para"),
    ("pingon-aranc", "mollard", "para"),
    ("pingon-aranc", "arpingon", "para"),
    ("pingon-aranc", "repingons", "para"),
    ("pingon-aranc", "pingon-rasht", "para"),
]

ERAS = [
    (130, 250, "VIᵉ–VIIIᵉ"),
    (250, 390, "VIIIᵉ–IXᵉ"),
    (390, 530, "IXᵉ–XIᵉ"),
    (530, 670, "XIIᵉ"),
    (670, 810, "XIIIᵉ"),
    (810, 950, "XIVᵉ–XVᵉ"),
    (950, 1090, "XVIᵉ"),
    (1090, 1230, "XVIIᵉ–XVIIIᵉ"),
    (1230, 1340, "moderne"),
]

BRANCHES_FR = [
    (70, "Stock germanique"),
    (200, "Branche burgonde"),
    (340, "Branche rouergate"),
    (470, "Branche lyonnaise"),
    (560, "Provence et Aix"),
    (700, "Savoie, Bugey, Turin"),
    (840, "Lieux Pingon"),
]
BRANCHES_EN = [
    (70, "Germanic stock"),
    (200, "Burgundian branch"),
    (340, "Rouergue branch"),
    (470, "Lyonnais branch"),
    (560, "Provence and Aix"),
    (700, "Savoy, Bugey, Turin"),
    (840, "Pingon places"),
]
ERAS_EN = [
    (130, 250, "6th–8th c."),
    (250, 390, "8th–9th c."),
    (390, 530, "9th–11th c."),
    (530, 670, "12th c."),
    (670, 810, "13th c."),
    (810, 950, "14th–15th c."),
    (950, 1090, "16th c."),
    (1090, 1230, "17th–18th c."),
    (1230, 1340, "modern"),
]


def esc(s: str) -> str:
    return (
        s.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def node_box(nid: str, x: float, y: float, label: str, kind: str, recon: bool) -> str:
    w = max(88, 7.2 * len(label) + 16)
    h = 28
    x0, y0 = x - w / 2, y - h / 2
    fill = "#f4efe4" if recon else "#ffffff"
    stroke = "#1e3d6e"
    if kind == "place":
        # house-like: slightly sharper bottom
        rx = 4
    elif kind == "both":
        rx = 6
        stroke = "#6f581c"
    else:
        rx = 10
    italic = ' font-style="italic"' if recon else ""
    dual = ""
    if kind == "both":
        dual = f'<rect x="{x0-2:.1f}" y="{y0-2:.1f}" width="{w+4:.1f}" height="{h+4:.1f}" rx="{rx+1}" fill="none" stroke="{stroke}" stroke-width="1" opacity=".45"/>'
    return f"""<g class="nt-node nt-{kind}" data-id="{esc(nid)}">
  {dual}
  <rect x="{x0:.1f}" y="{y0:.1f}" width="{w:.1f}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="1.4"/>
  <text x="{x:.1f}" y="{y + 4:.1f}" text-anchor="middle" font-size="11" font-family="Source Serif 4, Georgia, serif"{italic} fill="#1a1f2a">{esc(label)}</text>
</g>"""


def edge_path(a: str, b: str, kind: str) -> str:
    ax, ay = NODES[a][0], NODES[a][1]
    bx, by = NODES[b][0], NODES[b][1]
    st = STYLE[kind]
    dash = f' stroke-dasharray="{st["dash"]}"' if st["dash"] else ""
    # gentle cubic
    mx = (ax + bx) / 2
    d = f"M {ax:.1f} {ay:.1f} C {mx:.1f} {ay:.1f}, {mx:.1f} {by:.1f}, {bx:.1f} {by:.1f}"
    return (
        f'<path class="nt-edge nt-edge-{kind}" d="{d}" fill="none" '
        f'stroke="{st["stroke"]}" stroke-width="{st["width"]}"{dash} />'
    )


def build(*, lang: str = "fr") -> str:
    W, H = 1360, 960
    eras = ERAS if lang == "fr" else ERAS_EN
    branches = BRANCHES_FR if lang == "fr" else BRANCHES_EN
    if lang == "fr":
        title = "Arbre taxonomique du nom Pingon"
        desc = (
            "Évolution et graphies du nom à travers les siècles, "
            "avec traits plein bleu pour une identification de source, "
            "plein or pour les variantes d’un même dossier, "
            "et tireté ocre pour une piste onomastique."
        )
    else:
        title = "Taxonomic tree of the name Pingon"
        desc = (
            "Evolution and spellings of the name through the centuries, "
            "with solid blue strokes for a source identification, "
            "solid gold for variants in the same dossier, "
            "and dashed ochre for an onomastic lead."
        )
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
        f'role="img" aria-labelledby="nt-title nt-desc" class="name-tree-svg">',
        f'<title id="nt-title">{esc(title)}</title>',
        f'<desc id="nt-desc">{esc(desc)}</desc>',
        "<defs>",
        '<linearGradient id="nt-band" x1="0" y1="0" x2="0" y2="1">',
        '<stop offset="0%" stop-color="#d8e2f2" stop-opacity=".55"/>',
        '<stop offset="100%" stop-color="#efe4c4" stop-opacity=".25"/>',
        "</linearGradient>",
        "</defs>",
        f'<rect width="{W}" height="{H}" fill="#f5f7fb"/>',
    ]
    for i, (x0, x1, label) in enumerate(eras):
        fill = "#d8e2f2" if i % 2 == 0 else "#efe4c4"
        parts.append(
            f'<rect x="{x0}" y="0" width="{x1 - x0}" height="{H}" fill="{fill}" opacity=".28"/>'
        )
        parts.append(
            f'<text x="{(x0 + x1) / 2:.1f}" y="22" text-anchor="middle" '
            f'font-size="12" font-family="IBM Plex Sans, sans-serif" '
            f'fill="#1c3568" font-weight="600">{esc(label)}</text>'
        )
    for y, label in branches:
        parts.append(
            f'<text x="12" y="{y + 4}" font-size="12" '
            f'font-family="Fraunces, Georgia, serif" fill="#6f581c" font-weight="600">'
            f"{esc(label)}</text>"
        )
        parts.append(
            f'<line x1="118" y1="{y}" x2="{W - 10}" y2="{y}" '
            f'stroke="#c9c3b4" stroke-width="1" stroke-dasharray="3 5" opacity=".7"/>'
        )
    for a, b, k in EDGES:
        parts.append(edge_path(a, b, k))
    for nid, (x, y, label, kind, recon) in NODES.items():
        parts.append(node_box(nid, x, y, label, kind, recon))
    parts.append("</svg>")
    return "\n".join(parts)


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(build(lang="fr") + "\n", encoding="utf-8")
    en = OUT.with_name("arbre-du-nom.en.svg")
    en.write_text(build(lang="en") + "\n", encoding="utf-8")
    print(f"wrote {OUT}")
    print(f"wrote {en}")


if __name__ == "__main__":
    main()

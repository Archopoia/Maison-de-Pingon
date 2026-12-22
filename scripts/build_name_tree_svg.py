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

# Nodes: id -> (x, y, label_fr, kind, reconstructed?)
# kind: person | place | both
# Layout: each branch is a horizontal band; places sit beside their spellings;
# edges stay short and local (no long diagonals across the canvas).
NODES: dict[str, tuple[float, float, str, str, bool]] = {
    # --- Stock germanique (y 55–145) ---
    "becco": (150, 65, "Becco / Becgo (VIᵉ s.)", "person", False),
    "bego": (310, 90, "Bego / Beggo", "person", False),
    "begonis": (460, 50, "Begonis", "person", False),
    "bigo": (460, 90, "Bigo / Bigonem / Bigon", "person", False),
    "bicgo": (460, 130, "Bicgo", "person", False),
    "bico": (310, 130, "Bico (793)", "person", False),
    "picco": (640, 90, "Picco (816)", "person", False),
    "bigon-fr": (640, 50, "Bigon (Ermold, trad.)", "person", False),
    "bego-wit": (640, 130, "Bego (Savigny, SV)", "person", False),
    "begue": (820, 50, "Bègue / Bègues / Bégon", "person", False),
    "begues": (1020, 50, "Bègues (Lot, 1897)", "person", False),
    "bigon-it": (1220, 50, "Bigon (Italie)", "person", False),
    # --- Branche burgonde (y 195–300) ---
    "bino": (160, 235, "Bino / Benno", "person", False),
    "bingo": (300, 220, "Bingo / Bingon", "person", True),
    "binges": (160, 185, "Binges / Benges", "place", False),
    "binningos": (300, 280, "*Binningos", "place", True),
    "binningi": (460, 280, "Binningi", "both", True),
    "bingins": (460, 230, "Bingins 1145", "place", False),
    "binnins": (620, 230, "Binnins 1204", "place", False),
    "bignins": (780, 230, "Bignins 1226", "place", False),
    "begnins": (940, 230, "Begnins", "place", False),
    "pingo": (460, 185, "Pingo", "person", True),
    "pingon-a": (640, 185, "Pingon (α)", "person", True),
    "pinningos": (620, 290, "*Pinningos", "place", True),
    "pingos": (780, 290, "*Pingos / *Pingins", "place", True),
    "pingon-b": (940, 290, "Pingon (β)", "person", True),
    "pionneins": (1120, 290, "Pionneins / château", "place", False),
    # --- Branche rouergate (y 350–420); under Bègue ---
    "begoin": (820, 360, "Begoin 1148", "place", False),
    "begonin": (980, 360, "Begonin 1150", "place", False),
    "begonh": (1140, 360, "Begonh", "place", False),
    "begon": (1300, 360, "Bégon", "both", False),
    "piconum": (1300, 410, "Piconum / Pigo", "place", False),
    "begonhes": (1460, 360, "Bégonhès…", "place", False),
    "la-selve": (1140, 410, "La Selve", "place", False),
    # --- Branche de Conques (y 470–530) ---
    "conques-bego": (280, 490, "Bego, abbé de Conques 852", "person", False),
    "conques-begonis": (520, 490, "Begonis de Conchas 1078", "person", False),
    "conques-begonem": (780, 490, "abbatem Begonem 1087–1108", "person", False),
    "grimoard": (1040, 510, "de Pigon / de Picon", "both", False),
    "conques-place": (280, 535, "Conques", "place", False),
    # --- Branche lyonnaise (y 580–640) ---
    "adpigo": (300, 600, "Adpigo (832)", "place", False),
    "ad-pigo": (470, 600, "ad Pigo", "place", False),
    "theize": (300, 645, "Theizé", "place", False),
    "pigotiere": (700, 600, "La Pigotière", "place", False),
    "picotiere": (900, 600, "La Picotière", "place", False),
    # --- Provence et Aix (y 690–790); under Conques / Piconum ---
    "picono": (1040, 710, "de Picono 1244", "person", False),
    "pigone": (1220, 710, "de Pigone 1246", "person", False),
    "pinco": (1220, 665, "de Pinco 1247", "person", False),
    "picont": (880, 760, "Picont / Picon", "person", False),
    "piconus": (1040, 760, "Picono / Piconus", "person", False),
    "pierre-pigon": (1220, 760, "de Pigon / Pigono", "person", False),
    "pingon-aix": (1400, 710, "de Pingon", "person", False),
    "pigono-ou": (1400, 760, "Pigono ou Pingon", "person", False),
    "pignone": (1580, 710, "Pignone (Naples)", "person", False),
    "pignonus": (1580, 665, "Petrus Pignonus 1299", "person", False),
    "aix-place": (1040, 805, "Aix", "place", False),
    "equessery": (1200, 805, "Equessery", "place", False),
    "germi": (1340, 805, "Germi", "place", False),
    "pigonnet": (1500, 805, "Pigonnet", "place", False),
    # --- Savoie, Bugey, Turin (y 860–980); under de Pingon ---
    "humbert": (1220, 880, "de Pingone 1307", "person", False),
    "pingonis": (1400, 860, "Pingonis", "person", False),
    "pingon-aranc": (1400, 910, "Pingon (Aranc)", "person", False),
    "pingone": (1580, 860, "Pingone / Pingonius", "person", False),
    "pinconius": (1580, 910, "Pinconius 1643", "person", False),
    "pincon-forms": (1400, 960, "Pincon / Pinconus / Pinconio", "person", False),
    "pigoz": (1220, 960, "pigoz / Depingon", "person", False),
    "poncin": (1100, 880, "Poncin", "place", False),
    "aranc-place": (1100, 930, "Aranc", "place", False),
    "salagnat": (1100, 980, "Salagnat", "place", False),
    # La Motte cluster
    "la-motte": (1760, 860, "La Motte-Servolex", "place", False),
    "chateau-pingon": (1760, 910, "Château de Pingon", "place", False),
    "ferme-pingon": (1760, 960, "Ferme de Pingon", "place", False),
    # Titles and seats (compact grid)
    "cusy": (1100, 1030, "Cusy (baronnie)", "place", False),
    "prangin": (1280, 1030, "Prangin / Prangins", "place", False),
    "marlioz": (1460, 1030, "Marlioz", "place", False),
    "sallenoves": (1640, 1030, "Sallenôves", "place", False),
    "culoz": (1100, 1075, "Culoz", "place", False),
    "premeyzel": (1280, 1075, "Premeyzel", "place", False),
    "montfort": (1460, 1075, "Montfort", "place", False),
    "bonvillaret": (1640, 1075, "Bonvillaret", "place", False),
    "crest": (1100, 1120, "Crest", "place", False),
    "lochieu": (1280, 1120, "Lochieu (Colombier)", "place", False),
    "feuillasse": (1460, 1120, "Feuillasse", "place", False),
    "dole": (1640, 1120, "Dôle", "place", False),
    "feuillets": (1280, 1165, "Feuillets / Échelles", "place", False),
    "givors": (1460, 1165, "Givors / Saint-Cyr", "place", False),
    # Parallel toponyms
    "mollard": (1760, 1030, "Mollard Pingon", "place", False),
    "arpingon": (1760, 1075, "Arpingon", "place", False),
    "pinget": (1760, 1120, "Pinget", "place", False),
    "repingons": (1760, 1165, "Repingons", "place", False),
    "repingonnes": (1760, 1205, "Repingonnes", "place", False),
    "montluel-pingon": (1580, 1205, "Le Pingon (Montluel)", "place", False),
    "pingon-rasht": (1360, 1205, "Pingon (Rasht)", "place", False),
}

# Optional English labels when the French label needs translation.
LABELS_EN: dict[str, str] = {
    "becco": "Becco / Becgo (6th c.)",
    "bigo": "Bigo / Bigonem / Bigon",
    "bigon-fr": "Bigon (Ermold, tr.)",
    "begue": "Bègue / Bègues / Bégon",
    "begues": "Bègues (Lot, 1897)",
    "bego-wit": "Bego (Savigny, SV)",
    "bigon-it": "Bigon (Italy)",
    "conques-bego": "Bego, abbot of Conques 852",
    "conques-begonis": "Begonis de Conchas 1078",
    "conques-begonem": "abbatem Begonem 1087–1108",
    "pignone": "Pignone (Naples)",
    "pignonus": "Petrus Pignonus 1299",
    "pinconius": "Pinconius 1643",
    "pincon-forms": "Pincon / Pinconus / Pinconio",
    "pingon-aranc": "Pingon (Aranc)",
    "pingon-rasht": "Pingon (Rasht)",
    "mollard": "Mollard Pingon",
    "pionneins": "Pionneins / castle",
    "chateau-pingon": "Château de Pingon",
    "ferme-pingon": "Ferme de Pingon",
    "cusy": "Cusy (barony)",
    "prangin": "Prangin / Prangins",
    "lochieu": "Lochieu (Colombier)",
    "feuillets": "Feuillets / Échelles",
    "givors": "Givors / Saint-Cyr",
    "dole": "Dôle",
    "montluel-pingon": "Le Pingon (Montluel)",
    "conques-place": "Conques",
    "la-selve": "La Selve",
    "theize": "Theizé",
    "sallenoves": "Sallenôves",
}

EDGES: list[tuple[str, str, str]] = [
    # Germanic (local cluster)
    ("becco", "bego", "piste"),
    ("bego", "begonis", "var"),
    ("bego", "bigo", "var"),
    ("bego", "bicgo", "var"),
    ("bego", "bico", "var"),
    ("bigo", "picco", "var"),
    ("bigo", "bigon-fr", "var"),
    ("bigon-fr", "begue", "var"),
    ("begue", "begues", "var"),
    ("begues", "bigon-it", "para"),
    ("bego", "bego-wit", "var"),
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
    ("pingon-b", "pionneins", "para"),
    ("bingo", "binges", "para"),
    # Rouergue (short drop under Bègue)
    ("begue", "begoin", "piste"),
    ("begoin", "begonin", "var"),
    ("begonin", "begonh", "var"),
    ("begonh", "begon", "var"),
    ("piconum", "begon", "id"),
    ("begon", "begonhes", "para"),
    ("begonh", "la-selve", "var"),
    # Conques
    ("conques-bego", "conques-begonis", "var"),
    ("conques-begonis", "conques-begonem", "var"),
    ("conques-begonem", "grimoard", "piste"),
    ("conques-bego", "conques-place", "var"),
    # Lyonnais
    ("adpigo", "ad-pigo", "var"),
    ("adpigo", "theize", "var"),
    ("ad-pigo", "pigotiere", "piste"),
    ("pigotiere", "picotiere", "var"),
    # Provence (under Conques)
    ("grimoard", "picono", "piste"),
    ("picono", "pigone", "id"),
    ("picono", "pinco", "piste"),
    ("picono", "piconus", "var"),
    ("piconus", "pierre-pigon", "var"),
    ("pierre-pigon", "pigono-ou", "var"),
    ("pigono-ou", "pingon-aix", "var"),
    ("pingon-aix", "pignone", "para"),
    ("pignone", "pignonus", "var"),
    ("picono", "picont", "var"),
    ("picono", "aix-place", "var"),
    ("aix-place", "equessery", "var"),
    ("equessery", "germi", "var"),
    ("pingon-aix", "pigonnet", "para"),
    # Savoy spellings
    ("pingon-aix", "humbert", "var"),
    ("humbert", "pingonis", "var"),
    ("humbert", "pingon-aranc", "var"),
    ("pingon-aranc", "pingone", "var"),
    ("pingone", "pinconius", "var"),
    ("pinconius", "pincon-forms", "var"),
    ("pingon-aranc", "pigoz", "var"),
    # Bugey / Poncin cluster
    ("humbert", "poncin", "var"),
    ("pingon-aranc", "aranc-place", "var"),
    ("aranc-place", "salagnat", "var"),
    # La Motte
    ("pingone", "la-motte", "var"),
    ("la-motte", "chateau-pingon", "var"),
    ("chateau-pingon", "ferme-pingon", "var"),
    # Titles grid (short neighbor links)
    ("aranc-place", "cusy", "var"),
    ("cusy", "prangin", "para"),
    ("prangin", "marlioz", "para"),
    ("marlioz", "sallenoves", "para"),
    ("cusy", "culoz", "para"),
    ("prangin", "premeyzel", "para"),
    ("marlioz", "montfort", "para"),
    ("sallenoves", "bonvillaret", "para"),
    ("culoz", "crest", "para"),
    ("premeyzel", "lochieu", "para"),
    ("montfort", "feuillasse", "para"),
    ("bonvillaret", "dole", "para"),
    ("lochieu", "feuillets", "para"),
    ("feuillasse", "givors", "para"),
    # Parallel toponyms
    ("ferme-pingon", "mollard", "para"),
    ("mollard", "arpingon", "para"),
    ("arpingon", "pinget", "para"),
    ("pinget", "repingons", "para"),
    ("repingons", "repingonnes", "para"),
    ("dole", "montluel-pingon", "para"),
    ("montluel-pingon", "pingon-rasht", "para"),
]

ERAS = [
    (110, 280, "VIᵉ–VIIIᵉ"),
    (280, 460, "VIIIᵉ–IXᵉ"),
    (460, 660, "IXᵉ–XIᵉ"),
    (660, 860, "XIIᵉ"),
    (860, 1080, "XIIIᵉ"),
    (1080, 1280, "XIVᵉ–XVᵉ"),
    (1280, 1480, "XVIᵉ"),
    (1480, 1660, "XVIIᵉ–XVIIIᵉ"),
    (1660, 1840, "moderne"),
]

BRANCHES_FR = [
    (70, "Stock germanique"),
    (220, "Branche burgonde"),
    (360, "Branche rouergate"),
    (490, "Branche de Conques"),
    (600, "Branche lyonnaise"),
    (720, "Provence et Aix"),
    (890, "Savoie, Bugey, Turin"),
    (1030, "Seigneuries et demeures"),
]
BRANCHES_EN = [
    (70, "Germanic stock"),
    (220, "Burgundian branch"),
    (360, "Rouergue branch"),
    (490, "Conques branch"),
    (600, "Lyonnais branch"),
    (720, "Provence and Aix"),
    (890, "Savoy, Bugey, Turin"),
    (1030, "Lordships and seats"),
]
ERAS_EN = [
    (110, 280, "6th–8th c."),
    (280, 460, "8th–9th c."),
    (460, 660, "9th–11th c."),
    (660, 860, "12th c."),
    (860, 1080, "13th c."),
    (1080, 1280, "14th–15th c."),
    (1280, 1480, "16th c."),
    (1480, 1660, "17th–18th c."),
    (1660, 1840, "modern"),
]

W, H = 1860, 1250


def esc(s: str) -> str:
    return (
        s.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def node_label(nid: str, label_fr: str, lang: str) -> str:
    if lang == "en" and nid in LABELS_EN:
        return LABELS_EN[nid]
    return label_fr


def box_metrics(label: str) -> tuple[float, float]:
    return max(88, 7.2 * len(label) + 16), 28.0


def node_box(nid: str, x: float, y: float, label: str, kind: str, recon: bool) -> str:
    w, h = box_metrics(label)
    x0, y0 = x - w / 2, y - h / 2
    fill = "#f4efe4" if recon else "#ffffff"
    stroke = "#1e3d6e"
    if kind == "place":
        rx = 4
    elif kind == "both":
        rx = 6
        stroke = "#6f581c"
    else:
        rx = 10
    italic = ' font-style="italic"' if recon else ""
    dual = ""
    if kind == "both":
        dual = (
            f'<rect x="{x0-2:.1f}" y="{y0-2:.1f}" width="{w+4:.1f}" height="{h+4:.1f}" '
            f'rx="{rx+1}" fill="none" stroke="{stroke}" stroke-width="1" opacity=".45"/>'
        )
    return f"""<g class="nt-node nt-{kind}" data-id="{esc(nid)}">
  {dual}
  <rect x="{x0:.1f}" y="{y0:.1f}" width="{w:.1f}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="1.4"/>
  <text x="{x:.1f}" y="{y + 4:.1f}" text-anchor="middle" font-size="11" font-family="Source Serif 4, Georgia, serif"{italic} fill="#1a1f2a">{esc(label)}</text>
</g>"""


def edge_path(a: str, b: str, kind: str) -> str:
    """Orthogonal-ish curve: stay near the row of the endpoints."""
    ax, ay = NODES[a][0], NODES[a][1]
    bx, by = NODES[b][0], NODES[b][1]
    st = STYLE[kind]
    dash = f' stroke-dasharray="{st["dash"]}"' if st["dash"] else ""
    # Prefer a shallow bend when mostly horizontal; a mild vertical elbow when dropping.
    if abs(ay - by) < 20:
        mx = (ax + bx) / 2
        d = f"M {ax:.1f} {ay:.1f} C {mx:.1f} {ay:.1f}, {mx:.1f} {by:.1f}, {bx:.1f} {by:.1f}"
    elif abs(ax - bx) < 20:
        my = (ay + by) / 2
        d = f"M {ax:.1f} {ay:.1f} C {ax:.1f} {my:.1f}, {bx:.1f} {my:.1f}, {bx:.1f} {by:.1f}"
    else:
        # Elbow: horizontal first, then vertical (keeps wires off distant labels)
        d = (
            f"M {ax:.1f} {ay:.1f} "
            f"C {bx:.1f} {ay:.1f}, {bx:.1f} {ay:.1f}, {bx:.1f} {by:.1f}"
        )
    return (
        f'<path class="nt-edge nt-edge-{kind}" d="{d}" fill="none" '
        f'stroke="{st["stroke"]}" stroke-width="{st["width"]}"{dash} />'
    )


def build(*, lang: str = "fr") -> str:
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
    for nid, (x, y, label_fr, kind, recon) in NODES.items():
        label = node_label(nid, label_fr, lang)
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

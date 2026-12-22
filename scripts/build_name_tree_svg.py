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
NODES: dict[str, tuple[float, float, str, str, bool]] = {
    # Germanic / Carolingian (row ~55–130)
    "becco": (150, 55, "Becco / Becgo (VIᵉ s.)", "person", False),
    "bego": (280, 90, "Bego / Beggo", "person", False),
    "begonis": (420, 45, "Begonis", "person", False),
    "bigo": (420, 90, "Bigo / Bigonem / Bigon", "person", False),
    "bicgo": (420, 135, "Bicgo", "person", False),
    "bico": (280, 135, "Bico (793)", "person", False),
    "picco": (600, 90, "Picco (816)", "person", False),
    "bigon-fr": (600, 45, "Bigon (Ermold, trad.)", "person", False),
    "bego-wit": (600, 140, "Bego (Savigny, SV)", "person", False),
    "begue": (820, 45, "Bègue / Bègues / Bégon", "person", False),
    "begues": (1040, 45, "Bègues (Lot, 1897)", "person", False),
    "bigon-it": (1320, 45, "Bigon (Italie)", "person", False),
    # Burgundian (row ~200–280)
    "bino": (200, 210, "Bino / Benno", "person", False),
    "bingo": (360, 190, "Bingo / Bingon", "person", True),
    "binningos": (360, 250, "*Binningos", "place", True),
    "binningi": (520, 250, "Binningi", "both", True),
    "bingins": (680, 230, "Bingins 1145", "place", False),
    "binnins": (840, 230, "Binnins 1204", "place", False),
    "bignins": (1000, 230, "Bignins 1226", "place", False),
    "begnins": (1160, 230, "Begnins", "place", False),
    "pingo": (520, 180, "Pingo", "person", True),
    "pingon-a": (840, 170, "Pingon (α)", "person", True),
    "pinningos": (680, 280, "*Pinningos", "place", True),
    "pingos": (840, 280, "*Pingos / *Pingins", "place", True),
    "pingon-b": (1000, 280, "Pingon (β)", "person", True),
    "pionneins": (1160, 280, "Pionneins / château", "place", False),
    "binges": (1160, 190, "Binges / Benges", "place", False),
    # Rouergue (row ~360–400)
    "begoin": (600, 360, "Begoin 1148", "place", False),
    "begonin": (760, 360, "Begonin 1150", "place", False),
    "begonh": (920, 360, "Begonh", "place", False),
    "begon": (1080, 360, "Bégon", "both", False),
    "piconum": (1080, 410, "Piconum / Pigo", "place", False),
    "begonhes": (1240, 360, "Bégonhès…", "place", False),
    # Conques (row ~480–520) — between Rouergue and Lyonnais
    "conques-bego": (280, 490, "Bego, abbé de Conques 852", "person", False),
    "conques-begonis": (520, 490, "Begonis de Conchas 1078", "person", False),
    "conques-begonem": (760, 490, "abbatem Begonem 1087–1108", "person", False),
    "grimoard": (1000, 510, "de Pigon / de Picon", "both", False),
    # Lyonnais (row ~580)
    "adpigo": (360, 590, "Adpigo (832)", "place", False),
    "ad-pigo": (520, 590, "ad Pigo", "place", False),
    "pigotiere": (840, 590, "La Pigotière", "place", False),
    "picotiere": (1020, 590, "La Picotière", "place", False),
    # Provence / Aix (row ~680–760)
    "picono": (680, 690, "de Picono 1244", "person", False),
    "pigone": (860, 690, "de Pigone 1246", "person", False),
    "pinco": (860, 650, "de Pinco 1247", "person", False),
    "picont": (680, 740, "Picont / Picon", "person", False),
    "piconus": (860, 740, "Picono / Piconus", "person", False),
    "pierre-pigon": (1040, 740, "de Pigon / Pigono", "person", False),
    "pingon-aix": (1200, 690, "de Pingon", "person", False),
    "pigono-ou": (1200, 740, "Pigono ou Pingon", "person", False),
    "pignone": (1040, 650, "Pignone (Naples)", "person", False),
    "pignonus": (1200, 650, "Petrus Pignonus 1299", "person", False),
    # Savoy / Bugey (row ~840–920)
    "humbert": (860, 850, "de Pingone 1307", "person", False),
    "pingonis": (1040, 830, "Pingonis", "person", False),
    "pingon-aranc": (1040, 880, "Pingon (Aranc)", "person", False),
    "pingone": (1220, 830, "Pingone / Pingonius", "person", False),
    "pinconius": (1220, 880, "Pinconius 1643", "person", False),
    "pincon-forms": (1400, 910, "Pincon / Pinconus / Pinconio", "person", False),
    "pigoz": (1220, 930, "pigoz / Depingon", "person", False),
    # House seats and lordships (rows ~1000–1120; x follows centuries)
    "aix-place": (760, 1005, "Aix", "place", False),
    "equessery": (860, 1005, "Equessery", "place", False),
    "germi": (860, 1045, "Germi", "place", False),
    "la-motte": (980, 1005, "La Motte-Servolex", "place", False),
    "chateau-pingon": (980, 1045, "Château de Pingon", "place", False),
    "ferme-pingon": (980, 1085, "Ferme de Pingon", "place", False),
    "aranc-place": (980, 1125, "Aranc", "place", False),
    "salagnat": (840, 1085, "Salagnat", "place", False),
    "poncin": (840, 1125, "Poncin", "place", False),
    "cusy": (1140, 1005, "Cusy (baronnie)", "place", False),
    "prangin": (1140, 1045, "Prangin / Prangins", "place", False),
    "lochieu": (1140, 1085, "Lochieu (Colombier)", "place", False),
    "dole": (1140, 1125, "Dôle", "place", False),
    "marlioz": (1300, 1005, "Marlioz", "place", False),
    "sallenoves": (1300, 1045, "Sallenôves", "place", False),
    "culoz": (1300, 1085, "Culoz", "place", False),
    "premeyzel": (1300, 1125, "Premeyzel", "place", False),
    "montfort": (1430, 1005, "Montfort", "place", False),
    "bonvillaret": (1430, 1045, "Bonvillaret", "place", False),
    "crest": (1430, 1085, "Crest", "place", False),
    "feuillasse": (1430, 1125, "Feuillasse", "place", False),
    "feuillets": (1300, 1165, "Feuillets / Échelles", "place", False),
    "givors": (1460, 1165, "Givors / Saint-Cyr", "place", False),
    # Toponyms and parallel places (rows ~1235–1310)
    "theize": (300, 1240, "Theizé", "place", False),
    "la-selve": (480, 1240, "La Selve", "place", False),
    "conques-place": (360, 1285, "Conques", "place", False),
    "eynesse": (700, 1240, "Château de Picon (Eynesse)", "place", False),
    "pigonnet": (920, 1240, "Pigonnet", "place", False),
    "mollard": (1100, 1240, "Mollard Pingon", "place", False),
    "arpingon": (1280, 1240, "Arpingon", "place", False),
    "repingons": (920, 1285, "Repingons", "place", False),
    "repingonnes": (1080, 1285, "Repingonnes", "place", False),
    "montluel-pingon": (1260, 1285, "Le Pingon (Montluel)", "place", False),
    "pinget": (1420, 1240, "Pinget", "place", False),
    "pingon-rasht": (1420, 1285, "Pingon (Rasht)", "place", False),
}

# Optional English labels when the French label needs translation.
# Proper names and Latin forms stay as written.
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
    "eynesse": "Château de Picon (Eynesse)",
    "montluel-pingon": "Le Pingon (Montluel)",
    "conques-place": "Conques",
    "la-selve": "La Selve",
    "theize": "Theizé",
    "sallenoves": "Sallenôves",
}

EDGES: list[tuple[str, str, str]] = [
    # Germanic variants
    ("becco", "bego", "piste"),
    ("bego", "begonis", "var"),
    ("bego", "bigo", "var"),
    ("bego", "bicgo", "var"),
    ("bego", "bico", "var"),
    ("bigo", "picco", "var"),
    ("bigo", "bigon-fr", "var"),
    ("bego", "begue", "var"),
    ("begue", "begues", "var"),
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
    ("begoin", "begonin", "var"),
    ("begonin", "begonh", "var"),
    ("begonh", "begon", "var"),
    ("piconum", "begon", "id"),
    ("begon", "begonhes", "para"),
    ("picco", "piconum", "piste"),
    # Conques
    ("bego", "conques-bego", "var"),
    ("conques-bego", "conques-begonis", "var"),
    ("conques-begonis", "conques-begonem", "var"),
    ("conques-begonem", "grimoard", "piste"),
    ("conques-bego", "begoin", "piste"),
    ("ad-pigo", "conques-bego", "piste"),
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
    ("picono", "pinco", "piste"),
    ("pinco", "pinconius", "piste"),
    ("picono", "pierre-pigon", "piste"),
    ("pierre-pigon", "pigono-ou", "var"),
    ("pigono-ou", "pingon-aix", "var"),
    ("pingon-a", "pingon-aix", "piste"),
    ("pingon-b", "pingon-aix", "piste"),
    ("pingon-aix", "pignone", "para"),
    ("pignone", "pignonus", "var"),
    ("grimoard", "pignone", "para"),
    # Savoy
    ("pingon-aix", "humbert", "var"),
    ("humbert", "pingonis", "var"),
    ("humbert", "pingon-aranc", "var"),
    ("pingon-aranc", "pingone", "var"),
    ("pingone", "pinconius", "var"),
    ("pinconius", "pincon-forms", "var"),
    ("pingon-aranc", "pigoz", "var"),
    # House seats (variants / parallel)
    ("pingon-aix", "aix-place", "var"),
    ("aix-place", "equessery", "var"),
    ("aix-place", "germi", "var"),
    ("pingon-aranc", "la-motte", "var"),
    ("la-motte", "chateau-pingon", "var"),
    ("chateau-pingon", "ferme-pingon", "var"),
    ("pingon-aranc", "cusy", "var"),
    ("pingon-aranc", "prangin", "var"),
    ("prangin", "marlioz", "para"),
    ("prangin", "sallenoves", "para"),
    ("prangin", "culoz", "para"),
    ("prangin", "premeyzel", "para"),
    ("prangin", "montfort", "para"),
    ("prangin", "bonvillaret", "para"),
    ("prangin", "crest", "para"),
    ("pingon-aranc", "aranc-place", "var"),
    ("aranc-place", "salagnat", "var"),
    ("humbert", "poncin", "var"),
    ("prangin", "lochieu", "para"),
    ("prangin", "feuillasse", "para"),
    ("pingon-aranc", "feuillets", "para"),
    ("prangin", "givors", "para"),
    ("pingon-aranc", "dole", "para"),
    # Toponyms (parallel / stock)
    ("ad-pigo", "theize", "var"),
    ("begon", "la-selve", "var"),
    ("conques-bego", "conques-place", "var"),
    ("grimoard", "eynesse", "para"),
    ("pingon-aranc", "pigonnet", "para"),
    ("pingon-aranc", "mollard", "para"),
    ("pingon-aranc", "arpingon", "para"),
    ("pingon-aranc", "repingons", "para"),
    ("repingons", "repingonnes", "para"),
    ("pingon-aranc", "montluel-pingon", "para"),
    ("pingon-aranc", "pinget", "para"),
    ("pingon-aranc", "pingon-rasht", "para"),
]

ERAS = [
    (110, 250, "VIᵉ–VIIIᵉ"),
    (250, 400, "VIIIᵉ–IXᵉ"),
    (400, 560, "IXᵉ–XIᵉ"),
    (560, 720, "XIIᵉ"),
    (720, 900, "XIIIᵉ"),
    (900, 1060, "XIVᵉ–XVᵉ"),
    (1060, 1200, "XVIᵉ"),
    (1200, 1360, "XVIIᵉ–XVIIIᵉ"),
    (1360, 1500, "moderne"),
]

BRANCHES_FR = [
    (70, "Stock germanique"),
    (210, "Branche burgonde"),
    (360, "Branche rouergate"),
    (490, "Branche de Conques"),
    (590, "Branche lyonnaise"),
    (700, "Provence et Aix"),
    (860, "Savoie, Bugey, Turin"),
    (1045, "Seigneuries et demeures"),
    (1260, "Lieux Pingon"),
]
BRANCHES_EN = [
    (70, "Germanic stock"),
    (210, "Burgundian branch"),
    (360, "Rouergue branch"),
    (490, "Conques branch"),
    (590, "Lyonnais branch"),
    (700, "Provence and Aix"),
    (860, "Savoy, Bugey, Turin"),
    (1045, "Lordships and seats"),
    (1260, "Pingon places"),
]
ERAS_EN = [
    (110, 250, "6th–8th c."),
    (250, 400, "8th–9th c."),
    (400, 560, "9th–11th c."),
    (560, 720, "12th c."),
    (720, 900, "13th c."),
    (900, 1060, "14th–15th c."),
    (1060, 1200, "16th c."),
    (1200, 1360, "17th–18th c."),
    (1360, 1500, "modern"),
]

W, H = 1560, 1380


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


def node_box(nid: str, x: float, y: float, label: str, kind: str, recon: bool) -> str:
    w = max(88, 7.2 * len(label) + 16)
    h = 28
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
    ax, ay = NODES[a][0], NODES[a][1]
    bx, by = NODES[b][0], NODES[b][1]
    st = STYLE[kind]
    dash = f' stroke-dasharray="{st["dash"]}"' if st["dash"] else ""
    mx = (ax + bx) / 2
    d = f"M {ax:.1f} {ay:.1f} C {mx:.1f} {ay:.1f}, {mx:.1f} {by:.1f}, {bx:.1f} {by:.1f}"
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

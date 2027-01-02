#!/usr/bin/env python3
"""Build the onomastic name-tree SVG for chapitres.html#arbre-du-nom."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "pieces" / "name-tree" / "arbre-du-nom.svg"
NOTICES_OUT = ROOT / "pieces" / "name-tree" / "notices.json"

# Link styles: id/var = same dossier; piste = hypothesis; para = homonym;
# lieu = seat/toponym of the house (not a name variant).
STYLE = {
    "id": {"stroke": "#1e3d6e", "width": 3.2, "dash": None},
    "var": {"stroke": "#8f7328", "width": 2.8, "dash": None},
    "piste": {"stroke": "#a67c2a", "width": 2.2, "dash": "6 4"},
    "para": {"stroke": "#5c6370", "width": 2.2, "dash": "3 3"},
    # Quieter than name edges, but dark enough to read on the cream bands.
    "lieu": {"stroke": "#6b7380", "width": 2.0, "dash": None},
}

# Left strip reserved for branch labels; node boxes must stay clear of it.
LABEL_GUTTER = 228

# Layout aim: one readable left→right timeline.
# Top band = voie probable (Bego → Bigon). Next = hypothèse burgonde (dashed).
# Then lieux/surnoms avant Aix, then the documented Aix→Savoie spine,
# then parallel dossiers (same spellings, other people), then house places
# as a hub-and-spoke (not a fake name-variant chain).
# Nodes: id -> (x, y, label_fr, kind, reconstructed?)
# kind: person | place | both | branch
NODES: dict[str, tuple[float, float, str, str, bool]] = {
    # --- Voie probable : Bego / Bigon (y 55–140) ---
    "becco": (320, 70, "Becco / Becgo (VIᵉ s.)", "person", False),
    "bego": (490, 95, "Bego / Beggo", "person", False),
    "bico": (490, 135, "Bico (793)", "person", False),
    "begonis": (640, 55, "Begonis", "person", False),
    "bigo": (640, 95, "Bigo / Bigonem / Bigon", "person", False),
    "bicgo": (640, 135, "Bicgo", "person", False),
    "bigon-fr": (820, 55, "Bigon (Ermold, trad.)", "person", False),
    "picco": (820, 95, "Picco (816)", "person", False),
    "bego-wit": (820, 135, "Bego (Savigny, SV)", "person", False),
    "begue": (1020, 70, "Bègue / Bègues / Bégon", "person", False),
    "begues": (1220, 55, "Bègues (Lot, 1897)", "person", False),
    "bigon-it": (1220, 110, "Bigon (Italie)", "person", False),
    # --- Hypothèse burgonde (y 185–305) ---
    "bino": (320, 235, "Bino / Benno", "person", False),
    "binges": (320, 185, "Binges / Benges", "place", False),
    "bingo": (470, 220, "Bingo / Bingon", "person", True),
    "binningos": (470, 285, "*Binningos", "place", True),
    "pingo": (640, 185, "Pingo", "person", True),
    "bingins": (640, 235, "Bingins 1145", "place", False),
    "binningi": (640, 285, "Binningi", "both", True),
    "pingon-a": (840, 185, "Pingon (α)", "person", True),
    "binnins": (840, 235, "Binnins 1204", "place", False),
    "pinningos": (840, 285, "*Pinningos", "place", True),
    "bignins": (1040, 235, "Bignins 1226", "place", False),
    "pingos": (1040, 285, "*Pingos / *Pingins", "place", True),
    "begnins": (1240, 235, "Begnins", "place", False),
    "pingon-b": (1240, 285, "Pingon (β)", "person", True),
    "pionneins": (1440, 285, "Pionneins / château", "place", False),
    # --- Branche lyonnaise (y 340–395) ---
    "adpigo": (470, 355, "Adpigo (832)", "place", False),
    "ad-pigo": (660, 355, "ad Pigo", "place", False),
    "theize": (470, 400, "Theizé", "place", False),
    "pigotiere": (860, 355, "La Pigotière", "place", False),
    "picotiere": (1060, 355, "La Picotière", "place", False),
    # --- Branche rouergate (y 430–490) ---
    "begoin": (1020, 445, "Begoin 1148", "place", False),
    "begonin": (1200, 445, "Begonin 1150", "place", False),
    "begonh": (1380, 445, "Begonh", "place", False),
    "begon": (1560, 445, "Bégon", "both", False),
    "de-begono": (1750, 495, "de Begono / Begonis 1327", "person", False),
    "piconum": (1560, 495, "Piconum / Pigo", "place", False),
    "begonhes": (1740, 445, "Bégonhès…", "place", False),
    "la-selve": (1380, 495, "La Selve", "place", False),
    # --- Sur le Rhin : Bingen (y 460–510) ---
    "pinge": (470, 470, "Bingen : Pinge (821)", "place", False),
    "pinguia": (660, 470, "Pinguia (983)", "place", False),
    "de-pinguia": (860, 470, "de Pinguia (Hildegarde)", "person", False),
    "rozelino": (660, 510, "Rozelino Pingonis 1064", "person", False),
    "henricus-pinguensis": (900, 510, "Henricus Pinguensis 1221", "person", False),
    "pigo-lux": (1130, 500, "Pigo (Luxembourg 1324)", "person", False),
    # --- Branche de Conques / Guyenne (y 530–600) ---
    "conques-bego": (340, 555, "Bego, abbé de Conques 852", "person", False),
    "conques-place": (340, 600, "Conques", "place", False),
    "conques-begonis": (580, 555, "Begonis de Conchas 1078", "person", False),
    "conques-begonem": (840, 555, "abbatem Begonem 1087–1108", "person", False),
    "grimoard": (1120, 555, "de Pigon / de Picon", "both", False),
    "de-picone": (1340, 530, "de Picone / ecclesia", "both", False),
    "de-pico": (1340, 580, "de Pico 1126–1274", "person", False),
    "pinconus-montcaret": (1560, 555, "Pinconus (Montcaret)", "person", False),
    # --- Chaîne documentée Aix → Savoie (y 640–780) ---
    "henry-1225": (960, 655, "Henry de Pingon 1225", "person", False),
    "picont": (960, 700, "Picont / Picon", "person", False),
    "picono": (1140, 655, "de Picono 1244", "person", False),
    "piconus": (1140, 710, "Picono / Piconus", "person", False),
    "pigone": (1340, 655, "de Pigone 1246", "person", False),
    "pierre-pigon": (1340, 710, "de Pigon / Pigono", "person", False),
    "pinco": (1340, 760, "de Pinco 1247", "person", False),
    "pigono-ou": (1540, 655, "Pigono ou Pingon", "person", False),
    "pingon-aix": (1540, 710, "de Pingon", "person", False),
    "de-pigono": (1540, 760, "de Pigono", "person", False),
    "humbert": (1740, 655, "de Pingone 1307", "person", False),
    "pingonis": (1740, 710, "Pingonis", "person", False),
    "pingon-aranc": (1740, 760, "Pingon (Aranc)", "person", False),
    "pingone": (1920, 655, "Pingone / Pingonius", "person", False),
    "pinconius": (1920, 710, "Pinconius 1643", "person", False),
    "pigoz": (1920, 760, "pigoz / Depingon", "person", False),
    "aix-place": (1140, 800, "Aix", "place", False),
    "pigonnet": (1740, 800, "Pigonnet", "place", False),
    # --- Homonymes: under the forms they echo (y 840–920); seat rail is below ---
    "piconis-grenoble": (400, 850, "Piconis (vers 1100)", "person", False),
    "pango-ovorio": (680, 850, "Pango (Ovorio 1133)", "person", False),
    "picino-1040": (400, 910, "Picino (1040)", "place", False),
    "estra-pangueti": (700, 910, "Estra Pangueti (v. 1140)", "place", False),
    "les-picons": (980, 910, "Les Picons (Vaunaveys)", "place", False),
    "les-pangons": (980, 955, "Les Pangons (Margès)", "place", False),
    "piconus-pinerolo": (1000, 850, "Piconus (Pinerolo 1183)", "person", False),
    "pinguins": (1180, 910, "Pinguins (Vienne 1234)", "person", False),
    "pinzonus": (1180, 850, "Pinzonus / Pinzanus", "person", False),
    "de-pingono": (1460, 900, "de Pingono (Novare)", "person", False),
    "pinconus-chieri": (1620, 850, "Pinconus (Chieri)", "person", False),
    "de-pigono-genes": (1550, 942, "de Pigono (Gênes 1255)", "person", False),
    "picon-pincon-1310": (1220, 942, "de Picon / de Pinçon 1310", "person", False),
    "pignonus": (1720, 900, "Petrus Pignonus 1299", "person", False),
    "pignone": (1880, 900, "Pignone (Naples)", "person", False),
    "pincon-forms": (1920, 850, "Pincon / Pinconus / Pinconio", "person", False),
    "pingon-rasht": (1800, 940, "Pingon (Rasht)", "place", False),
    # --- Lieux: main rail + sub-rail; Cusy titles from Cusy; packed hang rows ---
    "culoz": (964, 1005, "Culoz", "place", False),
    "cusy": (1084, 1005, "Cusy (baronnie)", "place", False),
    "premeyzel": (1204, 1005, "Premeyzel", "place", False),
    "saint-ange": (1306, 1005, "Saint-Ange", "place", False),
    "la-motte": (1433, 1005, "La Motte-Servolex", "place", False),
    "poncin": (1585, 1005, "Poncin", "place", False),
    "chambery": (1685, 1005, "Chambéry", "place", False),
    "turin": (1840, 1005, "Turin / Casa del Pingone", "place", False),
    "chateau-pingon": (1433, 1055, "Château de Pingon", "place", False),
    "lochieu": (1585, 1055, "Lochieu (Colombier)", "place", False),
    "ferme-pingon": (1433, 1105, "Ferme de Pingon", "place", False),
    "la-paliere": (1585, 1105, "La Palière", "place", False),
    "prangin": (933, 1110, "Prangin / Prangins", "place", False),
    "marlioz": (1058, 1110, "Marlioz", "place", False),
    "sallenoves": (1154, 1110, "Sallenôves", "place", False),
    "montfort": (1250, 1110, "Montfort", "place", False),
    "bonvillaret": (1292, 1160, "Bonvillaret", "place", False),
    "crest": (904, 1160, "Crest", "place", False),
    "la-cueille": (1000, 1160, "La Cueille", "place", False),
    "feuillan": (1096, 1160, "Feuillan", "place", False),
    "saint-ours": (1192, 1160, "Saint-Ours", "place", False),
    "montluel-pingon": (960, 1240, "Le Pingon (Montluel)", "place", False),
    "pinget": (1096, 1240, "Pinget", "place", False),
    "repingons": (1196, 1240, "Repingons", "place", False),
    "aranc-place": (1296, 1240, "Aranc", "place", False),
    "feuillets": (1432, 1240, "Feuillets / Échelles", "place", False),
    "feuillasse": (1568, 1240, "Feuillasse", "place", False),
    "nantua": (1668, 1240, "Nantua", "place", False),
    "givors": (1830, 1240, "Givors / Saint-Cyr", "place", False),
    "dole": (1980, 1240, "Dôle", "place", False),
    "mollard": (2100, 1240, "Mollard Pingon", "place", False),
    "arpingon": (2210, 1240, "Arpingon", "place", False),
    "repingonnes": (1196, 1290, "Repingonnes", "place", False),
    "salagnat": (1296, 1290, "Salagnat", "place", False),
    "rougemont": (1400, 1290, "Rougemont", "place", False),
    "moutiers": (1568, 1290, "Moûtiers", "place", False),
    "annecy": (1668, 1290, "Annecy", "place", False),
    "blaye": (1830, 1290, "Saint-Sauveur-de-Blaye", "place", False),
    "etrepigney": (1980, 1290, "Étrepigney", "place", False),
    "villarembert": (2100, 1290, "Villarembert", "place", False),
    "lyon-canonica": (1830, 1340, "Lyon (canonicat)", "place", False),
}

LABELS_EN: dict[str, str] = {
    "pigono-ou": "Pigono or Pingon",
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
    "de-picone": "de Picone / church",
    "de-pico": "de Pico 1126–1274",
    "pinconus-montcaret": "Pinconus (Montcaret)",
    "de-pigono": "de Pigono",
    "de-pigono-genes": "de Pigono (Genoa 1255)",
    "pinge": "Bingen: Pinge (821)",
    "de-pinguia": "de Pinguia (Hildegard)",
    "piconis-grenoble": "Piconis (c. 1100)",
    "pango-ovorio": "Pango (Ovorio 1133)",
    "picino-1040": "Picino (1040)",
    "estra-pangueti": "Estra Pangueti (c. 1140)",
    "les-picons": "Les Picons (Vaunaveys)",
    "les-pangons": "Les Pangons (Margès)",
    "piconus-pinerolo": "Piconus (Pinerolo 1183)",
    "pinzonus": "Pinzonus / Pinzanus",
    "pinconus-chieri": "Pinconus (Chieri)",
    "de-pingono": "de Pingono (Novara)",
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
    "chambery": "Chambéry",
    "turin": "Turin / Casa del Pingone",
    "annecy": "Annecy",
    "moutiers": "Moûtiers",
    "feuillan": "Feuillan",
    "saint-ours": "Saint-Ours",
    "saint-ange": "Saint-Ange",
    "la-cueille": "La Cueille",
    "etrepigney": "Étrepigney",
    "rougemont": "Rougemont",
    "nantua": "Nantua",
    "la-paliere": "La Palière",
    "blaye": "Saint-Sauveur-de-Blaye",
    "lyon-canonica": "Lyon (canonry)",
    "villarembert": "Villarembert",
}

EDGES: list[tuple[str, str, str]] = [
    # --- Voie probable : same count / same stem (solid) ---
    ("becco", "bego", "piste"),
    ("bego", "begonis", "var"),
    ("bego", "bigo", "var"),
    ("bego", "bicgo", "var"),
    ("bego", "bico", "var"),
    ("bigo", "picco", "var"),
    ("bigo", "bigon-fr", "var"),
    ("bigon-fr", "begue", "var"),
    ("begue", "begues", "var"),
    ("begue", "bigon-it", "para"),
    ("bego", "bego-wit", "var"),
    # Bridge of the probable path toward later surname forms
    ("picco", "adpigo", "piste"),
    ("begue", "begoin", "piste"),
    ("begue", "conques-bego", "piste"),
    # --- Hypothèse burgonde (dashed only) ---
    ("bino", "bingo", "piste"),
    ("bino", "binningos", "piste"),
    ("bingo", "binges", "var"),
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
    ("pingon-b", "pionneins", "var"),
    # --- Rhin ---
    ("pinge", "pinguia", "var"),
    ("pinguia", "de-pinguia", "var"),
    ("pinguia", "rozelino", "para"),
    ("de-pinguia", "henricus-pinguensis", "var"),
    ("pinzonus", "pinguins", "para"),
    # --- Lyonnais ---
    ("adpigo", "ad-pigo", "var"),
    ("adpigo", "theize", "var"),
    ("ad-pigo", "pigotiere", "piste"),
    ("pigotiere", "picotiere", "var"),
    ("ad-pigo", "grimoard", "piste"),
    # --- Rouergue village ---
    ("begoin", "begonin", "var"),
    ("begonin", "begonh", "var"),
    ("begonh", "begon", "var"),
    ("piconum", "begon", "id"),
    ("begon", "begonhes", "var"),
    ("begonh", "la-selve", "var"),
    ("piconum", "picono", "piste"),
    ("begon", "de-begono", "var"),
    ("de-begono", "pigono-ou", "piste"),
    ("pigo-lux", "piconum", "para"),
    # --- Conques / Guyenne ---
    ("conques-bego", "conques-begonis", "var"),
    ("conques-begonis", "conques-begonem", "var"),
    ("conques-begonem", "grimoard", "piste"),
    ("conques-bego", "conques-place", "var"),
    ("grimoard", "de-picone", "var"),
    ("grimoard", "de-pico", "var"),
    ("grimoard", "pinconus-montcaret", "piste"),
    ("de-pico", "pinconus-montcaret", "var"),
    ("grimoard", "picono", "piste"),
    ("de-pico", "picono", "piste"),
    ("pinconus-montcaret", "piconus", "piste"),
    # --- Documented Aix → Savoie spine ---
    ("henry-1225", "picono", "var"),
    ("grimoard", "henry-1225", "piste"),
    ("picono", "pigone", "id"),
    ("picono", "piconus", "var"),
    ("picono", "picont", "var"),
    ("picono", "pinco", "piste"),
    ("piconus", "pierre-pigon", "var"),
    ("pierre-pigon", "pigono-ou", "var"),
    ("pierre-pigon", "de-pigono", "var"),
    ("pigono-ou", "pingon-aix", "var"),
    ("de-pigono", "pingon-aix", "var"),
    ("picono", "aix-place", "var"),
    ("pingon-aix", "pigonnet", "var"),
    ("pingon-aix", "humbert", "var"),
    ("humbert", "pingonis", "var"),
    ("humbert", "pingon-aranc", "var"),
    ("pingon-aranc", "pingone", "var"),
    ("pingone", "pinconius", "var"),
    ("pingon-aranc", "pigoz", "var"),
    # --- Homonyms: dotted echo to the matching form on the chain / Guyenne ---
    ("piconis-grenoble", "piconus", "para"),
    ("piconis-grenoble", "piconus-pinerolo", "para"),
    ("pango-ovorio", "piconus-pinerolo", "para"),
    ("picino-1040", "piconis-grenoble", "para"),
    ("estra-pangueti", "piconis-grenoble", "para"),
    ("les-picons", "piconis-grenoble", "para"),
    ("les-pangons", "pango-ovorio", "para"),
    ("piconus", "piconus-pinerolo", "para"),
    ("pinconus-montcaret", "pinconus-chieri", "para"),
    ("pinzonus", "pinconus-chieri", "var"),
    ("pingon-aix", "de-pingono", "para"),
    ("pinco", "pinzonus", "para"),
    ("de-pigono", "de-pigono-genes", "para"),
    ("pinzonus", "picon-pincon-1310", "para"),
    ("pignonus", "pignone", "var"),
    ("pingone", "pignone", "para"),
    ("pingonis", "pignonus", "para"),
    ("pinconius", "pincon-forms", "para"),
    ("pingon-aranc", "pingon-rasht", "para"),
    ("piconus-pinerolo", "pinzonus", "para"),
    ("pinconus-chieri", "de-pingono", "para"),
    # --- House seats: groups + Cusy titles from Cusy; rail heads hang in build() ---
    ("la-motte", "chateau-pingon", "lieu"),
    ("poncin", "lochieu", "lieu"),
    ("chateau-pingon", "ferme-pingon", "lieu"),
    ("lochieu", "la-paliere", "lieu"),
    ("cusy", "prangin", "lieu"),
    ("cusy", "marlioz", "lieu"),
    ("cusy", "sallenoves", "lieu"),
    ("cusy", "montfort", "lieu"),
    ("cusy", "bonvillaret", "lieu"),
    ("prangin", "crest", "lieu"),
    ("marlioz", "la-cueille", "lieu"),
    ("sallenoves", "feuillan", "lieu"),
    ("montfort", "saint-ours", "lieu"),
    ("givors", "blaye", "lieu"),
    ("givors", "lyon-canonica", "lieu"),
    ("dole", "etrepigney", "lieu"),
    ("feuillasse", "moutiers", "lieu"),
    ("nantua", "annecy", "lieu"),
    ("aranc-place", "salagnat", "lieu"),
    ("aranc-place", "rougemont", "lieu"),
    ("mollard", "villarembert", "lieu"),
    ("repingons", "repingonnes", "lieu"),
]

# Shared seat rails below the homonym band.
# Main rail: two feeders from the chain; short ticks to early seats.
# Sub-rail: two drops from the main rail; short ticks to later seats.
SEAT_RAIL_Y = 968.0
SEAT_SUBRAIL_Y = 1205.0
SEAT_RAIL_FEEDERS: list[tuple[str, float]] = [
    ("aix-place", 1340.0),
    ("pigonnet", 1780.0),
]
SEAT_SUBRAIL_FEEDERS: list[float] = [1490.0, 1900.0]
SEAT_RAIL_HANG: list[str] = [
    "culoz", "cusy", "premeyzel", "saint-ange", "la-motte", "poncin",
    "chambery", "turin",
]
SEAT_SUBRAIL_HANG: list[str] = [
    "montluel-pingon", "pinget", "repingons", "aranc-place",
    "feuillets", "feuillasse", "nantua", "givors", "dole", "mollard", "arpingon",
]

ERAS = [
    (210, 380, "VIᵉ–VIIIᵉ"),
    (380, 560, "VIIIᵉ–IXᵉ"),
    (560, 760, "IXᵉ–XIᵉ"),
    (760, 960, "XIIᵉ"),
    (960, 1180, "XIIIᵉ"),
    (1180, 1380, "XIVᵉ–XVᵉ"),
    (1380, 1580, "XVIᵉ"),
    (1580, 1780, "XVIIᵉ–XVIIIᵉ"),
    (1780, 2040, "moderne"),
]

BRANCHES_FR = [
    (70, "Voie probable : Bego / Bigon", "branch-germanique"),
    (220, "Hypothèse : Bingo / Binningi", "branch-burgonde"),
    (355, "Branche lyonnaise", "branch-lyonnaise"),
    (445, "Branche rouergate", "branch-rouergate"),
    (490, "Sur le Rhin : Bingen", "branch-bingen"),
    (555, "Branche de Conques", "branch-conques"),
    (700, "Chaîne d’Aix à la Savoie", "branch-provence"),
    (860, "Homonymes et parallèles", "branch-savoie"),
    (1180, "Lieux de la maison", "branch-seigneuries"),
]
BRANCHES_EN = [
    (70, "Probable path: Bego / Bigon", "branch-germanique"),
    (220, "Hypothesis: Bingo / Binningi", "branch-burgonde"),
    (355, "Lyonnais branch", "branch-lyonnaise"),
    (445, "Rouergue branch", "branch-rouergate"),
    (490, "On the Rhine: Bingen", "branch-bingen"),
    (555, "Conques branch", "branch-conques"),
    (700, "Aix-to-Savoy chain", "branch-provence"),
    (860, "Homonyms and parallels", "branch-savoie"),
    (1180, "Seats of the house", "branch-seigneuries"),
]
ERAS_EN = [
    (210, 380, "6th–8th c."),
    (380, 560, "8th–9th c."),
    (560, 760, "9th–11th c."),
    (760, 960, "12th c."),
    (960, 1180, "13th c."),
    (1180, 1380, "14th–15th c."),
    (1380, 1580, "16th c."),
    (1580, 1780, "17th–18th c."),
    (1780, 2040, "modern"),
]

W, H = 2320, 1400
# Extend the last era band to the canvas edge.
ERAS[-1] = (1780, W, ERAS[-1][2])
ERAS_EN[-1] = (1780, W, ERAS_EN[-1][2])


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


def attach_point(nid: str, tx: float, ty: float, lang: str) -> tuple[float, float]:
    """Point on the box border of nid, facing toward (tx, ty)."""
    x, y, label_fr, _kind, _recon = NODES[nid]
    label = node_label(nid, label_fr, lang)
    w, h = box_metrics(label)
    dx, dy = tx - x, ty - y
    if abs(dx) < 1e-6 and abs(dy) < 1e-6:
        return x, y
    hw, hh = w / 2, h / 2
    sx = hw / abs(dx) if dx else float("inf")
    sy = hh / abs(dy) if dy else float("inf")
    s = min(sx, sy)
    return x + dx * s, y + dy * s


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
    return f"""<g class="nt-node nt-{kind}" data-id="{esc(nid)}" tabindex="0" role="button">
  {dual}
  <rect x="{x0:.1f}" y="{y0:.1f}" width="{w:.1f}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="1.4"/>
  <text x="{x:.1f}" y="{y + 4:.1f}" text-anchor="middle" font-size="13" font-family="Source Serif 4, Georgia, serif"{italic} fill="#1a1f2a">{esc(label)}</text>
</g>"""


def edge_path(a: str, b: str, kind: str, lang: str, eid: int) -> str:
    ax, ay = NODES[a][0], NODES[a][1]
    bx, by = NODES[b][0], NODES[b][1]
    x1, y1 = attach_point(a, bx, by, lang)
    x2, y2 = attach_point(b, ax, ay, lang)
    st = STYLE[kind]
    dash = f' stroke-dasharray="{st["dash"]}"' if st["dash"] else ""
    # Lieu / para: short orthogonal stubs; avoid long diagonal sweeps across cards.
    if kind in ("lieu", "para"):
        if abs(ax - bx) < 36 or abs(ay - by) < 36:
            d = f"M {x1:.1f} {y1:.1f} L {x2:.1f} {y2:.1f}"
        elif kind == "para" and ay < by - 80:
            # Drop beside the upper node, then across at the lower band (homonym echoes).
            mid_x = ax + (40 if bx >= ax else -40)
            d = (
                f"M {x1:.1f} {y1:.1f} L {mid_x:.1f} {y1:.1f} "
                f"L {mid_x:.1f} {y2:.1f} L {x2:.1f} {y2:.1f}"
            )
        elif kind == "lieu":
            # Horizontal first, then drop at the seat’s own x — no shared vertical trunk.
            d = f"M {x1:.1f} {y1:.1f} L {x2:.1f} {y1:.1f} L {x2:.1f} {y2:.1f}"
        else:
            d = f"M {x1:.1f} {y1:.1f} L {x1:.1f} {y2:.1f} L {x2:.1f} {y2:.1f}"
    elif abs(ay - by) < 20:
        mx = (x1 + x2) / 2
        d = f"M {x1:.1f} {y1:.1f} C {mx:.1f} {y1:.1f}, {mx:.1f} {y2:.1f}, {x2:.1f} {y2:.1f}"
    elif abs(ax - bx) < 20:
        my = (y1 + y2) / 2
        d = f"M {x1:.1f} {y1:.1f} C {x1:.1f} {my:.1f}, {x2:.1f} {my:.1f}, {x2:.1f} {y2:.1f}"
    else:
        d = (
            f"M {x1:.1f} {y1:.1f} "
            f"C {x2:.1f} {y1:.1f}, {x2:.1f} {y1:.1f}, {x2:.1f} {y2:.1f}"
        )
    return (
        f'<path class="nt-edge nt-edge-{kind}" data-edge="{eid}" '
        f'data-from="{esc(a)}" data-to="{esc(b)}" d="{d}" fill="none" '
        f'stroke="{st["stroke"]}" stroke-width="{st["width"]}" '
        f'stroke-linecap="round"{dash} />'
    )


def check_layout(lang: str) -> list[str]:
    """AABB overlap and gutter clearance checks."""
    issues: list[str] = []
    boxes: list[tuple[str, float, float, float, float]] = []
    for nid, (x, y, label_fr, _k, _r) in NODES.items():
        label = node_label(nid, label_fr, lang)
        w, h = box_metrics(label)
        x0, y0, x1, y1 = x - w / 2, y - h / 2, x + w / 2, y + h / 2
        if x0 < LABEL_GUTTER - 2:
            issues.append(f"{nid}: left edge {x0:.0f} enters label gutter {LABEL_GUTTER}")
        if x1 > W - 4:
            issues.append(f"{nid}: right edge {x1:.0f} past canvas {W}")
        if y1 > H - 4:
            issues.append(f"{nid}: bottom edge {y1:.0f} past canvas {H}")
        boxes.append((nid, x0, y0, x1, y1))
    for i, (a, ax0, ay0, ax1, ay1) in enumerate(boxes):
        for b, bx0, by0, bx1, by1 in boxes[i + 1 :]:
            if ax0 < bx1 - 2 and ax1 > bx0 + 2 and ay0 < by1 - 2 and ay1 > by0 + 2:
                issues.append(f"overlap {a} × {b}")
    return issues


def seat_rail_paths(lang: str) -> list[str]:
    """Main rail (2 chain feeders) + sub-rail (2 drops) + short ticks; no comb through homonyms."""
    st = STYLE["lieu"]
    stroke = st["stroke"]
    width = st["width"]
    parts: list[str] = []

    def ticks(rail_y: float, hang: list[str], rail_id: str) -> list[float]:
        xs: list[float] = []
        for nid in hang:
            if nid not in NODES:
                continue
            x = NODES[nid][0]
            xs.append(x)
            top = attach_point(nid, x, rail_y - 40, lang)[1]
            parts.append(
                f'<path class="nt-edge nt-edge-lieu nt-seat-tick" data-edge="seat-tick-{esc(nid)}" '
                f'data-from="{rail_id}" data-to="{esc(nid)}" '
                f'd="M {x:.1f} {rail_y:.1f} L {x:.1f} {top:.1f}" fill="none" '
                f'stroke="{stroke}" stroke-width="{width}" stroke-linecap="round"/>'
            )
        return xs

    hang_xs = ticks(SEAT_RAIL_Y, SEAT_RAIL_HANG, "seat-rail")
    sub_xs = ticks(SEAT_SUBRAIL_Y, SEAT_SUBRAIL_HANG, "seat-subrail")
    all_xs = hang_xs + sub_xs
    if not all_xs:
        return parts
    x0 = min(all_xs) - 12
    x1 = max(all_xs) + 12
    parts.insert(
        0,
        f'<path class="nt-edge nt-edge-lieu nt-seat-rail" data-edge="seat-rail" '
        f'd="M {x0:.1f} {SEAT_RAIL_Y:.1f} L {x1:.1f} {SEAT_RAIL_Y:.1f}" fill="none" '
        f'stroke="{stroke}" stroke-width="{width}" stroke-linecap="round"/>',
    )
    parts.insert(
        1,
        f'<path class="nt-edge nt-edge-lieu nt-seat-rail" data-edge="seat-subrail" '
        f'd="M {x0:.1f} {SEAT_SUBRAIL_Y:.1f} L {x1:.1f} {SEAT_SUBRAIL_Y:.1f}" fill="none" '
        f'stroke="{stroke}" stroke-width="{width}" stroke-linecap="round"/>',
    )
    for i, fx in enumerate(SEAT_SUBRAIL_FEEDERS):
        parts.insert(
            2 + i,
            f'<path class="nt-edge nt-edge-lieu nt-seat-feeder" data-edge="seat-subfeeder-{i}" '
            f'data-from="seat-rail" data-to="seat-subrail" '
            f'd="M {fx:.1f} {SEAT_RAIL_Y:.1f} L {fx:.1f} {SEAT_SUBRAIL_Y:.1f}" fill="none" '
            f'stroke="{stroke}" stroke-width="{width}" stroke-linecap="round"/>',
        )
    for i, (src, fx) in enumerate(SEAT_RAIL_FEEDERS):
        if src not in NODES:
            continue
        sy = NODES[src][1]
        y_from = attach_point(src, fx, SEAT_RAIL_Y, lang)[1]
        sx = attach_point(src, fx, SEAT_RAIL_Y, lang)[0]
        if abs(sx - fx) < 8:
            d = f"M {sx:.1f} {y_from:.1f} L {fx:.1f} {SEAT_RAIL_Y:.1f}"
        else:
            mid_y = min(sy + 28, SEAT_RAIL_Y - 8)
            d = (
                f"M {sx:.1f} {y_from:.1f} L {sx:.1f} {mid_y:.1f} "
                f"L {fx:.1f} {mid_y:.1f} L {fx:.1f} {SEAT_RAIL_Y:.1f}"
            )
        parts.insert(
            i,
            f'<path class="nt-edge nt-edge-lieu nt-seat-feeder" data-edge="seat-feeder-{i}" '
            f'data-from="{esc(src)}" data-to="seat-rail" d="{d}" fill="none" '
            f'stroke="{stroke}" stroke-width="{width}" stroke-linecap="round"/>',
        )
    return parts



def build(*, lang: str = "fr") -> str:
    eras = ERAS if lang == "fr" else ERAS_EN
    branches = BRANCHES_FR if lang == "fr" else BRANCHES_EN
    if lang == "fr":
        title = "Arbre taxonomique du nom Pingon"
        desc = (
            "Continuité des graphies du nom, des formes les plus anciennes à Pingon. "
            "Trait plein bleu : identification de source. "
            "Trait plein or : variantes d’un même dossier. "
            "Trait tireté ocre : piste ou hypothèse. "
            "Trait pointillé gris : même graphie ou forme voisine dans un autre dossier. "
            "Trait gris : siège ou toponyme de la maison."
        )
    else:
        title = "Taxonomic tree of the name Pingon"
        desc = (
            "Continuity of the name’s spellings, from the earliest forms to Pingon. "
            "Solid blue stroke: source identification. "
            "Solid gold: variants in the same dossier. "
            "Dashed ochre: lead or hypothesis. "
            "Dotted gray: the same spelling or a neighbouring form in another dossier. "
            "Gray stroke: seat or toponym of the house."
        )
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
        f'role="img" aria-labelledby="nt-title nt-desc" class="name-tree-svg" '
        f'data-lang="{lang}">',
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
            f'font-size="14" font-family="IBM Plex Sans, sans-serif" '
            f'fill="#1c3568" font-weight="600">{esc(label)}</text>'
        )
    for y, _label, bid in branches:
        # Homonyms sit under the chain forms they echo (mid band); seats fill below.
        x2 = W - 10
        parts.append(
            f'<line x1="{LABEL_GUTTER}" y1="{y}" x2="{x2}" y2="{y}" '
            f'stroke="#c9c3b4" stroke-width="1" stroke-dasharray="3 5" opacity=".7"/>'
        )
    for i, (a, b, k) in enumerate(EDGES):
        parts.append(edge_path(a, b, k, lang, i))
    # Seat rail after name/para edges so ticks sit under the chain, above the cards.
    parts.extend(seat_rail_paths(lang))
    for nid, (x, y, label_fr, kind, recon) in NODES.items():
        label = node_label(nid, label_fr, lang)
        parts.append(node_box(nid, x, y, label, kind, recon))
    # Branch labels last, with a cream plate so boxes never cover them.
    for y, label, bid in branches:
        tw = max(110, 7.2 * len(label) + 18)
        parts.append(
            f'<g class="nt-node nt-branch" data-id="{esc(bid)}" tabindex="0" role="button">'
            f'<rect x="6" y="{y - 12}" width="{tw:.1f}" height="22" rx="4" '
            f'fill="#f5f7fb" stroke="#efe4c4" stroke-width="1"/>'
            f'<text x="12" y="{y + 4}" font-size="12" '
            f'font-family="Fraunces, Georgia, serif" fill="#6f581c" font-weight="600">'
            f"{esc(label)}</text></g>"
        )
    parts.append("</svg>")
    return "\n".join(parts)


# Notices: sourced from chapitres / monographie / dig notes. Soft claims stay soft.
# No em dashes. Rasht is a place only. Pignone is a parallel spelling only.
NOTICES: dict[str, dict[str, dict[str, str]]] = {}


def _n(nid: str, kind: str, title_fr: str, title_en: str, fr: str, en: str, href: str = "") -> None:
    NOTICES[nid] = {
        "kind": kind,
        "title": {"fr": title_fr, "en": title_en},
        "summary": {"fr": fr, "en": en},
        "href": href,
    }


def _build_notices() -> None:
    _n(
        "branch-germanique",
        "branch",
        "Voie probable : Bego / Bigon",
        "Probable path: Bego / Bigon",
        "C’est la voie la plus probable du nom. Un vieux prénom germanique, Bego, déjà porté au VIᵉ siècle par le comte Becco de Clermont, puis par le comte Bégon, s’écrit Begonis, Bigo, Bigonem, Bigon, Bicgo, Bico, Picco, Bègue et Bègues. De ce tronc partent, en tireté, les ponts vers Adpigo, Conques et Bégon / Piconum, puis vers la chaîne documentée d’Aix.",
        "This is the more probable path of the name. An old Germanic forename, Bego, already borne in the sixth century by Count Becco of Clermont, then by Count Bégon, is written Begonis, Bigo, Bigonem, Bigon, Bicgo, Bico, Picco, Bègue and Bègues. From this stem dashed bridges lead toward Adpigo, Conques and Bégon / Piconum, then toward the documented chain of Aix.",
        "chapitres.html#arbre-du-nom",
    )
    _n(
        "branch-burgonde",
        "branch",
        "Hypothèse : Bingo / Binningi",
        "Hypothesis: Bingo / Binningi",
        "Cette bande est une hypothèse possible, non une filiation établie. Elle part de Bino, de Bingo et des Binningi de Begnins, avec ses châteaux et le bassin de Prangins, vers Pingo puis Pingon (α), ou vers *Pinningos et Pingon (β). Aucune source n’établit le lien ; la voie la plus probable reste Bego / Bigo / Bigon. Pionneins et Binges tiennent un stock voisin.",
        "This band is a possible hypothesis, not an established filiation. It starts from Bino, Bingo and the Binningi of Begnins, with its castles and the Prangins basin, toward Pingo then Pingon (α), or toward *Pinningos and Pingon (β). No source establishes the link; the more probable path remains Bego / Bigo / Bigon. Pionneins and Binges hold a neighbouring stock.",
        "chapitres.html#begnins-binningi",
    )
    _n(
        "branch-bingen",
        "branch",
        "Sur le Rhin : Bingen / Pinguia",
        "On the Rhine: Bingen / Pinguia",
        "Cette bande réunit les formes en Ping- du Rhin : la ville de Bingen, écrite Pinge et Pinguia, ceux qui en portent le nom, et le témoin Rozelino Pingonis de 1064. Elle éclaire le nom, sans filiation vers la maison.",
        "This band gathers the Ping- forms of the Rhine: the town of Bingen, written Pinge and Pinguia, those who bear its name, and the witness Rozelino Pingonis of 1064. It sheds light on the name, with no filiation toward the house.",
        "chapitres.html#bingen",
    )
    _n(
        "branch-rouergate",
        "branch",
        "Branche rouergate",
        "Rouergue branch",
        "La branche rouergate part du même prénom, devenu le village de Begoin, puis Bégon, à La Selve, que le latin des cartulaires rend par Piconum et Pigo, avec la commanderie templière et le voisinage de Cassagnes-Bégonhès.",
        "The Rouergue branch starts from the same forename, become the village of Begoin, then Bégon, at La Selve, which the Latin of the cartularies renders as Piconum and Pigo, with the Templar commandery and the neighbourhood of Cassagnes-Bégonhès.",
        "chapitres.html#begon-piconum",
    )
    _n(
        "branch-conques",
        "branch",
        "Branche de Conques",
        "Conques branch",
        "La branche de Conques, en Rouergue, porte le prénom Bego dès 852, puis Begonis et Begonem, et, dans les mêmes décennies, le surnom « de Pigon » et « de Picon » de Grimoardus, au XIᵉ siècle, plus d’un siècle et demi avant les actes d’Aix.",
        "The Conques branch, in the Rouergue, bears the forename Bego from 852, then Begonis and Begonem, and, in the same decades, the surname “de Pigon” and “de Picon” of Grimoardus, in the eleventh century, more than a century and a half before the acts of Aix.",
        "chapitres.html#plus-loin-quaix",
    )
    _n(
        "branch-lyonnaise",
        "branch",
        "Branche lyonnaise",
        "Lyonnais branch",
        "La branche lyonnaise garde, en 832, Adpigo ou ad Pigo, à Theizé, que les éditeurs lisent dans La Pigotière d’Oingt. Le IXᵉ siècle réunit ainsi le comte en B et en P, le lieu Pigo du Lyonnais et l’abbé Bego du Rouergue.",
        "The Lyonnais branch keeps, in 832, Adpigo or ad Pigo, at Theizé, which the editors read in La Pigotière of Oingt. The ninth century thus gathers the count in B and in P, the place Pigo of the Lyonnais and Abbot Bego of the Rouergue.",
        "chapitres.html#adpigo",
    )
    _n(
        "branch-provence",
        "branch",
        "Chaîne d’Aix à la Savoie",
        "Aix-to-Savoy chain",
        "Ici commence la continuité documentée de la maison, et sa suite savoisienne. À Aix : de Picono en 1244, de Pigone en 1246, de Pigon et de Pigono en 1256, puis de Pingon, dans les actes de 1332 et de 1337. En Bugey et en Savoie : de Pingone, Pingonis, Pingon à Aranc, Pingone et Pingonius à Turin, la maison-forte de La Motte, Cusy, Prangin et les offices de Chambéry. Guichenon, Emmanuel-Philibert et l’arrêt de 1779 retiennent cette souche.",
        "Here begins the documented continuity of the house, and its Savoyard continuation. At Aix: de Picono in 1244, de Pigone in 1246, de Pigon and de Pigono in 1256, then de Pingon, in the deeds of 1332 and 1337. In Bugey and Savoy: de Pingone, Pingonis, Pingon at Aranc, Pingone and Pingonius at Turin, the manor of La Motte, Cusy, Prangin and the offices of Chambéry. Guichenon, Emmanuel-Philibert and the judgment of 1779 retain this stem.",
        "monographie.html#savoy",
    )
    _n(
        "branch-savoie",
        "branch",
        "Homonymes et parallèles",
        "Homonyms and parallels",
        "Même graphie ne veut pas dire même famille. Chaque homonyme est placé sous la forme à laquelle il fait écho, et relié en pointillé : Piconis vers 1100 près de Grenoble, l’estra Pangueti de 1140, Les Picons de Vaunaveys, Les Pangons de Margès, Pango à Ovorio en 1133, Piconus de Pinerolo à Piconus d’Aix, le lieu Picino de 1040, Pinconus de Chieri à Pinconus de Montcaret, de Pingono de Novare à de Pingon d’Aix, Pignone et Petrus Pignonus à Pingone / Pingonis, Pinconius aux formes Pincon, le Pingon du Rasht à Pingon d’Aranc. Parallèles à comparer, non à fusionner. La suite savoisienne est sur la bande « Chaîne d’Aix à la Savoie ».",
        "The same spelling does not mean the same family. Each homonym sits under the form it echoes, linked with a dotted stroke: Piconis about 1100 near Grenoble, the estra Pangueti of 1140, Les Picons of Vaunaveys, Les Pangons of Margès, Pango at Ovorio in 1133, Piconus of Pinerolo to Piconus of Aix, the place Picino of 1040, Pinconus of Chieri to Pinconus of Montcaret, de Pingono of Novara to de Pingon of Aix, Pignone and Petrus Pignonus to Pingone / Pingonis, Pinconius to the Pincon forms, the Pingon of Rasht to Pingon of Aranc. Parallels to compare, not to merge. The Savoyard continuation is on the “Aix-to-Savoy chain” band.",
        "chapitres.html#pignone-provence-naples",
    )
    _n(
        "branch-seigneuries",
        "branch",
        "Lieux de la maison",
        "Seats of the house",
        "Les sièges et toponymes où la maison fixe le nom, rangés sous la chaîne par siècles. Sous la bande des homonymes, une barre grise porte les sièges : deux courtes descentes depuis la chaîne alimentent la barre, une seconde barre plus bas reçoit les sièges plus tardifs, et chaque siège (ou un petit groupe vraiment lié : La Motte et son château, Mollard Pingon et Villarembert, Repingons et Repingonnes, les offices de Gaspard) pend par une courte verticale, sans traverser les homonymes ni enchaîner des lieux sans rapport. Les homonymes, juste sous les graphies auxquelles ils font écho, restent en pointillé.",
        "The seats and toponyms where the house fixes the name, set under the chain by centuries. Below the homonym band, a gray rail carries the seats: two short drops from the chain feed the rail, a second rail lower down receives the later seats, and each seat (or a small genuinely related group: La Motte and its château, Mollard Pingon and Villarembert, Repingons and Repingonnes, Gaspard’s offices) hangs by a short vertical tick, without crossing the homonyms or chaining unrelated places. The homonyms, just under the spellings they echo, stay dotted.",
        "chapitres.html#titres",
    )

    people = {
        "becco": (
            "Becco / Becgo (VIᵉ s.)",
            "Becco / Becgo (6th c.)",
            "Le comte Becco, ou Becgo, de Clermont apparaît au VIᵉ siècle chez Grégoire de Tours. Il ouvre, dans l’arbre du nom, la série des formes germaniques en Bego dont Pingon peut se lire comme une continuation illustre.",
            "Count Becco, or Becgo, of Clermont appears in the sixth century in Gregory of Tours. He opens, on the name tree, the series of Germanic Bego forms of which Pingon may be read as an illustrious continuation.",
            "chapitres.html#bego-bigon",
        ),
        "bego": (
            "Bego / Beggo",
            "Bego / Beggo",
            "Bego, ou Beggo, est le prénom germanique que les chartes déclinent en Begonis, Bigo, Bicgo et Picco. Depoin et le cartulaire de Savigny le placent parmi les comtes de Paris ; l’arbre du nom le tient pour le tronc commun des branches qui mènent à Pingon.",
            "Bego, or Beggo, is the Germanic forename that the charters decline as Begonis, Bigo, Bicgo and Picco. Depoin and the Savigny cartulary place him among the counts of Paris; the name tree holds him as the common stem of the branches that lead to Pingon.",
            "chapitres.html#bego-bigon",
        ),
        "begonis": (
            "Begonis",
            "Begonis",
            "Begonis est la forme latine du génitif de Bego, fréquente dans les chartes carolingiennes. Elle annonce les écritures Begonem et Begonh que le Rouergue et Conques portent ensuite.",
            "Begonis is the Latin genitive form of Bego, frequent in Carolingian charters. It foreshadows the writings Begonem and Begonh that the Rouergue and Conques later bear.",
            "chapitres.html#bego-bigon",
        ),
        "bigo": (
            "Bigo / Bigonem / Bigon",
            "Bigo / Bigonem / Bigon",
            "Bigo, Bigonem et Bigon sont les graphies du même comte dans les sources parisiennes et lyonnaises. Ermold le Noir et les traductions françaises retiennent Bigon ; l’Italie connaît aussi un Bigon parallèle.",
            "Bigo, Bigonem and Bigon are spellings of the same count in the Parisian and Lyonnais sources. Ermold the Black and the French translations keep Bigon; Italy also knows a parallel Bigon.",
            "chapitres.html#bego-bigon",
        ),
        "bicgo": (
            "Bicgo",
            "Bicgo",
            "Bicgo est une graphie rare du même dossier Bego, conservée dans les variantes que l’arbre du nom réunit sous le trait or des formes d’une même source.",
            "Bicgo is a rare spelling of the same Bego dossier, kept among the variants that the name tree gathers under the gold stroke of forms from one source.",
            "chapitres.html#bego-bigon",
        ),
        "bico": (
            "Bico (793)",
            "Bico (793)",
            "Bico apparaît en 793 dans le dossier germanique du prénom. Avec Becco et Bego, il nourrit la piste qui, de siècle en siècle, mène aux graphies en Pi- de Pingon.",
            "Bico appears in 793 in the Germanic dossier of the forename. With Becco and Bego, it feeds the lead that, century by century, reaches the Pi- spellings of Pingon.",
            "chapitres.html#bego-bigon",
        ),
        "picco": (
            "Picco (816)",
            "Picco (816)",
            "Le comte Picco meurt en 816. Seize ans plus tard, Adpigo paraît à Theizé : le IXᵉ siècle réunit ainsi, dans un même temps, le comte en B et en P et le lieu Pigo du Lyonnais.",
            "Count Picco dies in 816. Sixteen years later, Adpigo appears at Theizé: the ninth century thus gathers, in the same time, the count in B and in P and the place Pigo of the Lyonnais.",
            "chapitres.html#adpigo",
        ),
        "bigon-fr": (
            "Bigon (Ermold, trad.)",
            "Bigon (Ermold, tr.)",
            "Les traductions d’Ermold le Noir écrivent Bigon pour le comte. Cette forme française rapproche déjà Bego des graphies en -gon que Pingon portera.",
            "The translations of Ermold the Black write Bigon for the count. This French form already brings Bego close to the -gon spellings that Pingon will bear.",
            "chapitres.html#bego-bigon",
        ),
        "bego-wit": (
            "Bego (Savigny, SV)",
            "Bego (Savigny, SV)",
            "Le cartulaire de Savigny, charte 18, et Saint-Victor de Marseille nomment Bego dans le même dossier comtal. L’arbre le place à côté de Picco et de Bigon.",
            "The Savigny cartulary, charter 18, and Saint-Victor of Marseille name Bego in the same comital dossier. The tree places him beside Picco and Bigon.",
            "chapitres.html#bego-bigon",
        ),
        "begue": (
            "Bègue / Bègues / Bégon",
            "Bègue / Bègues / Bégon",
            "Bègue, Bègues et Bégon sont les formes romanes du prénom. Ferdinand Lot, dans Romania en 1897, les étudie ; de là descend la branche rouergate de Begoin et de Bégon à La Selve.",
            "Bègue, Bègues and Bégon are the Romance forms of the forename. Ferdinand Lot, in Romania in 1897, studies them; from there descends the Rouergue branch of Begoin and of Bégon at La Selve.",
            "chapitres.html#begon-piconum",
        ),
        "begues": (
            "Bègues (Lot, 1897)",
            "Bègues (Lot, 1897)",
            "L’article de Ferdinand Lot sur « Bègues » (Romania, 1897) fixe la lecture romane du prénom. L’arbre du nom le place entre Bègue et le Bigon d’Italie, en parallèle.",
            "Ferdinand Lot’s article on “Bègues” (Romania, 1897) fixes the Romance reading of the forename. The name tree places it between Bègue and the Bigon of Italy, in parallel.",
            "chapitres.html#begon-piconum",
        ),
        "bigon-it": (
            "Bigon (Italie)",
            "Bigon (Italy)",
            "Un Bigon d’Italie paraît en parallèle du dossier français. L’arbre le relie en trait pointillé : forme voisine, autre dossier, sans filiation inventée.",
            "A Bigon of Italy appears in parallel with the French dossier. The tree links it with a dotted stroke: a neighbouring form, another dossier, with no invented filiation.",
            "chapitres.html#arbre-du-nom",
        ),
        "bino": (
            "Bino / Benno",
            "Bino / Benno",
            "Bino, ou Benno, ouvre la branche burgonde. De lui partent Bingo et les Binningi, dont Begnins garde le souvenir toponymique jusqu’au XIIᵉ siècle. Le lien vers Pingon reste une hypothèse possible, non une filiation établie.",
            "Bino, or Benno, opens the Burgundian branch. From him come Bingo and the Binningi, of which Begnins keeps the toponymic memory into the twelfth century. The link toward Pingon remains a possible hypothesis, not an established filiation.",
            "chapitres.html#begnins-binningi",
        ),
        "bingo": (
            "Bingo / Bingon",
            "Bingo / Bingon",
            "Bingo, ou Bingon, est la lecture reconstruite, à titre d’hypothèse possible, des Binningi à Pingo, puis à Pingon. L’arbre la garde comme une hypothèse onomastique possible, qu’aucune source n’établit ; la voie la plus probable reste Bego / Bigo / Bigon.",
            "Bingo, or Bingon, is the reconstructed reading, as a possible hypothesis, from the Binningi to Pingo, then to Pingon. The tree keeps it as a possible onomastic hypothesis, which no source establishes; the more probable path remains Bego / Bigo / Bigon.",
            "chapitres.html#begnins-binningi",
        ),
        "pingo": (
            "Pingo",
            "Pingo",
            "Pingo est l’étape reconstruite, hypothétique, entre Bingo et Pingon (α). Elle tient une piste burgonde relevant d’une hypothèse possible, à côté de Begnins et de Prangins, sans source qui l’établisse.",
            "Pingo is the reconstructed, hypothetical step between Bingo and Pingon (α). It holds a Burgundian lead belonging to a possible hypothesis, beside Begnins and Prangins, with no source that establishes it.",
            "chapitres.html#begnins-binningi",
        ),
        "pingon-a": (
            "Pingon (α)",
            "Pingon (α)",
            "Pingon (α) désigne, sur l’arbre, l’aboutissement hypothétique de la piste Bingo → Pingo relevant d’une hypothèse possible. C’est une lecture onomastique possible, à côté de la chaîne documentée d’Aix et de la voie plus probable Bego / Bigo / Bigon.",
            "Pingon (α) marks, on the tree, the hypothetical outcome of the Bingo → Pingo lead belonging to a possible hypothesis. It is a possible onomastic reading, beside the documented chain of Aix and the more probable path Bego / Bigo / Bigon.",
            "chapitres.html#arbre-du-nom",
        ),
        "pingon-b": (
            "Pingon (β)",
            "Pingon (β)",
            "Pingon (β) suit la piste *Pinningos → *Pingos, cousine de Begnins. Pionneins et son château, en Dombes, tiennent le même stock.",
            "Pingon (β) follows the *Pinningos → *Pingos lead, cousin to Begnins. Pionneins and its castle, in the Dombes, hold the same stock.",
            "chapitres.html#autres-pingon",
        ),
        "conques-bego": (
            "Bego, abbé de Conques 852",
            "Bego, abbot of Conques 852",
            "En 852, Bego est abbé de Conques. Le cartulaire, édité par Desjardins, ouvre ainsi la branche rouergate du prénom, un siècle avant Begonis de Conchas.",
            "In 852, Bego is abbot of Conques. The cartulary, edited by Desjardins, thus opens the Rouergue branch of the forename, a century before Begonis de Conchas.",
            "chapitres.html#plus-loin-quaix",
        ),
        "conques-begonis": (
            "Begonis de Conchas 1078",
            "Begonis de Conchas 1078",
            "Begonis de Conchas paraît en 1078 dans le cartulaire de Conques. La forme rejoint Begonem et, bientôt, le surnom de Pigon porté par Grimoardus.",
            "Begonis de Conchas appears in 1078 in the Conques cartulary. The form joins Begonem and, soon, the surname de Pigon borne by Grimoardus.",
            "chapitres.html#plus-loin-quaix",
        ),
        "conques-begonem": (
            "abbatem Begonem 1087–1108",
            "abbatem Begonem 1087–1108",
            "L’abbé Begonem tient Conques de 1087 à 1108. Dans les mêmes décennies, Grimoardus s’écrit de Pigon et de Picon : le Rouergue porte déjà le nom plus d’un siècle et demi avant Aix.",
            "Abbot Begonem holds Conques from 1087 to 1108. In the same decades, Grimoardus writes himself de Pigon and de Picon: the Rouergue already bears the name more than a century and a half before Aix.",
            "chapitres.html#plus-loin-quaix",
        ),
        "grimoard": (
            "de Pigon / de Picon",
            "de Pigon / de Picon",
            "Grimoardus, au XIᵉ siècle, s’écrit de Pigon et de Picon dans le cartulaire de Conques, et Grimoardum de Picone à La Réole en 1087. C’est la souche de la maison de Picon sur la Dordogne, vers de Picono d’Aix.",
            "Grimoardus, in the eleventh century, writes himself de Pigon and de Picon in the Conques cartulary, and Grimoardum de Picone at La Réole in 1087. It is the stem of the house of Picon on the Dordogne, toward de Picono of Aix.",
            "chapitres.html#guyenne-picon",
        ),
        "de-picone": (
            "de Picone / ecclesia",
            "de Picone / church",
            "L’ecclesia de Picone est confirmée à Saint-Florent par les bulles de 1122, 1142 et 1146. Grimoardum de Picone paraît à La Réole en 1087.",
            "The ecclesia de Picone is confirmed to Saint-Florent by the bulls of 1122, 1142 and 1146. Grimoardum de Picone appears at La Réole in 1087.",
            "chapitres.html#guyenne-picon",
        ),
        "de-pico": (
            "de Pico 1126–1274",
            "de Pico 1126–1274",
            "Grimoardo de Pico témoigne à La Réole en 1126 ; Grimoardus de Pico rend hommage en 1274. Le prénom Grimoardus et le fief de Pico / Picon se suivent.",
            "Grimoardo de Pico witnesses at La Réole in 1126; Grimoardus de Pico does homage in 1274. The forename Grimoardus and the fief of Pico / Picon continue.",
            "chapitres.html#guyenne-picon",
        ),
        "pinconus-montcaret": (
            "Pinconus (Montcaret)",
            "Pinconus (Montcaret)",
            "Petrus Pinconus signe à Montcaret sur le rouleau H 3466, face au château de Picon. La même graphie Pinconus revient à Chieri : deux hommes, deux dossiers ; l’arbre les relie en pointillé.",
            "Petrus Pinconus signs at Montcaret on roll H 3466, facing the château de Picon. The same spelling Pinconus returns at Chieri: two men, two dossiers; the tree links them with a dotted stroke.",
            "chapitres.html#guyenne-picon",
        ),
        "picono": (
            "de Picono 1244",
            "de Picono 1244",
            "Le 16 juin 1244, à Aix, un témoin s’écrit de Picono dans le cartulaire de Saint-Victor. C’est l’une des plus anciennes graphies aixoises du nom de la maison.",
            "On 16 June 1244, at Aix, a witness writes himself de Picono in the Saint-Victor cartulary. It is one of the oldest Aix spellings of the house’s name.",
            "chapitres.html#aix",
        ),
        "pigone": (
            "de Pigone 1246",
            "de Pigone 1246",
            "En 1246, la même main aixoise s’écrit de Pigone. Les éditeurs lisent Picono vel Pigone : identification de source, trait bleu sur l’arbre.",
            "In 1246, the same Aix hand writes itself de Pigone. The editors read Picono vel Pigone: a source identification, blue stroke on the tree.",
            "chapitres.html#aix",
        ),
        "pinco": (
            "de Pinco 1247",
            "de Pinco 1247",
            "En mai 1247, Vuillermus de Pinco témoigne pour la chartreuse de Saint-Hugon. Le c de Pinco annonce le Pinconius que Goussancourt latinise en 1643.",
            "In May 1247, Vuillermus de Pinco witnesses for the charterhouse of Saint-Hugon. The c of Pinco foreshadows the Pinconius that Goussancourt latinizes in 1643.",
            "chapitres.html#arbre-du-nom",
        ),
        "picont": (
            "Picont / Picon",
            "Picont / Picon",
            "Picont et Picon sont des graphies aixoises du même dossier. Elles rejoignent Picono et Piconus avant que la maison n’écrive de Pingon.",
            "Picont and Picon are Aix spellings of the same dossier. They join Picono and Piconus before the house writes de Pingon.",
            "chapitres.html#aix",
        ),
        "piconus": (
            "Picono / Piconus",
            "Picono / Piconus",
            "Picono et Piconus déclinent le nom à Aix au XIIIᵉ siècle. De là sortent de Pigon, Pigono, puis de Pingon, dans les actes de 1332 et de 1337.",
            "Picono and Piconus decline the name at Aix in the thirteenth century. From there come de Pigon, Pigono, then de Pingon, in the deeds of 1332 and 1337.",
            "chapitres.html#aix",
        ),
        "pierre-pigon": (
            "de Pigon / Pigono",
            "de Pigon / Pigono",
            "De Pigon et Pigono paraissent à Aix en 1256. La tradition du Pigonnet tient de la famille de Pigon, présente autour d’Aix depuis l’époque du roi René.",
            "De Pigon and Pigono appear at Aix in 1256. The tradition of the Pigonnet holds from the de Pigon family, present around Aix since the time of King René.",
            "chapitres.html#pigonnet",
        ),
        "pingon-aix": (
            "de Pingon",
            "de Pingon",
            "De Pingon est la forme que la maison porte à Aix, puis en Bugey et en Savoie. Guichenon, Emmanuel-Philibert et l’arrêt de 1779 en font la souche reconnue.",
            "De Pingon is the form the house bears at Aix, then in Bugey and Savoy. Guichenon, Emmanuel-Philibert and the judgment of 1779 make it the recognised stem.",
            "monographie.html#antiquite",
        ),
        "pigono-ou": (
            "Pigono or Pingon",
            "Pigono or Pingon",
            "Pigono or Pingon : les deux écritures se côtoient dans le dossier aixois avant que Pingon ne l’emporte dans les actes savoyards.",
            "Pigono or Pingon: the two writings sit side by side in the Aix dossier before Pingon prevails in the Savoyard acts.",
            "chapitres.html#aix",
        ),
        "de-pigono": (
            "de Pigono",
            "de Pigono",
            "De Pigono est la forme latine aixoise que portent Adelasia, Bermond, Blacas, Pierre le notaire et Jean. Noël Coulet y voit « une vieille lignée aixoise, noble à l’origine ». Artefeuil l’écrit « de Pigono or Pingon ».",
            "De Pigono is the Aix Latin form borne by Adelasia, Bermond, Blacas, Pierre the notary and Jean. Noël Coulet sees there “an old lineage of Aix, noble in origin”. Artefeuil writes “de Pigono or Pingon”.",
            "chapitres.html#aix-xiiie",
        ),
        "piconis-grenoble": (
            "Piconis (vers 1100)",
            "Piconis (c. 1100)",
            "Johannes Piconis tient une chabanaria dans le fief de Jarento de Balma, vers 1100. La mention suit les hommes de Genevrea, que l’index lit comme Le Genevrey, commune de Vif. L’acte ne nomme pas sa paroisse. Parallèle de graphie, sans filiation établie.",
            "Johannes Piconis holds a chabanaria in the fief of Jarento de Balma, about 1100. The mention follows the men of Genevrea, which the index reads as Le Genevrey, commune of Vif. The act does not name his parish. A spelling parallel, with no established filiation.",
            "arbre.html#johannes-piconis-grenoble-1095",
        ),
        "pango-ovorio": (
            "Pango (Ovorio 1133)",
            "Pango (Ovorio 1133)",
            "Le 2 janvier 1133, à Ovorio, l’édition imprime le témoin « iohannis pango ». L’index écrit aussi Pangus, et date le lieu de 1153. Le manuscrit n’a pas été vu. Parallèle onomastique, sans acte de parenté.",
            "On 2 January 1133, at Ovorio, the edition prints the witness “iohannis pango”. The index also writes Pangus, and dates the place to 1153. The manuscript has not been seen. An onomastic parallel, with no act of kinship.",
            "arbre.html#johannes-pango-ovorio-1133",
        ),
        "piconus-pinerolo": (
            "Piconus (Pinerolo 1183)",
            "Piconus (Pinerolo 1183)",
            "Johannes Piconus, moine à Pinerolo en 1183, porte la même forme Piconus que les actes d’Aix, dans un autre dossier. Le même prénom et une forme voisine paraissent vers 1100 chez Johannes Piconis, près de Grenoble. Neuf ans plus tard, Michael Pinzonus paraît à Chieri.",
            "Johannes Piconus, monk at Pinerolo in 1183, bears the same form Piconus as the acts of Aix, in another dossier. The same forename and a neighbouring form appear about 1100 in Johannes Piconis, near Grenoble. Nine years later, Michael Pinzonus appears at Chieri.",
            "chapitres.html#piemont-pinzonus",
        ),
        "pinzonus": (
            "Pinzonus / Pinzanus",
            "Pinzonus / Pinzanus",
            "Michael Pinzonus, aussi Pinzanus, est juré de Chieri en 1192 et 1199. Ballada Pinzonus y siège en 1273.",
            "Michael Pinzonus, also Pinzanus, is a sworn man of Chieri in 1192 and 1199. Ballada Pinzonus sits there in 1273.",
            "chapitres.html#piemont-pinzonus",
        ),
        "pinconus-chieri": (
            "Pinconus (Chieri)",
            "Pinconus (Chieri)",
            "Ballada Pinconus, aussi Pinzonus, est conseiller de Chieri en 1273, deux ans avant Jacques de Pingon. La graphie Pinconus est déjà celle de Petrus à Montcaret : même écriture, autre personne, autre dossier.",
            "Ballada Pinconus, also Pinzonus, is a councillor of Chieri in 1273, two years before Jacques de Pingon. The spelling Pinconus is already that of Petrus at Montcaret: the same writing, another person, another dossier.",
            "chapitres.html#piemont-pinzonus",
        ),
        "de-pingono": (
            "de Pingono (Novare)",
            "de Pingono (Novara)",
            "Bonacursus de Pingono siège au conseil de Novare le 25 avril 1246, aux côtés d’Iulianus, fils de feu Pingonus. Forme voisine de de Pingon d’Aix ; le pont reste une piste, non une identification.",
            "Bonacursus de Pingono sits on the council of Novara on 25 April 1246, beside Iulianus, son of the late Pingonus. A form neighbouring de Pingon of Aix; the bridge remains a lead, not an identification.",
            "chapitres.html#piemont-pinzonus",
        ),
        "pignone": (
            "Pignone (Naples)",
            "Pignone (Naples)",
            "À Naples, la maison Pignone, venue de Provence avec Charles Iᵉʳ d’Anjou, porte un nom voisin. L’arbre la place en parallèle : graphie parallèle seulement, sans fusion avec Pingon du Rasht ni avec la chaîne d’Aix.",
            "At Naples, the Pignone house, come from Provence with Charles I of Anjou, bears a neighbouring name. The tree places it in parallel: a parallel spelling only, with no merger with Pingon of Rasht or with the Aix chain.",
            "chapitres.html#arbre-du-nom",
        ),
        "pignonus": (
            "Petrus Pignonus 1299",
            "Petrus Pignonus 1299",
            "Petrus Pignonus paraît en 1299-1300 dans le dossier napolitain. Forme latine de Pignone, elle reste une parallèle du nom, non une filiation de la Maison de Pingon.",
            "Petrus Pignonus appears in 1299-1300 in the Neapolitan dossier. A Latin form of Pignone, it remains a parallel of the name, not a filiation of the house of Pingon.",
            "chapitres.html#arbre-du-nom",
        ),
        "humbert": (
            "de Pingone 1307",
            "de Pingone 1307",
            "Humbert de Pingon, chanoine de Saint-Paul de Lyon, témoigne le 7 décembre 1307 du traité entre Jean de Chabut et Humbert, sire de Thoire et de Villars. L’acte écrit de Pingone : forme savoisienne déjà fixée.",
            "Humbert de Pingon, canon of Saint-Paul of Lyon, witnesses on 7 December 1307 the treaty between Jean de Chabut and Humbert, lord of Thoire and Villars. The act writes de Pingone: a Savoyard form already fixed.",
            "chapitres.html#titres",
        ),
        "pingonis": (
            "Pingonis",
            "Pingonis",
            "Pingonis est la forme latine des notaires de Poncin et de Chambéry. Humbertus Pingonis de Poncino souscrit à Sion le 31 août 1446 ; les protocoles ducaux la reprennent.",
            "Pingonis is the Latin form of the notaries of Poncin and Chambéry. Humbertus Pingonis de Poncino signs at Sion on 31 August 1446; the ducal protocols take it up.",
            "chapitres.html#poncin-notaires",
        ),
        "pingon-aranc": (
            "Pingon (Aranc)",
            "Pingon (Aranc)",
            "À Aranc, la maison écrit Pingon dans les registres et sur la porte de grange (« A. Pingon », 1798). La lignée vivante part de Jean-Antoine, marié à Boyeux en 1644.",
            "At Aranc, the house writes Pingon in the registers and on the barn door (“A. Pingon”, 1798). The living line starts from Jean-Antoine, married at Boyeux in 1644.",
            "monographie.html#aranc",
        ),
        "pingone": (
            "Pingone / Pingonius",
            "Pingone / Pingonius",
            "À Turin, Emmanuel-Philibert signe Pingone et Pingonius. Historien de la maison de Savoie, il fixe dans ses ouvrages la graphie savoisienne du nom.",
            "At Turin, Emmanuel-Philibert signs Pingone and Pingonius. Historian of the house of Savoy, he fixes in his works the Savoyard spelling of the name.",
            "monographie.html#savoy",
        ),
        "pinconius": (
            "Pinconius 1643",
            "Pinconius 1643",
            "Goussancourt, en 1643, latinise le nom en Pinconius. La forme rejoint le de Pinco de 1247 et les Pincon / Pinconus / Pinconio des registres.",
            "Goussancourt, in 1643, latinizes the name as Pinconius. The form joins the de Pinco of 1247 and the Pincon / Pinconus / Pinconio of the registers.",
            "chapitres.html#arbre-du-nom",
        ),
        "pincon-forms": (
            "Pincon / Pinconus / Pinconio",
            "Pincon / Pinconus / Pinconio",
            "Pincon, Pinconus et Pinconio sont les variantes que les notaires et les latinistes écrivent au XVIIᵉ siècle, autour de Pinconius.",
            "Pincon, Pinconus and Pinconio are the variants that notaries and Latinists write in the seventeenth century, around Pinconius.",
            "chapitres.html#arbre-du-nom",
        ),
        "pigoz": (
            "pigoz / Depingon",
            "pigoz / Depingon",
            "Les registres d’Aranc écrivent pigoz ; Depingon apparaît aussi. Ce sont des graphies locales de Pingon, non un second nom de maison.",
            "The registers of Aranc write pigoz; Depingon also appears. These are local spellings of Pingon, not a second house name.",
            "monographie.html#aranc",
        ),
    }
    people.update({
        "rozelino": (
            "Rozelino Pingonis (1064)",
            "Rozelino Pingonis (1064)",
            "Le 2 mai 1064, près de l’abbaye d’Andlau, en Alsace, « Rozelino Pingonis » est témoin d’un acte de l’archevêque de Mayence. On y lit Rozelin, fils ou homme de Pingo, ou un homme de Bingen. C’est la plus ancienne écriture connue de Pingonis. La parenté avec la maison n’est pas dite.",
            "On 2 May 1064, near the abbey of Andlau, in Alsace, “Rozelino Pingonis” witnesses an act of the archbishop of Mainz. One may read Rozelin, son or man of Pingo, or a man of Bingen. It is the oldest known writing of Pingonis. Kinship with the house is not stated.",
            "arbre.html#rozelino-pingonis-1064",
        ),
        "de-pinguia": (
            "de Pinguia (Hildegarde)",
            "de Pinguia (Hildegard)",
            "De Pinguia veut dire « de Bingen ». Le prévôt Henri le porte en 1123, l’avoué Walbert en 1148, le chevalier Reginbodo en 1181 ; sainte Hildegarde, abbesse au Rupertsberg, est la plus illustre de ces porteurs du nom.",
            "De Pinguia means “of Bingen”. The provost Henry bears it in 1123, the advocate Walbert in 1148, the knight Reginbodo in 1181; Saint Hildegard, abbess on the Rupertsberg, is the most illustrious of these bearers of the name.",
            "arbre.html#hildegarde-bingen",
        ),
        "henricus-pinguensis": (
            "Henricus Pinguensis (1221–1230)",
            "Henricus Pinguensis (1221–1230)",
            "Maître Henri de Bingen, chanoine et croisé, est nommé par deux papes, en 1221 et en 1227, puis notaire de l’évêque de Hildesheim en 1230. Il vit dans les années d’Henry d’Aix, 1225 ; ce sont deux hommes, et la parenté n’est pas dite.",
            "Master Henry of Bingen, canon and crusader, is named by two popes, in 1221 and in 1227, then notary to the bishop of Hildesheim in 1230. He lives in the years of Henry of Aix, 1225; they are two men, and kinship is not stated.",
            "arbre.html#maitre-henri-bingen-1221",
        ),
        "pinguins": (
            "Pinguins (Vienne 1234)",
            "Pinguins (Vienne 1234)",
            "Jean Pinguins fait son testament à Vienne, sur le Rhône, le 26 octobre 1234. C’est la forme en Ping- la plus proche des premiers actes d’Aix. La parenté n’est pas dite.",
            "Jean Pinguins makes his will at Vienne, on the Rhône, on 26 October 1234. It is the form in Ping- closest to the first acts of Aix. Kinship is not stated.",
            "arbre.html#jean-pinguins-vienne-1234",
        ),
    })
    for nid, (tf, te, fr, en, href) in people.items():
        _n(nid, "person", tf, te, fr, en, href)

    places = {
        "pinge": (
            "Bingen : Pinge (821)",
            "Bingen: Pinge (821)",
            "Bingen, sur le Rhin, est le Bingium des Romains. Les chartes l’écrivent Pinger marca en 757, Pinge en 821 et Pingua en 824. B et P s’y échangent, comme le suppose la piste de Bingo à Pingo.",
            "Bingen, on the Rhine, is the Bingium of the Romans. The charters write it Pinger marca in 757, Pinge in 821 and Pingua in 824. B and P change places there, as the trail from Bingo to Pingo supposes.",
            "chapitres.html#bingen",
        ),
        "pinguia": (
            "Pinguia (983)",
            "Pinguia (983)",
            "Pinguia est, depuis 983, le nom latin courant de Bingen, à côté de Bingin et de Bingun au début du XIᵉ siècle.",
            "Pinguia is, from 983, the usual Latin name of Bingen, beside Bingin and Bingun at the beginning of the eleventh century.",
            "chapitres.html#bingen",
        ),
        "binges": (
            "Binges / Benges",
            "Binges / Benges",
            "La commune de Binges, autrefois Benges, tient le même stock burgonde que Begnins et Bingo. L’arbre la place à côté de la branche des Binningi.",
            "The commune of Binges, formerly Benges, holds the same Burgundian stock as Begnins and Bingo. The tree places it beside the Binningi branch.",
            "chapitres.html#autres-pingon",
        ),
        "binningos": (
            "*Binningos",
            "*Binningos",
            "*Binningos est la forme reconstruite dont dérivent Bingins, Binnins, Bignins et Begnins. L’arbre la propose en italique, comme une étape possible de la piste burgonde.",
            "*Binningos is the reconstructed form from which Bingins, Binnins, Bignins and Begnins derive. The tree offers it in italics, as a possible step of the Burgundian lead.",
            "chapitres.html#begnins-binningi",
        ),
        "binningi": (
            "Binningi",
            "Binningi",
            "Les Binningi sont le peuple ou le groupe dont Begnins garde le nom. L’hypothèse possible Bingo → Pingon s’appuie sur cette continuité toponymique du bassin de Prangins ; aucune source ne l’établit.",
            "The Binningi are the people or group of which Begnins keeps the name. The possible Bingo → Pingon hypothesis rests on this toponymic continuity of the Prangins basin; no source establishes it.",
            "chapitres.html#begnins-binningi",
        ),
        "bingins": (
            "Bingins 1145",
            "Bingins 1145",
            "Bingins apparaît en 1145. C’est la première écriture datée de la série qui mène à Begnins.",
            "Bingins appears in 1145. It is the first dated writing of the series that leads to Begnins.",
            "chapitres.html#begnins-binningi",
        ),
        "binnins": (
            "Binnins 1204",
            "Binnins 1204",
            "Binnins, en 1204, poursuit la chaîne Bingins → Bignins → Begnins.",
            "Binnins, in 1204, continues the chain Bingins → Bignins → Begnins.",
            "chapitres.html#begnins-binningi",
        ),
        "bignins": (
            "Bignins 1226",
            "Bignins 1226",
            "Bignins, en 1226, est l’avant-dernière forme avant Begnins.",
            "Bignins, in 1226, is the penultimate form before Begnins.",
            "chapitres.html#begnins-binningi",
        ),
        "begnins": (
            "Begnins",
            "Begnins",
            "Begnins, sur le Léman, garde le nom des Binningi. Ses châteaux et le bassin de Prangins ancrent la branche burgonde de l’arbre du nom.",
            "Begnins, on Lake Geneva, keeps the name of the Binningi. Its castles and the Prangins basin anchor the Burgundian branch of the name tree.",
            "chapitres.html#begnins-binningi",
        ),
        "pinningos": (
            "*Pinningos",
            "*Pinningos",
            "*Pinningos est la lecture reconstruite parallèle à *Binningos, sur une piste hypothétique possible vers Pingon (β) et Pionneins.",
            "*Pinningos is the reconstructed reading parallel to *Binningos, on a possible hypothetical lead toward Pingon (β) and Pionneins.",
            "chapitres.html#begnins-binningi",
        ),
        "pingos": (
            "*Pingos / *Pingins",
            "*Pingos / *Pingins",
            "*Pingos et *Pingins prolongent *Pinningos vers Pingon (β), à côté du château de Pionneins.",
            "*Pingos and *Pingins extend *Pinningos toward Pingon (β), beside the castle of Pionneins.",
            "chapitres.html#autres-pingon",
        ),
        "pionneins": (
            "Pionneins / château",
            "Pionneins / castle",
            "Pionneins, en Dombes, et son château tiennent le même stock que Begnins. L’arbre les place au bout de la piste Pingon (β).",
            "Pionneins, in the Dombes, and its castle hold the same stock as Begnins. The tree places them at the end of the Pingon (β) lead.",
            "chapitres.html#autres-pingon",
        ),
        "begoin": (
            "Begoin 1148",
            "Begoin 1148",
            "Begoin apparaît en 1148. Le village rouergat porte le prénom Bego devenu lieu, avant Begonin et Bégon.",
            "Begoin appears in 1148. The Rouergue village bears the forename Bego become place, before Begonin and Bégon.",
            "chapitres.html#begon-piconum",
        ),
        "begonin": (
            "Begonin 1150",
            "Begonin 1150",
            "Begonin, en 1150, continue Begoin vers Begonh et Bégon à La Selve.",
            "Begonin, in 1150, continues Begoin toward Begonh and Bégon at La Selve.",
            "chapitres.html#begon-piconum",
        ),
        "begonh": (
            "Begonh",
            "Begonh",
            "Begonh est la forme occitane qui mène à Bégon et à Bégonhès. Le latin des cartulaires rend le même lieu par Piconum et Pigo.",
            "Begonh is the Occitan form that leads to Bégon and to Bégonhès. The Latin of the cartularies renders the same place as Piconum and Pigo.",
            "chapitres.html#begon-piconum",
        ),
        "begon": (
            "Bégon",
            "Bégon",
            "Bégon, à La Selve, est le village que les cartulaires écrivent aussi Piconum et Pigo. Identification de source, trait bleu : un même lieu, deux écritures.",
            "Bégon, at La Selve, is the village that the cartularies also write as Piconum and Pigo. Source identification, blue stroke: one place, two writings.",
            "chapitres.html#begon-piconum",
        ),
        "piconum": (
            "Piconum / Pigo",
            "Piconum / Pigo",
            "Piconum et Pigo sont les formes latines de Bégon dans les cartulaires. Elles rejoignent Adpigo du Lyonnais et de Picono d’Aix dans la piste du nom.",
            "Piconum and Pigo are the Latin forms of Bégon in the cartularies. They join Adpigo of the Lyonnais and de Picono of Aix in the lead of the name.",
            "chapitres.html#begon-piconum",
        ),
        "begonhes": (
            "Bégonhès…",
            "Bégonhès…",
            "Cassagnes-Bégonhès et les lieux en Bégonhès prolongent le radical autour de La Selve et de la commanderie templière.",
            "Cassagnes-Bégonhès and the places in Bégonhès extend the radical around La Selve and the Templar commandery.",
            "chapitres.html#begon-piconum",
        ),
        "la-selve": (
            "La Selve",
            "La Selve",
            "La Selve, en Rouergue, porte le village de Bégon / Piconum. C’est le siège de la branche rouergate sur l’arbre du nom.",
            "La Selve, in the Rouergue, bears the village of Bégon / Piconum. It is the seat of the Rouergue branch on the name tree.",
            "chapitres.html#begon-piconum",
        ),
        "conques-place": (
            "Conques",
            "Conques",
            "Conques, en Rouergue, accueille les abbés Bego, Begonis et Begonem, puis le surnom de Pigon. Le cartulaire de Desjardins en est la source.",
            "Conques, in the Rouergue, receives abbots Bego, Begonis and Begonem, then the surname de Pigon. Desjardins’s cartulary is the source.",
            "chapitres.html#plus-loin-quaix",
        ),
        "adpigo": (
            "Adpigo (832)",
            "Adpigo (832)",
            "Adpigo, en 832, est un lieu de Theizé que les éditeurs lisent aussi ad Pigo. Seize ans après Picco, vingt ans avant l’abbé Bego de Conques, le IXᵉ siècle fixe déjà Pigo sur la carte.",
            "Adpigo, in 832, is a place at Theizé that the editors also read as ad Pigo. Sixteen years after Picco, twenty years before Abbot Bego of Conques, the ninth century already fixes Pigo on the map.",
            "chapitres.html#adpigo",
        ),
        "picino-1040": (
            "Picino (1040)",
            "Picino (1040)",
            "Le 20 octobre 1040, une donation piémontaise nomme, parmi les lieux, « in picino ». L’index imprime Picinus. C’est un toponyme, non une personne.",
            "On 20 October 1040, a Piedmontese gift names, among the places, “in picino”. The index prints Picinus. It is a place name, not a person.",
            "chapitres.html#piemont-pinzonus",
        ),
        "estra-pangueti": (
            "Estra Pangueti (v. 1140)",
            "Estra Pangueti (c. 1140)",
            "Vers 1140, le cartulaire de Saint-Hugues nomme l’estra Pangueti dans le différend de l’évêque de Grenoble et du comte Guigues. Le règlement écrit : « Estra Pangueti episcopo in pace remansit. » L’index imprime Panguetus. La page nomme un bâtiment. Parallèle non prouvé.",
            "About 1140, the cartulary of Saint-Hugues names the estra Pangueti in the dispute between the bishop of Grenoble and Count Guigues. The settlement writes: “Estra Pangueti episcopo in pace remansit.” The index prints Panguetus. The page names a building. An unproven parallel.",
            "chapitres.html#picon-savone-dauphine-bourgogne",
        ),
        "les-picons": (
            "Les Picons (Vaunaveys)",
            "Les Picons (Vaunaveys)",
            "À Vaunaveys, le dictionnaire de la Drôme dit que Montgros appartient dès 1540 aux Picon, « dont le nom est resté au hameau des Picons ». Nom de lieu. Parallèle non prouvé, à lire à côté d’Adpigo.",
            "At Vaunaveys, the Drôme dictionary says that Montgros belongs from 1540 to the Picon family, “whose name has remained on the hamlet of Les Picons”. A place name. An unproven parallel, to be read beside Adpigo.",
            "chapitres.html#adpigo",
        ),
        "les-pangons": (
            "Les Pangons (Margès)",
            "Les Pangons (Margès)",
            "À Margès, le dictionnaire de la Drôme nomme « Pangons (Les), f. et quart. », et la forme ancienne Pangot en 1780. Nom de lieu. Parallèle non prouvé, à lire à côté d’Adpigo.",
            "At Margès, the Drôme dictionary names “Pangons (Les), farm and district”, and the older form Pangot in 1780. A place name. An unproven parallel, to be read beside Adpigo.",
            "chapitres.html#adpigo",
        ),
        "ad-pigo": (
            "ad Pigo",
            "ad Pigo",
            "Ad Pigo est la lecture alternative d’Adpigo. De là, la piste mène à La Pigotière d’Oingt.",
            "Ad Pigo is the alternative reading of Adpigo. From there, the lead leads to La Pigotière of Oingt.",
            "chapitres.html#adpigo",
        ),
        "theize": (
            "Theizé",
            "Theizé",
            "Theizé, dans le Lyonnais, porte Adpigo en 832. C’est le cadre de la branche lyonnaise de l’arbre.",
            "Theizé, in the Lyonnais, bears Adpigo in 832. It is the setting of the Lyonnais branch of the tree.",
            "chapitres.html#adpigo",
        ),
        "pigotiere": (
            "La Pigotière",
            "La Pigotière",
            "La Pigotière d’Oingt est la lecture moderne que les éditeurs donnent d’Adpigo / ad Pigo.",
            "La Pigotière of Oingt is the modern reading that the editors give of Adpigo / ad Pigo.",
            "chapitres.html#adpigo",
        ),
        "picotiere": (
            "La Picotière",
            "La Picotière",
            "La Picotière est la variante en Pi- de La Pigotière, sur la même piste lyonnaise.",
            "La Picotière is the Pi- variant of La Pigotière, on the same Lyonnais lead.",
            "chapitres.html#adpigo",
        ),
        "aix-place": (
            "Aix",
            "Aix",
            "Aix-en-Provence est la souche de la maison. Henry y est chevalier et citoyen en 1225 ; les chartes y écrivent de Picono, de Pigone, puis de Pingon ; un fief y est reconnu à Bermond en 1332.",
            "Aix-en-Provence is the stem of the house. Henry is knight and citizen there in 1225; the charters write de Picono, de Pigone, then de Pingon; a fief is acknowledged to Bermond there in 1332.",
            "chapitres.html#aix",
        ),
        "pigonnet": (
            "Pigonnet",
            "Pigonnet",
            "Le quartier du Pigonnet, au sud-est d’Aix, garde le nom sur la carte. La tradition le tient de la famille de Pigon, présente depuis l’époque du roi René.",
            "The Pigonnet quarter, south-east of Aix, keeps the name on the map. Tradition holds it from the de Pigon family, present since the time of King René.",
            "chapitres.html#pigonnet",
        ),
        "poncin": (
            "Poncin",
            "Poncin",
            "Poncin, en Bugey, est le siège des notaires et receveurs Pingon. Humbert y est institué receveur en 1457 ; les protocoles écrivent Pingonis de Poncino.",
            "Poncin, in Bugey, is the seat of the Pingon notaries and receivers. Humbert is instituted receiver there in 1457; the protocols write Pingonis de Poncino.",
            "chapitres.html#poncin-notaires",
        ),
        "aranc-place": (
            "Aranc",
            "Aranc",
            "Aranc est le pays de la lignée vivante. Les chartes l’écrivent Arant, Arenc, Arans ; Salagnat est son hameau ; Rougemont touche sa paroisse ; la porte Givaudan porte « A. Pingon » en 1798.",
            "Aranc is the country of the living line. The charters write it Arant, Arenc, Arans; Salagnat is its hamlet; Rougemont touches its parish; the Givaudan door bears “A. Pingon” in 1798.",
            "monographie.html#aranc",
        ),
        "salagnat": (
            "Salagnat",
            "Salagnat",
            "Salagnat, hameau d’Aranc, est le lieu du pré acheté en 1635. Les pouillés l’écrivent Siliniaco et Saligniaco.",
            "Salagnat, a hamlet of Aranc, is the place of the meadow bought in 1635. The pouillés write it Siliniaco and Saligniaco.",
            "chapitres.html#aranc-chartes",
        ),
        "chambery": (
            "Chambéry",
            "Chambéry",
            "Chambéry est la ville des secrétaires et de la maison paternelle. Pierre y est secrétaire dès 1448 ; Fenouillet rattache Pingon au château voisin ; le Chemin Louis de Pingon mène vers La Motte.",
            "Chambéry is the city of the secretaries and of the paternal house. Pierre is secretary there from 1448; Fenouillet links Pingon to the neighbouring castle; the Chemin Louis de Pingon leads toward La Motte.",
            "chapitres.html#maison-forte-pingon",
        ),
        "turin": (
            "Turin / Casa del Pingone",
            "Turin / Casa del Pingone",
            "À Turin, Emmanuel-Philibert signe Pingone et Pingonius ; la Casa del Pingone lui est attribuée. La capitale savoisienne porte le nom dans la pierre et dans l’œuvre de l’historiographe.",
            "At Turin, Emmanuel-Philibert signs Pingone and Pingonius; the Casa del Pingone is attributed to him. The Savoyard capital bears the name in stone and in the historiographer’s work.",
            "monographie.html#savoy",
        ),
        "annecy": (
            "Annecy",
            "Annecy",
            "Annecy apparaît dans le mémoire de Cusy parmi les citoyens, et la Maison Pingon y a sa rue. Le capitaine Antoine François y meurt en 1662.",
            "Annecy appears in the Cusy memoir among the citizens, and the Maison Pingon has its street there. Captain Antoine François dies there in 1662.",
            "monographie.html#medieval",
        ),
        "moutiers": (
            "Moûtiers",
            "Moûtiers",
            "Le mémoire de Cusy nomme les seigneurs de Moûtiers en Tarentaise parmi les alliances et les titres que la maison relie à son histoire savoisienne.",
            "The Cusy memoir names the lords of Moûtiers in Tarentaise among the alliances and titles that the house links to its Savoyard history.",
            "monographie.html#medieval",
        ),
        "la-motte": (
            "La Motte-Servolex",
            "La Motte-Servolex",
            "La Motte-Servolex porte le château et la maison-forte de Pingon, la Ferme de Pingon, le quartier Pingon et le Chemin Louis de Pingon. Les preuves de Malte disent Antoine né au château ou au lieu de Pingon, paroisse de La Motte.",
            "La Motte-Servolex bears the château and fortified house of Pingon, the Ferme de Pingon, the Pingon quarter and the Chemin Louis de Pingon. The Malta proofs say Antoine was born at the château or place of Pingon, parish of La Motte.",
            "chapitres.html#maison-forte-pingon",
        ),
        "chateau-pingon": (
            "Château de Pingon",
            "Château de Pingon",
            "Le château et la maison-forte à quatre tours que Louis Iᵉʳ bâtit vers 1480 restent à la maison jusqu’au XIXᵉ siècle, puis passent au séminaire et aux Buttet-Boigne. C’est le siège savoisien du nom.",
            "The château and four-tower fortified house that Louis I built around 1480 stay with the house until the nineteenth century, then pass to the seminary and to the Buttet-Boigne. It is the Savoyard seat of the name.",
            "chapitres.html#maison-forte-pingon",
        ),
        "ferme-pingon": (
            "Ferme de Pingon",
            "Ferme de Pingon",
            "La Ferme de Pingon, à La Motte-Servolex, prolonge le domaine du château. Avec le quartier et le chemin, elle ancre le toponyme sur le cadastre.",
            "The Ferme de Pingon, at La Motte-Servolex, extends the château’s estate. With the quarter and the road, it anchors the toponym on the cadastre.",
            "chapitres.html#maison-forte-pingon",
        ),
        "cusy": (
            "Cusy (baronnie)",
            "Cusy (barony)",
            "La baronnie de Cusy entre dans la maison par la vente de 1559 et l’investiture du 12 mars 1563. Emmanuel-Philibert, Jean-Bérold, Aymé, Jacques-Sylvestre et Claude-Eugène la portent jusqu’à la fin du XVIIᵉ siècle.",
            "The barony of Cusy enters the house by the sale of 1559 and the investiture of 12 March 1563. Emmanuel-Philibert, Jean-Bérold, Aymé, Jacques-Sylvestre and Claude-Eugène bear it until the end of the seventeenth century.",
            "chapitres.html#cusy-barons",
        ),
        "prangin": (
            "Prangin / Prangins",
            "Prangin / Prangins",
            "Prangin, aussi écrit Prangins, est le titre que portent Louis, François-Annet, Jacques-Louis, Antoine et Aimé-Vincent. Hyacinthe est comte de Prangins dans sa requête de 1753.",
            "Prangin, also written Prangins, is the title borne by Louis, François-Annet, Jacques-Louis, Antoine and Aimé-Vincent. Hyacinthe is count of Prangins in his petition of 1753.",
            "chapitres.html#titres",
        ),
        "marlioz": (
            "Marlioz",
            "Marlioz",
            "Marlioz figure parmi les seigneuries d’Aimé-Vincent, avec Pingon, Feuillan, Prangin et la coseigneurie de Culoz.",
            "Marlioz figures among the lordships of Aimé-Vincent, with Pingon, Feuillan, Prangin and the co-lordship of Culoz.",
            "chapitres.html#titres",
        ),
        "sallenoves": (
            "Sallenôves",
            "Sallenôves",
            "Hyacinthe est comte de Sallenôves : Voltaire le nomme ainsi le 22 mars 1761, et l’inventaire de 1773 le confirme.",
            "Hyacinthe is count of Sallenôves: Voltaire names him so on 22 March 1761, and the inventory of 1773 confirms it.",
            "chapitres.html#titres",
        ),
        "culoz": (
            "Culoz",
            "Culoz",
            "Culoz est la coseigneurie que porte Aimé-Vincent avec Pingon, Marlioz, Feuillan et Prangin.",
            "Culoz is the co-lordship that Aimé-Vincent bears with Pingon, Marlioz, Feuillan and Prangin.",
            "chapitres.html#titres",
        ),
        "premeyzel": (
            "Premeyzel",
            "Premeyzel",
            "Premeyzel, aussi écrit Premeysel, est la seigneurie d’Emmanuel-Philibert en 1566, puis de Louis-Ange, seigneur de Premeysel et de Saint-Ange.",
            "Premeyzel, also written Premeysel, is the lordship of Emmanuel-Philibert in 1566, then of Louis-Ange, lord of Premeysel and of Saint-Ange.",
            "chapitres.html#titres",
        ),
        "montfort": (
            "Montfort",
            "Montfort",
            "Montfort est parmi les baronnies de Jacques-Sylvestre et de Claude-Eugène, avec Cusy et Bonvillaret, que les quittances de 1684 nomment.",
            "Montfort is among the baronies of Jacques-Sylvestre and Claude-Eugène, with Cusy and Bonvillaret, which the quittances of 1684 name.",
            "chapitres.html#titres",
        ),
        "bonvillaret": (
            "Bonvillaret",
            "Bonvillaret",
            "Bonvillaret, aussi écrit Bonvillard, est la baronnie de Jacques-Sylvestre et de Claude-Eugène, à côté de Cusy et de Montfort.",
            "Bonvillaret, also written Bonvillard, is the barony of Jacques-Sylvestre and Claude-Eugène, beside Cusy and Montfort.",
            "chapitres.html#titres",
        ),
        "crest": (
            "Crest",
            "Crest",
            "Jean-Bérold porte le Crest, que Charlotte de Vautravers lui apporte en dot, avec Montfort, Bonvillaret et La Cueille.",
            "Jean-Bérold bears Crest, which Charlotte de Vautravers brings him as dowry, with Montfort, Bonvillaret and La Cueille.",
            "chapitres.html#titres",
        ),
        "lochieu": (
            "Lochieu (Colombier)",
            "Lochieu (Colombier)",
            "Le manoir du Colombier à Lochieu appartient à la maison. Antoine y naît en 1674 ; la tuilerie de La Palière touche les terres de la dame de Prangin.",
            "The Colombier manor at Lochieu belongs to the house. Antoine is born there in 1674; the La Palière tileworks touches the lands of the lady of Prangin.",
            "chapitres.html#lochieu-1617",
        ),
        "feuillasse": (
            "Feuillasse",
            "Feuillasse",
            "Le château de la Feuillasse garde la mémoire de la maison dans la correspondance de Voltaire, qui écrit à Hyacinthe le 22 mars 1761.",
            "The château of Feuillasse keeps the memory of the house in Voltaire’s correspondence, who writes to Hyacinthe on 22 March 1761.",
            "chapitres.html#voltaire-feuillasse",
        ),
        "dole": (
            "Dôle",
            "Dôle",
            "Dôle porte la cadette jurassienne de la maison, avec Étrepigney. Claude-Antoine y est baptisé en 1698.",
            "Dôle bears the Jura cadet line of the house, with Étrepigney. Claude-Antoine is baptised there in 1698.",
            "monographie.html#dole",
        ),
        "feuillets": (
            "Feuillets / Échelles",
            "Feuillets / Échelles",
            "François-Marie-Hyacinthe est commandeur des Feuillets, puis des Échelles en 1773. Les titres occupent les cotes 48H1864 à 48H1903 du fonds de Malte.",
            "François-Marie-Hyacinthe is commander of the Feuillets, then of the Échelles in 1773. The titles occupy cotes 48H1864 to 48H1903 of the Malta fonds.",
            "chapitres.html#malte-offices",
        ),
        "givors": (
            "Givors / Saint-Cyr",
            "Givors / Saint-Cyr",
            "Gaspard est mansionnaire de Givors et dernier seigneur mansionnaire de Saint-Cyr, de 1753 à 1790, au château de la baronnie.",
            "Gaspard is mansionary of Givors and last mansionary lord of Saint-Cyr, from 1753 to 1790, at the château of the barony.",
            "chapitres.html#gaspard-reseau",
        ),
        "feuillan": (
            "Feuillan",
            "Feuillan",
            "Feuillan figure parmi les titres d’Aimé-Vincent, avec Pingon, Marlioz, Prangin et la coseigneurie de Culoz. Distinct de la Feuillasse.",
            "Feuillan figures among the titles of Aimé-Vincent, with Pingon, Marlioz, Prangin and the co-lordship of Culoz. Distinct from Feuillasse.",
            "chapitres.html#titres",
        ),
        "saint-ours": (
            "Saint-Ours",
            "Saint-Ours",
            "Claude-Eugène est baron de Saint-Ours dans le passeport du 15 septembre 1689, à côté de Cusy, Bonvillaret et Montfort.",
            "Claude-Eugène is baron of Saint-Ours in the passport of 15 September 1689, beside Cusy, Bonvillaret and Montfort.",
            "chapitres.html#titres",
        ),
        "saint-ange": (
            "Saint-Ange",
            "Saint-Ange",
            "Louis-Ange, fils d’Emmanuel-Philibert, est seigneur de Premeysel et de Saint-Ange. L’arbre le place auprès de Premeyzel.",
            "Louis-Ange, son of Emmanuel-Philibert, is lord of Premeysel and of Saint-Ange. The tree places it beside Premeyzel.",
            "chapitres.html#titres",
        ),
        "la-cueille": (
            "La Cueille",
            "La Cueille",
            "Jean-Bérold porte La Cueille avec le Crest, Montfort et Bonvillaret, dans le dossier de ses titres.",
            "Jean-Bérold bears La Cueille with Crest, Montfort and Bonvillaret, in the dossier of his titles.",
            "chapitres.html#titres",
        ),
        "etrepigney": (
            "Étrepigney",
            "Étrepigney",
            "Étrepigney est l’ancre documentaire de la cadette de Dôle : Claude-Antoine y est baptisé en 1698.",
            "Étrepigney is the documentary anchor of the Dôle cadet line: Claude-Antoine is baptised there in 1698.",
            "monographie.html#dole",
        ),
        "rougemont": (
            "Rougemont",
            "Rougemont",
            "Guichenon place le château de Rougemont « en la Parroisse d’Aran ». Alexis est vice-châtelain du marquisat ; les comptes de Côte-d’Or lient Aranc à la vallée de Rougemont.",
            "Guichenon places the château of Rougemont “in the parish of Aran”. Alexis is vice-castellan of the marquisate; the Côte-d’Or accounts link Aranc to the valley of Rougemont.",
            "chapitres.html#aranc-chartes",
        ),
        "nantua": (
            "Nantua",
            "Nantua",
            "Pierre-Marie de Pingon prend possession du prieuré de Nantua le 10 mars 1571, avant d’être nommé historiographe.",
            "Pierre-Marie de Pingon takes possession of the priory of Nantua on 10 March 1571, before being named historiographer.",
            "chapitres.html#titres",
        ),
        "la-paliere": (
            "La Palière",
            "La Palière",
            "La tuilerie de La Palière, à Lochieu, touche les terres de la dame de Prangin ; un bail de 1779 en parle.",
            "The La Palière tileworks, at Lochieu, touches the lands of the lady of Prangin; a lease of 1779 mentions it.",
            "chapitres.html#fin-cusy",
        ),
        "blaye": (
            "Saint-Sauveur-de-Blaye",
            "Saint-Sauveur-de-Blaye",
            "Gaspard écrit comme abbé de Saint-Sauveur-de-Blaye de 1773 à 1790, dans le carton 1E2377 : fermiers, chapitre, bulles, et l’effervescence de Sainte-Luce.",
            "Gaspard writes as abbot of Saint-Sauveur-de-Blaye from 1773 to 1790, in carton 1E2377: farmers, chapter, bulls, and the unrest of Sainte-Luce.",
            "chapitres.html#gaspard-reseau",
        ),
        "lyon-canonica": (
            "Lyon (canonicat)",
            "Lyon (canonry)",
            "Gaspard est chanoine-comte de Lyon, grand-prêtre et chamarier en 1779. La maison canoniale et les rues Saint-Romain et de l’Archevêché portent sa charge.",
            "Gaspard is count-canon of Lyon, high priest and chamberlain in 1779. The canonical house and the streets Saint-Romain and de l’Archevêché bear his office.",
            "chapitres.html#gaspard-reseau",
        ),
        "mollard": (
            "Mollard Pingon",
            "Mollard Pingon",
            "Le Mollard Pingon est un sommet d’environ 1451 m au-dessus de Villarembert, près du Corbier. Gros et les terriers le nomment ; la mare figure à l’inventaire des zones humides.",
            "Mollard Pingon is a summit of about 1451 m above Villarembert, near Le Corbier. Gros and the terriers name it; the pond figures in the wetland inventory.",
            "chapitres.html#mollard-pingon",
        ),
        "villarembert": (
            "Villarembert",
            "Villarembert",
            "Villarembert, près du Corbier, porte le Mollard Pingon sur ses terriers. Le toponyme ancre le nom dans les Sybelles.",
            "Villarembert, near Le Corbier, bears Mollard Pingon on its terriers. The toponym anchors the name in the Sybelles.",
            "chapitres.html#mollard-pingon",
        ),
        "arpingon": (
            "Arpingon",
            "Arpingon",
            "Arpingon est un toponyme de la carte savoisienne qui multiplie le radical Pingon, à côté du Mollard et de Pinget.",
            "Arpingon is a toponym of the Savoyard map that multiplies the Pingon radical, beside the Mollard and Pinget.",
            "chapitres.html#arpingon",
        ),
        "pinget": (
            "Pinget",
            "Pinget",
            "Pinget, près de Chambéry, et les Pinget de Villard-sur-Boëge, Thonon et Habères, portent un nom voisin. Fenouillet rattache Pingon au château voisin de Chambéry.",
            "Pinget, near Chambéry, and the Pinget of Villard-sur-Boëge, Thonon and Habères, bear a neighbouring name. Fenouillet links Pingon to the castle near Chambéry.",
            "chapitres.html#pinget",
        ),
        "repingons": (
            "Repingons",
            "Repingons",
            "Les Repingons multiplient le radical sur la carte, avec les Repingonnes, autour du même stock toponymique.",
            "The Repingons multiply the radical on the map, with the Repingonnes, around the same toponymic stock.",
            "chapitres.html#repingons",
        ),
        "repingonnes": (
            "Repingonnes",
            "Repingonnes",
            "Les Repingonnes accompagnent les Repingons comme formes féminines du même toponyme.",
            "The Repingonnes accompany the Repingons as feminine forms of the same toponym.",
            "chapitres.html#repingons",
        ),
        "montluel-pingon": (
            "Le Pingon (Montluel)",
            "Le Pingon (Montluel)",
            "Le Pingon de Montluel est un lieu qui porte le nom hors de la seigneurie de La Motte, en parallèle du village Pingon du Rasht.",
            "Le Pingon of Montluel is a place that bears the name outside the lordship of La Motte, in parallel with the Pingon village of Rasht.",
            "chapitres.html#autres-pingon",
        ),
        "pingon-rasht": (
            "Pingon (Rasht)",
            "Pingon (Rasht)",
            "Pingon, dans le Rasht, est un village qui porte le même nom de lieu. L’arbre le place en parallèle seulement : un toponyme, sans lien avec Pignone de Naples ni avec d’autres dossiers.",
            "Pingon, in Rasht, is a village that bears the same place-name. The tree places it in parallel only: a toponym, with no link to Pignone of Naples or to other dossiers.",
            "chapitres.html#pingon-tadjikistan",
        ),
    }
    for nid, (tf, te, fr, en, href) in places.items():
        _n(nid, "place", tf, te, fr, en, href)


def _recent_notices() -> None:
    _n(
        "henry-1225", "person", "Henry de Pingon, 1225", "Henry de Pingon, 1225",
        "Henry, chevalier et citoyen d’Aix en 1225, ouvre la chaîne de la maison. Le mémoire de la maison écrit son nom de Pingon ; son acte d’époque reste à retrouver. Sept chemins peuvent mener jusqu’à lui, et celui du Rouergue est aujourd’hui le plus probable.",
        "Henry, knight and citizen of Aix in 1225, opens the chain of the house. The memoir of the house writes his name de Pingon; his original deed has yet to be found. Seven paths may lead to him, and that of the Rouergue is today the most probable.",
        "chapitres.html#voies-henry",
    )
    _n(
        "de-begono", "person", "de Begono / Begonis, 1327", "de Begono / Begonis, 1327",
        "Le 19 novembre 1327, les clercs de Jean XXII écrivent Bernard de Begono un chanoine d’Albi qu’ils nomment aussi Bernard Begonis. Deux mois plus tard, dans le même registre, ils écrivent Bertrand de Pigono le chanoine d’Aix. Le prénom Bego devient de Begono, à deux lettres de de Pigono.",
        "On 19 November 1327 the clerks of John XXII write Bernard de Begono for a canon of Albi whom they also name Bernard Begonis. Two months later, in the same register, they write Bertrand de Pigono for the canon of Aix. The forename Bego becomes de Begono, two letters away from de Pigono.",
        "chapitres.html#begonis-begono",
    )
    _n(
        "pigo-lux", "person", "Pigo de Luxembourg, 1324", "Pigo of Luxembourg, 1324",
        "À la fin de novembre 1324, Jean XXII promet une place de chanoine à Coblence à Arnold, fils de Pigo de Luxembourg, par égard pour Jean, roi de Bohême. C’est le roi dont la maison dit Guillaume, né à Aix, le chancelier en 1337. Pigo est ici un prénom.",
        "At the end of November 1324 John XXII promises a canon’s place at Koblenz to Arnold, son of Pigo of Luxembourg, out of regard for John, king of Bohemia. He is the king whose chancellor, in 1337, the house says was Guillaume, born at Aix. Pigo is a forename here.",
        "chapitres.html#pigo-luxembourg",
    )
    _n(
        "de-pigono-genes", "person", "de Pigono, à Gênes, 1255", "de Pigono, at Genoa, 1255",
        "Le 8 avril 1255, Girardo, fils de feu Romito de Pigono, vend ses terres à ses frères. En 1278, la veuve de Guiberto de Pigono prête vingt livres. C’est la forme exacte d’Aix ; ici, elle vient de Pignone, village de Ligurie.",
        "On 8 April 1255 Girardo, son of the late Romito de Pigono, sells his lands to his brothers. In 1278 the widow of Guiberto de Pigono lends twenty pounds. It is the exact form of Aix; here it comes from Pignone, a village of Liguria.",
        "chapitres.html#pigono-genes",
    )
    _n(
        "picon-pincon-1310", "person", "de Picon / de Pinçon, 1310", "de Picon / de Pinçon, 1310",
        "Frère Gautier, Templier du diocèse de Cambrai, est détenu à Paris en 1310. Une liste l’écrit Galterus de Picon, les deux autres de Pinçon : une même plume glissait d’une forme à l’autre.",
        "Brother Gautier, a Templar of the diocese of Cambrai, is held in Paris in 1310. One list writes him Galterus de Picon, the two others de Pinçon: one and the same pen slipped from one form to the other.",
        "chapitres.html#gautier-temple-1310",
    )


def write_notices() -> None:
    _build_notices()
    _recent_notices()
    # Ensure every node and branch has a notice.
    missing = []
    for nid, (_x, _y, label_fr, kind, _r) in NODES.items():
        if nid not in NOTICES:
            missing.append(nid)
            _n(
                nid,
                kind,
                label_fr,
                LABELS_EN.get(nid, label_fr),
                f"{label_fr} appartient à l’arbre du nom Pingon. Voir les chapitres et l’histoire de la maison pour le contexte.",
                f"{LABELS_EN.get(nid, label_fr)} belongs to the Pingon name tree. See the chapters and the history of the house for context.",
                "chapitres.html#arbre-du-nom",
            )
    for _y, label, bid in BRANCHES_FR:
        if bid not in NOTICES:
            missing.append(bid)
    NOTICES_OUT.write_text(json.dumps(NOTICES, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if missing:
        print(f"warning: generated fallback notices for: {', '.join(missing)}")
    print(f"wrote {NOTICES_OUT} ({len(NOTICES)} notices)")


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    for lang in ("fr", "en"):
        issues = check_layout(lang)
        if issues:
            print(f"layout issues ({lang}):")
            for issue in issues[:40]:
                print(f"  - {issue}")
            if len(issues) > 40:
                print(f"  … and {len(issues) - 40} more")
            raise SystemExit(1)
    OUT.write_text(build(lang="fr") + "\n", encoding="utf-8")
    en = OUT.with_name("arbre-du-nom.en.svg")
    en.write_text(build(lang="en") + "\n", encoding="utf-8")
    write_notices()
    print(f"wrote {OUT}")
    print(f"wrote {en}")


if __name__ == "__main__":
    main()

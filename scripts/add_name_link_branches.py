#!/usr/bin/env python3
"""Add related-name branches, people, and tradition/collige bridges to family.json.
Does not invent filiation. Does not rewrite existing person summaries.
"""
from __future__ import annotations

import copy
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FAMILY = ROOT / "data" / "family.json"
EN_PEOPLE = ROOT / "locales" / "en" / "people.json"

BEFORE = {}


def person(
    *,
    id,
    given,
    family="",
    particle="",
    layoutYear,
    dateDisplay,
    place,
    sex="M",
    branch,
    occupation,
    summary,
    sources,
    tags=None,
    dateNote="",
    spouses=None,
    children=None,
    parents=None,
    parentLinks=None,
    aliases=None,
):
    p = {
        "id": id,
        "given": given,
        "family": family,
        "particle": particle,
        "birth": "",
        "death": "",
        "dateDisplay": dateDisplay,
        "layoutYear": layoutYear,
        "place": place,
        "sex": sex,
        "branch": branch,
        "occupation": occupation,
        "summary": summary,
        "tags": tags or [],
        "parents": parents or [],
        "spouses": spouses or [],
        "children": children or [],
        "sources": sources,
        "parentLinks": parentLinks or [],
        "marks": [],
    }
    if dateNote:
        p["dateNote"] = dateNote
    if aliases:
        p["aliases"] = aliases
    return p


def bridge(
    *,
    id,
    kind,
    label,
    frm,
    to,
    status,
    layoutYear,
    source,
    edge=True,
    edgeLabel="",
    insert=False,
    reach=False,
):
    b = {
        "id": id,
        "kind": kind,
        "label": label,
        "from": frm,
        "to": to,
        "status": status,
        "layoutYear": layoutYear,
        "source": source,
        "insert": insert,
    }
    if edge:
        b["edge"] = True
    if edgeLabel:
        b["edgeLabel"] = edgeLabel
    if reach:
        b["reach"] = True
    return b


def src(label, url=None):
    d = {"label": label}
    if url:
        d["url"] = url
    return d


NEW_BRANCHES = [
    {
        "id": "binningi-begnins",
        "label": "Binningi et nobles de Begnins",
        "color": "#4a6741",
        "note": "Les Binningi de Begnins, famille de Bino et de Bingo dans la Sapaudia burgonde, et les nobles de Begnins, vassaux des Prangins dès 1145. Même bassin que les titres Pingon de Prangin.",
    },
    {
        "id": "begon-paris",
        "label": "Comtes et radical Bégon (carolingien)",
        "color": "#6b4c2a",
        "note": "Du comte Becco de Clermont au comte Bégon de Paris, dit Picco dans les annales de Lorsch en 816, gendre de Louis le Pieux. Le radical germanique BIG (Förstemann) unit Bicgo, Beccus, Bicco, Picho, Piccho et Pigo.",
    },
    {
        "id": "forstemann-attestations",
        "label": "Attestations Förstemann (radical BIG)",
        "color": "#7a5a3a",
        "note": "Personnes réunies par Förstemann sous le radical BIG : Bicgo (659), Beccus (713), Bicco (731), Picho, Piccho, Pigo (866). Attestations du même radical onomastique que Bégon et Pingon.",
    },
    {
        "id": "begon-asti",
        "label": "Begoni d’Asti et Beggo de Biella",
        "color": "#5a6a3a",
        "note": "Begone et Ellirada à Casasco (Asti) en 899, ex genere Francorum ; Guilielmus Beggo, témoin à Biella en 1230. Axe franc et piémontais du radical Bego.",
    },
    {
        "id": "begon-cluny-savigny",
        "label": "Témoins Begonis (Cluny · Savigny)",
        "color": "#6a5a4a",
        "note": "Begonis aux chartes de Cluny (912/913 et 927-942) et de Savigny (vers 1000), dans le Lyonnais et la Bourgogne où le lieu Adpigo paraît dès 832.",
    },
    {
        "id": "seigneurs-picon",
        "label": "Seigneurs de Picon et Conques",
        "color": "#5c4a6a",
        "note": "Abbés Bego de Conques, Grimoardus de Pigon ou de Picon (1074-1087), seigneur de Picon à Eynesse (1272), et le village de Bégon à La Selve (Piconum, Pigo).",
    },
    {
        "id": "dauphine-piconis",
        "label": "Piconis du Dauphiné",
        "color": "#3a5a6a",
        "note": "Johannes Piconis vers 1095 à Saint-Martin-le-Vinoux ; Flurimondo Piconis, sacristain à Grenoble en 1390. Continuité de la forme Piconis autour de Grenoble.",
    },
    {
        "id": "aix-picono-witnesses",
        "label": "Témoins Picono, Pinco et Picons",
        "color": "#3d5a8a",
        "note": "Bertrand de Picono ou de Pigone à Aix (1244-1246), Vuillermus de Pinco à Saint-Hugon (1247), Guillelmus Picono à Castellane (1256), Guy de Picons à Rochefort. À côté d’Henry et de Pierre de Pigon.",
    },
    {
        "id": "picon-savone",
        "label": "Maison de Picon (Savone · Andrezel)",
        "color": "#2f5a5a",
        "note": "Nicolas Piconis, gouverneur de Savone en 1259, souche de la maison de Picon passée à Andrezel en Brie, avec Jean-Baptiste-Louis Picon (1663-1727).",
    },
    {
        "id": "picco-houses",
        "label": "Picco, Piccon et Piccone",
        "color": "#4a5a6a",
        "note": "Maisons Picco, Piccon et Piccone du Piémont et de la Ligurie (Avigliana, Cuneo, Albissola Marina), recensées par Manno près de Savone.",
    },
    {
        "id": "begon-blois",
        "label": "Famille Bégon (Blois · Saintonge)",
        "color": "#6a4a5a",
        "note": "Famille Bégon du comté de Blois, anoblie en 1652. Michel Bégon (1638-1710), intendant de Rochefort, porte le même surnom illustre que le prénom carolingien.",
    },
]

REASSIGN = {
    "begone-asti-899": "begon-asti",
    "guilielmus-beggo-biella-1230": "begon-asti",
    "grimoardus-de-pigon-1076": "seigneurs-picon",
    "johannes-piconis-grenoble-1095": "dauphine-piconis",
    "flurimondo-piconis-grenoble-1390": "dauphine-piconis",
    "bertrand-picono-1244": "aix-picono-witnesses",
    "vuillermus-pinco-1247": "aix-picono-witnesses",
    "guillelmus-picono-1256": "aix-picono-witnesses",
    "guy-de-picons-rochefort": "aix-picono-witnesses",
    "nicolas-piconis-savone-1259": "picon-savone",
}

IA_FORST = "https://archive.org/details/bub_gb_rw4JAAAAQAAJ"
IA_HPM1 = "https://archive.org/details/HistoriaePatriaeMonumenta1"
IA_HPM2 = "https://archive.org/details/HistoriaePatriaeMonumenta6"
IA_CLUNY = "https://archive.org/details/recueildescharte01clunuoft"
IA_SAVIGNY = "https://archive.org/details/cartulairedelabb01saviuoft"
IA_CONQUES = "https://archive.org/details/cartulairedelabb01sain"
IA_GRENOBLE = "https://archive.org/details/cartulairesdel00grenuoft"
IA_DOM = "https://archive.org/details/bub_gb_ldItJ9QpspEC"
IA_ALDIMARI = "https://archive.org/details/bub_gb_VY3PDPSSSFcC"
IA_SV = "https://archive.org/details/cartulairedelabb02marsuoft"
PICON_MS = "https://www.adeline-livresanciens.fr/items/genealogie-de-la-maison-de-picon/"
SUTER = "http://henrysuter.ch/glossaires/topoB1.html"
DHS = "https://hls-dhs-dss.ch/fr/articles/002496/2004-05-10/"
CHAP = "chapitres.html"
FINDINGS = "pieces/sources/name-links-2026-12-22/findings.md"


def build_people():
    return [
        # --- Burgundian / Begnins ---
        person(
            id="bino-burgonde",
            given="Bino",
            family="",
            layoutYear=460,
            dateDisplay="Ve siècle · Sapaudia",
            place="Sapaudia / pays de Begnins (Vaud)",
            branch="binningi-begnins",
            occupation="Éponyme burgonde des Binningi",
            summary=(
                "Bino est l’homme dont la famille peuple Begnins. Henry Suter et Théophile Perrenot "
                "lisent dans le toponyme un *Binningos plus ancien, « chez les Binningi », la gens de Bino. "
                "Le prénom court Bingo ou Bingon porte le même radical. Perrenot rattache Bino à la racine "
                "burgonde bên / bīn, sobriquet de guerrier. C’est la branche burgonde du bassin de Prangins, "
                "où la maison de Pingon tiendra plus tard ses titres."
            ),
            sources=[
                src("Henry Suter, Begnins et *Binningos", SUTER),
                src("Théophile Perrenot, La toponymie burgonde"),
                src("Chapitres · Begnins et les Binningi", f"{CHAP}#begnins-binningi"),
                src("Dig Bingo et les Binningi", "pieces/sources/dig-bingo-binningi-etym-2026-12-09.md"),
            ],
            tags=["Binningi", "Begnins", "burgonde", "piste"],
            aliases=["Bingo", "Bingon"],
        ),
        person(
            id="bingo-burgonde",
            given="Bingo",
            family="",
            layoutYear=470,
            dateDisplay="Ve siècle · forme courte",
            place="Sapaudia / Begnins",
            branch="binningi-begnins",
            occupation="Forme courte du radical Bino",
            summary=(
                "Bingo, ou Bingon, est le nom court du radical de Bino. Ce n’est pas un autre village : "
                "c’est la lecture de la même branche burgonde que les chartes écrivent Bingins en 1145, "
                "Binnins en 1204 et Bignins en 1226. Le passage de Bingo à Pingo se lit dans le même pays, "
                "comme Bodo et Poto à Bottens. De Bingo à Pingon, le radical entre en roman avec le même éclat."
            ),
            sources=[
                src("Henry Suter, Begnins", SUTER),
                src("Chapitres · D’où vient Bingo", f"{CHAP}#begnins-binningi"),
                src("Dig Bingo et les Binningi", "pieces/sources/dig-bingo-binningi-etym-2026-12-09.md"),
            ],
            tags=["Bingo", "Begnins", "burgonde", "piste"],
            aliases=["Bingon", "Pingo"],
        ),
        person(
            id="binningi-gens",
            given="Binningi",
            family="",
            layoutYear=500,
            dateDisplay="gens burgonde · Begnins",
            place="Begnins (Vaud)",
            branch="binningi-begnins",
            occupation="Gens / famille de domaine (*Binningos)",
            summary=(
                "Les Binningi sont la famille de Bino, restituée par Perrenot et Suter sous la forme "
                "*Binningos, « chez les Binningi ». On peut dire tribu ou gens au sens ancien : une famille "
                "qui peuple un domaine. De *Binningos on lit le chemin vers *Pinningo, puis Pingon, "
                "dans le bassin de Prangin. La piste est onomastique et géographique ; elle honore "
                "l’ancienneté du nom autour des titres de la maison."
            ),
            sources=[
                src("Henry Suter, Begnins et *Binningos", SUTER),
                src("Dictionnaire historique de la Suisse, Begnins", DHS),
                src("Chapitres · Les Binningi", f"{CHAP}#begnins-binningi"),
            ],
            tags=["Binningi", "Begnins", "burgonde", "piste"],
            aliases=["Binningos"],
        ),
        person(
            id="nobles-begnins-1145",
            given="Nobles",
            family="Begnins",
            particle="de",
            layoutYear=1145,
            dateDisplay="attestés dès 1145",
            place="Begnins (Vaud)",
            branch="binningi-begnins",
            occupation="Nobles de Begnins, vassaux des Prangins",
            summary=(
                "Les nobles de Begnins paraissent dès 1145. Germain Hausmann, dans le Dictionnaire "
                "historique de la Suisse, les dit vassaux des seigneurs de Prangins. Le village garde "
                "ses châteaux. C’est le même bassin que les titres Pingon de Prangin : la noblesse "
                "locale du nom voisin porte ainsi le radical jusqu’au XIIIe siècle."
            ),
            sources=[
                src("Dictionnaire historique de la Suisse, Begnins", DHS),
                src("Henry Suter, Begnins", SUTER),
                src("Chapitres · Begnins et les Binningi", f"{CHAP}#begnins-binningi"),
            ],
            tags=["Begnins", "1145", "Prangins", "piste"],
        ),
        # --- Germanic / Bégon ---
        person(
            id="becco-clermont-vie",
            given="Becco",
            family="",
            layoutYear=520,
            dateDisplay="VIe siècle · comte de Clermont",
            place="Clermont (Auvergne)",
            branch="begon-paris",
            occupation="Comte de Clermont",
            summary=(
                "Grégoire de Tours nomme le comte Becco de Clermont. Depoin retient la forme Becgo comes. "
                "Le prénom ouvre, dès l’époque mérovingienne, la série illustre en Bego dont le comte "
                "Bégon de 816 et la branche Pingon portent plus loin l’écho. Auvergne et Rouergue se "
                "tiennent déjà sur la carte du radical."
            ),
            sources=[
                src("Grégoire de Tours, Liber de passione et virtutibus S. Juliani, c. 16"),
                src("Depoin, Comtes de Paris"),
                src("Chapitres · Bego, Begonis, Bigon", f"{CHAP}#bego-bigon"),
                src("Name-links findings", FINDINGS),
            ],
            tags=["Becco", "Becgo", "Clermont", "VIe", "piste"],
            aliases=["Becgo"],
        ),
        person(
            id="bicgo-659",
            given="Bicgo",
            family="",
            layoutYear=659,
            dateDisplay="659 · Francie mérovingienne",
            place="Francie mérovingienne",
            branch="forstemann-attestations",
            occupation="Attesté (Pardessus)",
            summary=(
                "Förstemann range Bicgo, attesté en 659 (Pardessus), sous le radical germanique BIG. "
                "C’est l’une des plus anciennes formes personnelles du radical qui unit plus tard Bégon, "
                "Picco et Pigo. L’attestation donne au radical une profondeur mérovingienne."
            ),
            sources=[
                src("Förstemann, Altdeutsches Namenbuch I, 1856, col. 256", IA_FORST),
                src("Name-links findings", FINDINGS),
            ],
            tags=["Förstemann", "BIG", "659", "piste"],
        ),
        person(
            id="beccus-713",
            given="Beccus",
            family="",
            layoutYear=713,
            dateDisplay="713 · Weissenburg",
            place="Weissenburg / Alsace",
            branch="forstemann-attestations",
            occupation="Attesté (Traditiones Wizenburgenses)",
            summary=(
                "Beccus paraît en 713 dans les Traditiones Wizenburgenses. Förstemann le place au "
                "radical BIG, avec Bicgo, Bicco, Picho et Picco. La forme alsacienne enrichit la "
                "galaxie germanique du nom avant le comte Bégon."
            ),
            sources=[
                src("Förstemann, Altdeutsches Namenbuch I, 1856, col. 257", IA_FORST),
                src("Name-links findings", FINDINGS),
            ],
            tags=["Förstemann", "BIG", "713", "piste"],
        ),
        person(
            id="bicco-731",
            given="Bicco",
            family="",
            layoutYear=731,
            dateDisplay="731 · Francie",
            place="Francie mérovingienne",
            branch="forstemann-attestations",
            occupation="Attesté (Pardessus)",
            summary=(
                "Bicco est nommé en 731. Förstemann le joint au même radical BIG que Bicgo et Beccus. "
                "La série des attestations personnelles prépare la lecture du comte Bégon et des "
                "formes en P qui suivent."
            ),
            sources=[
                src("Förstemann, Altdeutsches Namenbuch I, 1856, col. 256", IA_FORST),
                src("Name-links findings", FINDINGS),
            ],
            tags=["Förstemann", "BIG", "731", "piste"],
        ),
        person(
            id="picho-760",
            given="Picho",
            family="",
            layoutYear=760,
            dateDisplay="760, 816, 824, 853 · Alamannie",
            place="Alamannie / Souabe",
            branch="forstemann-attestations",
            occupation="Attesté (Neugart, Kausler)",
            summary=(
                "Picho paraît dès 760 en Alamannie, puis en 816, 824 et 853. Förstemann range la "
                "forme sous le radical BIG, à côté de Piccho et de Picco. Le P initial, déjà porté "
                "au VIIIe siècle, annonce le Picco des annales de Lorsch et le Pigo de 866."
            ),
            sources=[
                src("Förstemann, Altdeutsches Namenbuch I, 1856, col. 257", IA_FORST),
                src("Name-links findings", FINDINGS),
            ],
            tags=["Förstemann", "BIG", "760", "piste"],
        ),
        person(
            id="piccho-810",
            given="Piccho",
            family="",
            layoutYear=810,
            dateDisplay="810 et 818 · Alamannie",
            place="Alamannie / Souabe",
            branch="forstemann-attestations",
            occupation="Attesté (Neugart, Kausler)",
            summary=(
                "Piccho est attesté en 810 et 818. Förstemann le place avec Picho sous le radical BIG. "
                "La graphie redoublée enrichit le dossier alamannique du radical en P, contemporain "
                "du comte Bégon."
            ),
            sources=[
                src("Förstemann, Altdeutsches Namenbuch I, 1856, col. 257", IA_FORST),
                src("Name-links findings", FINDINGS),
            ],
            tags=["Förstemann", "BIG", "810", "piste"],
        ),
        person(
            id="begon-paris-816",
            given="Bégon",
            family="",
            layoutYear=816,
            dateDisplay="comte · † 28 octobre 816",
            place="Paris / Toulouse / Septimanie",
            branch="begon-paris",
            occupation="Comte de Paris et de Toulouse, marquis de Septimanie",
            summary=(
                "Le comte Bégon, comes nomine Bego, meurt le 28 octobre 816. Charlemagne l’appelle "
                "noster dilectus. Les diplômes et l’obituaire écrivent Bego et Begonis ; Ermold le Noir "
                "écrit Bigo et Bigonem ; les annales de Lorsch le nomment Picco, primus de amicis Regis. "
                "Un même homme illustre porte ainsi le radical en B et en P. Il épouse Elpheid, fille "
                "de Louis le Pieux. Ferdinand Lot l’appelle Bègues. Le IXe siècle lyonnais garde ensuite "
                "le lieu Adpigo ou ad Pigo (832), et Conques l’abbé Bego dès 852."
            ),
            sources=[
                src("Annales de Lorsch, 816 (Picco)"),
                src("Depoin, Comtes de Paris"),
                src("Ferdinand Lot, Bègues, Romania 1897"),
                src("Förstemann 1856, col. 257", IA_FORST),
                src("Chapitres · Bego, Begonis, Bigon", f"{CHAP}#bego-bigon"),
                src("Name-links findings", FINDINGS),
            ],
            tags=["Bégon", "Picco", "Bigo", "816", "carolingien"],
            aliases=["Bego", "Begonis", "Bigo", "Bigonem", "Bigon", "Bicgo", "Bico", "Picco", "Bègue", "Bègues"],
            spouses=["elpheid-alpaide"],
            dateNote="Annales de Lorsch 816 ; Depoin ; Ermold ; Lot 1897.",
        ),
        person(
            id="elpheid-alpaide",
            given="Elpheid",
            family="",
            layoutYear=800,
            dateDisplay="v. 800 · épouse du comte Bégon",
            place="Cour carolingienne",
            sex="F",
            branch="begon-paris",
            occupation="Fille de Louis le Pieux ; épouse du comte Bégon",
            summary=(
                "Les annales de Lorsch, sous l’année 816, disent que Picco avait épousé Elpheid, "
                "fille de l’empereur. Les compilations françaises la nomment Alpaïde. L’alliance "
                "impériale honore le comte Bégon et fixe le couple au sommet de la noblesse "
                "carolingienne."
            ),
            sources=[
                src("Annales de Lorsch, 816 (Elpheid)"),
                src("Depoin, Comtes de Paris"),
                src("Chapitres · Bego, Begonis, Bigon", f"{CHAP}#bego-bigon"),
            ],
            tags=["Elpheid", "Alpaïde", "carolingien"],
            aliases=["Alpaïde", "Alpaide"],
            spouses=["begon-paris-816"],
        ),
        person(
            id="pigo-866",
            given="Pigo",
            family="",
            layoutYear=866,
            dateDisplay="866 · charte rhénane",
            place="Rhénanie",
            branch="forstemann-attestations",
            occupation="Attesté (Förstemann)",
            summary=(
                "Pigo est nommé en 866. Förstemann le range sous le radical BIG, avec Picco et Picho. "
                "La forme en P, un demi-siècle après le comte Picco et trente-quatre ans après le lieu "
                "Adpigo du Lyonnais, prolonge la série personnelle du radical qui mène vers Pigon et Pingon."
            ),
            sources=[
                src("Förstemann, Altdeutsches Namenbuch I, 1856, col. 257", IA_FORST),
                src("Name-links findings", FINDINGS),
                src("Chapitres · Adpigo", f"{CHAP}#adpigo"),
            ],
            tags=["Förstemann", "BIG", "866", "piste"],
        ),
        person(
            id="bega-clermont-938",
            given="Bega",
            family="",
            layoutYear=938,
            dateDisplay="938 et 1000 · évêque de Clermont",
            place="Clermont (Auvergne)",
            branch="begon-paris",
            occupation="Évêque d’Auvergne (Arvernensis)",
            summary=(
                "Förstemann cite Bega, évêque d’Auvergne, en 938 (Mabillon) et au concile d’Anicium "
                "en 1000. La forme Bego / Bega porte le radical à la tête de l’Église d’Auvergne, "
                "dans le même pays que le comte Becco du VIe siècle."
            ),
            sources=[
                src("Förstemann, Altdeutsches Namenbuch I, 1856, col. 257", IA_FORST),
                src("Name-links findings", FINDINGS),
            ],
            tags=["Bega", "Bego", "Clermont", "938", "piste"],
            aliases=["Bego"],
        ),
        # --- Cluny / Savigny ---
        person(
            id="begonis-cluny-912",
            given="Begonis",
            family="",
            layoutYear=912,
            dateDisplay="30 octobre 912 ou 913",
            place="Anzy-le-Duc (Bourgogne)",
            branch="begon-cluny-savigny",
            occupation="Témoin d’un placitum comtal pour Cluny",
            summary=(
                "Le 30 octobre 912 ou 913, Begonis signe parmi les témoins qui restaurent la villa "
                "d’Aiona à Cluny, aux côtés du comte Roger, de Guigon, Guichard, Onfroi et Francon. "
                "Attestation bourguignonne du prénom, entre le comte carolingien et les abbés de Conques."
            ),
            sources=[
                src("Chartes de Cluny, t. I, n° 192, p. 180", IA_CLUNY),
                src("Name-links findings", FINDINGS),
            ],
            tags=["Begonis", "Cluny", "912", "piste"],
        ),
        person(
            id="begonis-maconnais-930",
            given="Begonis",
            family="",
            layoutYear=930,
            dateDisplay="927–942 · Mâconnais",
            place="Vetus Curte (Mâconnais)",
            branch="begon-cluny-savigny",
            occupation="Témoin ; frère d’Arlebaldus",
            summary=(
                "Dans le Mâconnais, entre 927 et 942, Begonis signe une charte de Cluny pour Vetus Curte. "
                "L’acte le dit frère d’Arlebaldus. Deux frères portent ainsi le même horizon onomastique "
                "au Xe siècle bourguignon."
            ),
            sources=[
                src("Chartes de Cluny, t. I, n° 300, p. 301", IA_CLUNY),
                src("Name-links findings", FINDINGS),
            ],
            tags=["Begonis", "Cluny", "Mâconnais", "piste"],
        ),
        person(
            id="arlebaldus-maconnais-930",
            given="Arlebaldus",
            family="",
            layoutYear=928,
            dateDisplay="927–942 · Mâconnais",
            place="Vetus Curte (Mâconnais)",
            branch="begon-cluny-savigny",
            occupation="Témoin ; frère de Begonis",
            summary=(
                "Arlebaldus paraît avec son frère Begonis dans la charte de Cluny pour Vetus Curte. "
                "Il ancre la fratrie mâconnaise du prénom Bego au Xe siècle."
            ),
            sources=[
                src("Chartes de Cluny, t. I, n° 300, p. 301", IA_CLUNY),
                src("Name-links findings", FINDINGS),
            ],
            tags=["Arlebaldus", "Cluny", "Mâconnais", "piste"],
        ),
        person(
            id="begonis-savigny-1000",
            given="Begonis",
            family="",
            layoutYear=1000,
            dateDisplay="vers l’an mil",
            place="Lyonnais (pago Lugdunensi)",
            branch="begon-cluny-savigny",
            occupation="Témoin (abbaye de Savigny)",
            summary=(
                "Vers l’an mil, sous l’abbé Hugo, Begonis signe au cartulaire de Savigny, dans le "
                "même livre qui conserve Adpigo ou ad Pigo en 832, à Theizé. Le Lyonnais relie ainsi "
                "le lieu Pigo et le prénom Bego, un siècle et demi avant Aix."
            ),
            sources=[
                src("Cartulaire de Savigny, t. I, n° 572", IA_SAVIGNY),
                src("Chapitres · Adpigo", f"{CHAP}#adpigo"),
                src("Name-links findings", FINDINGS),
            ],
            tags=["Begonis", "Savigny", "Lyonnais", "piste"],
        ),
        person(
            id="bego-jordani-vergna",
            given="Bego",
            family="Jordani",
            layoutYear=1050,
            dateDisplay="prieur de Vergna (Saint-Victor)",
            place="Vergna",
            branch="begon-cluny-savigny",
            occupation="Prieur de Vergna",
            summary=(
                "Bego Jordani est prieur de Vergna dans le cartulaire de Saint-Victor. Le prénom "
                "Bego, déjà porté par le comte de Paris et par les abbés de Conques, paraît ainsi "
                "dans le même horizon provençal et rhodanien que les chartes d’Aix."
            ),
            sources=[
                src("Chapitres · Bego, Begonis, Bigon", f"{CHAP}#bego-bigon"),
                src("Guérard, Cartulaire de Saint-Victor", IA_SV),
            ],
            tags=["Bego", "Saint-Victor", "piste"],
        ),
        # --- Asti spouse ---
        person(
            id="ellirada-casasco-899",
            given="Ellirada",
            family="",
            layoutYear=899,
            dateDisplay="janvier 899 · Casasco",
            place="Casasco (diocèse d’Asti)",
            sex="F",
            branch="begon-asti",
            occupation="coniux Begoni, ex genere Francorum",
            summary=(
                "En janvier 899, Ellirada, femme de Begone, vend à l’évêque Staurasius d’Asti des "
                "biens à Casasco et ailleurs, avec le consentement de son époux. La charte la dit "
                "ex genere Francorum. Couple franc sur l’axe piémontais, un siècle après le comte Picco."
            ),
            sources=[
                src("HPM Chartarum I, 1836, n° LV, col. 91-92", IA_HPM1),
                src("Name-links findings", FINDINGS),
            ],
            tags=["Ellirada", "899", "Asti", "piste"],
            spouses=["begone-asti-899"],
        ),
        # --- Conques / Picon ---
        person(
            id="bego-conques-852",
            given="Bego",
            family="",
            layoutYear=852,
            dateDisplay="mars 852 · abbé de Conques",
            place="Conques (Rouergue)",
            branch="seigneurs-picon",
            occupation="Abbé de Conques (Bégon Ier)",
            summary=(
                "En mars 852, le cartulaire de Conques nomme le vénérable Bego abbé : ubi venerabilis "
                "Bego abba praeesse videtur. Le prénom ouvre la branche rouergate, seize ans après le "
                "lieu Adpigo et trente-six ans après la mort du comte Picco. Bégon Ier précède Begonis "
                "de Conchas et l’abbé Begonem du XIe siècle."
            ),
            sources=[
                src("Cartulaire de Conques, Desjardins 1879, n° 212", IA_CONQUES),
                src("Chapitres · Plus loin qu’Aix", f"{CHAP}#plus-loin-quaix"),
                src("Name-links findings", FINDINGS),
            ],
            tags=["Bego", "Conques", "852", "abbé"],
            aliases=["Bégon Ier"],
        ),
        person(
            id="begonis-de-conchas-1078",
            given="Begonis",
            family="Conchas",
            particle="de",
            layoutYear=1078,
            dateDisplay="27 juin 1078 · Conques",
            place="Conques (Rouergue)",
            branch="seigneurs-picon",
            occupation="Témoin (Begonis de Conchas)",
            summary=(
                "Le 27 juin 1078, Begonis de Conchas signe au cartulaire de Conques. Dans les mêmes "
                "décennies, Grimoardus signe de Pigon et de Picon. Le prénom Bego et le surnom Pigon "
                "se tiennent dans un même livre, en Rouergue, au XIe siècle."
            ),
            sources=[
                src("Cartulaire de Conques, n° 20", IA_CONQUES),
                src("Chapitres · Plus loin qu’Aix", f"{CHAP}#plus-loin-quaix"),
            ],
            tags=["Begonis", "Conques", "1078", "piste"],
        ),
        person(
            id="begon-iii-conques",
            given="Bégon",
            family="",
            layoutYear=1095,
            dateDisplay="abbé · 1087–1108",
            place="Conques (Rouergue)",
            branch="seigneurs-picon",
            occupation="Abbé de Conques (Bégon III de Mouret)",
            summary=(
                "Entre 1087 et 1108, l’abbé Begonem tient Conques. Son tombeau porte De nomine Bego "
                "vocatus. La même charte n° 84 nomme la vigne de Pinconesca, voisinage du radical "
                "Picon dans le dossier abbatial, à côté de Grimoardus de Pigon."
            ),
            sources=[
                src("Cartulaire de Conques, n° 84", IA_CONQUES),
                src("Chapitres · Bégon, Piconum", f"{CHAP}#begon-piconum"),
                src("Name-links findings", FINDINGS),
            ],
            tags=["Bégon III", "Conques", "abbé", "Pinconesca"],
            aliases=["Begonem", "Bégon III de Mouret"],
        ),
        person(
            id="guillaume-alaman-begon-1150",
            given="Guillaume",
            family="Alaman",
            layoutYear=1150,
            dateDisplay="vers 1150 · seigneur de Bégon",
            place="Bégon (La Selve, Aveyron)",
            branch="seigneurs-picon",
            occupation="Seigneur de Bégon ; donateur aux Templiers",
            summary=(
                "Vers 1150, Guillaume Alaman, seigneur de Bégon, donne l’église et le village aux "
                "Templiers. De ce don naît la commanderie de La Selve. Guérard rend le lieu par "
                "Piconum, Pigo, Bégon. Le village rouergate porte ainsi, en latin, le même radical "
                "que de Picono à Aix."
            ),
            sources=[
                src("Chapitres · Bégon, Piconum et Pigo", f"{CHAP}#begon-piconum"),
                src("Guérard, Saint-Victor t. II, dictionnaire géographique", IA_SV),
                src("Name-links findings", FINDINGS),
            ],
            tags=["Bégon", "La Selve", "Templiers", "Piconum"],
        ),
        person(
            id="bego-las-salas-1150",
            given="Bego",
            family="Las Salas",
            particle="de",
            layoutYear=1150,
            dateDisplay="1150 · témoin à La Selve",
            place="La Selve (Aveyron)",
            branch="seigneurs-picon",
            occupation="Témoin",
            summary=(
                "Bego de Las Salas signe comme témoin vers 1150 dans le dossier de La Selve, "
                "autour du don de Guillaume Alaman. Le prénom Bego accompagne ainsi le village "
                "que Guérard rend par Piconum et Pigo."
            ),
            sources=[
                src("Chapitres · Bégon, Piconum", f"{CHAP}#begon-piconum"),
                src("Name-links findings", FINDINGS),
            ],
            tags=["Bego", "La Selve", "1150", "piste"],
        ),
        person(
            id="bego-vereiras-1150",
            given="Bego",
            family="Vereiras",
            particle="de",
            layoutYear=1151,
            dateDisplay="1150 · témoin à La Selve",
            place="La Selve (Aveyron)",
            branch="seigneurs-picon",
            occupation="Témoin",
            summary=(
                "Bego de Vereiras paraît comme témoin vers 1150 dans les actes de La Selve. "
                "Avec Bego de Las Salas et Deusde de Begoin, il densifie le prénom autour du "
                "village de Bégon / Piconum."
            ),
            sources=[
                src("Chapitres · Bégon, Piconum", f"{CHAP}#begon-piconum"),
                src("Name-links findings", FINDINGS),
            ],
            tags=["Bego", "La Selve", "1150", "piste"],
        ),
        person(
            id="deusde-de-begoin-1150",
            given="Deusde",
            family="Begoin",
            particle="de",
            layoutYear=1152,
            dateDisplay="1150 · prêtre",
            place="Bégon / La Selve (Aveyron)",
            branch="seigneurs-picon",
            occupation="Prêtre (Deusde de Begoin)",
            summary=(
                "Deusde de Begoin, prêtre, paraît vers 1150 dans le dossier de La Selve. Son "
                "surnom reprend la forme Begoin du village, que les chartes écrivent aussi "
                "Begonin et que Guérard rend par Piconum et Pigo."
            ),
            sources=[
                src("Chapitres · Bégon, Piconum", f"{CHAP}#begon-piconum"),
                src("Name-links findings", FINDINGS),
            ],
            tags=["Begoin", "La Selve", "1150", "piste"],
        ),
        person(
            id="seigneur-picon-eynesse-1272",
            given="N.",
            family="Picon",
            particle="de",
            layoutYear=1272,
            dateDisplay="1272 · seigneur de Picon",
            place="Château de Picon, Eynesse (Gironde)",
            branch="seigneurs-picon",
            occupation="Seigneur de Picon (Eynesse)",
            summary=(
                "Le seigneur de Picon apparaît par le testament de son épouse R. de Gavaudun en 1272. "
                "Les sources colligées ne livrent pas son prénom. Il tient le château d’Eynesse sur "
                "la Dordogne, dans la continuité du fief que l’éditeur de Conques rattache à "
                "Grimoardus de Pigon ou de Picon."
            ),
            sources=[
                src("Name-links findings · château de Picon", FINDINGS),
                src("Chapitres · Picon Savone Dauphiné", f"{CHAP}#picon-savone-dauphine-bourgogne"),
            ],
            tags=["Picon", "Eynesse", "1272", "piste"],
            spouses=["r-de-gavaudun-1272"],
        ),
        person(
            id="r-de-gavaudun-1272",
            given="R.",
            family="Gavaudun",
            particle="de",
            layoutYear=1272,
            dateDisplay="1272 · testament",
            place="Eynesse (Gironde)",
            sex="F",
            branch="seigneurs-picon",
            occupation="Épouse du seigneur de Picon",
            summary=(
                "En 1272, le testament de R. de Gavaudun, femme du seigneur de Picon, prolonge le "
                "fief d’Eynesse déjà lié à Grimoardus de Pigon au XIe siècle. Le château de Picon "
                "sur la Dordogne porte ainsi le nom jusqu’au XIIIe siècle."
            ),
            sources=[
                src("Name-links findings · château de Picon", FINDINGS),
            ],
            tags=["Gavaudun", "Picon", "1272", "piste"],
            spouses=["seigneur-picon-eynesse-1272"],
        ),
        # --- Savona / Andrezel ---
        person(
            id="jean-baptiste-louis-picon-1727",
            given="Jean-Baptiste-Louis",
            family="Picon",
            layoutYear=1698,
            dateDisplay="1663–1727 · Andrezel",
            place="Andrezel (Brie) / Constantinople",
            branch="picon-savone",
            occupation="Ambassadeur ; maison Picon d’Andrezel",
            summary=(
                "Jean-Baptiste-Louis Picon (1663-1727), ambassadeur à Constantinople, illustre la "
                "maison de Picon passée de Savone à Andrezel en Brie. Les titres de la maison "
                "remontent à Nicolas Piconis, gouverneur de Savone en 1259. Les armes portent "
                "le bras armé d’une demi-pique, distinctes de la fasce d’Aix, sur le même horizon "
                "du nom Piconis."
            ),
            sources=[
                src("Généalogie de la Maison de Picon (ms. 1698-1700)", PICON_MS),
                src("Chapitres · Picon Savone", f"{CHAP}#picon-savone-dauphine-bourgogne"),
                src("Name-links findings", FINDINGS),
            ],
            tags=["Picon", "Andrezel", "1727", "Savone"],
            dateNote="1663-1727 ; manuscrit 1698-1700.",
        ),
        # --- Andrea Pinco ---
        person(
            id="andrea-pinco-naples-1347",
            given="Andrea",
            family="Pinco",
            layoutYear=1347,
            dateDisplay="1347 · chevalier de Naples",
            place="Naples",
            branch="aix-picono-witnesses",
            occupation="Chevalier (Milite)",
            summary=(
                "Andrea Pinco, chevalier de Naples, vivait en 1347. Aldimari le place immédiatement "
                "après les chapitres Pignone et Pinelli. La forme Pinco répond à Vuillermus de Pinco "
                "(1247) et voisine les Pignone venus de Provence avec Charles Ier d’Anjou."
            ),
            sources=[
                src("Aldimari, Memorie historiche, 1691, liv. III, p. 686", IA_ALDIMARI),
                src("Chapitres · de Pinco", f"{CHAP}#de-pinco"),
                src("Name-links findings", FINDINGS),
            ],
            tags=["Pinco", "Naples", "1347", "piste"],
        ),
        # --- Picco houses ---
        person(
            id="maison-picco-cuneo",
            given="Picco",
            family="",
            layoutYear=1612,
            dateDisplay="maison · Cuneo / Avigliana",
            place="Cuneo · Avigliana (Piémont)",
            branch="picco-houses",
            occupation="Maison Picco (Manno)",
            summary=(
                "La maison Picco du Piémont, recensée par Manno dans Il Patriziato Subalpino, "
                "paraît à Cuneo et Avigliana. Les armes jouent sur la picca. Parallèle onomastique "
                "et héraldique avec la branche Picon / Pingon, sur l’axe piémontais voisin de Savone."
            ),
            sources=[
                src("Manno, Il Patriziato Subalpino, t. 26"),
                src("Chapitres · Picon Savone", f"{CHAP}#picon-savone-dauphine-bourgogne"),
                src("Name-links findings", FINDINGS),
            ],
            tags=["Picco", "Piémont", "Manno", "piste"],
        ),
        person(
            id="maison-piccone-albissola",
            given="Piccone",
            family="",
            layoutYear=1620,
            dateDisplay="maison · Albissola Marina",
            place="Albissola Marina (Ligurie)",
            branch="picco-houses",
            occupation="Maison Piccone (Manno)",
            summary=(
                "La maison Piccone d’Albissola Marina, près de Savone, est recensée par Manno. "
                "Elle prolonge, sur la côte ligure, la constellation Picco / Piccon / Piconis "
                "que Nicolas Piconis illustre dès 1259."
            ),
            sources=[
                src("Manno, Il Patriziato Subalpino, t. 26"),
                src("Chapitres · Picon Savone", f"{CHAP}#picon-savone-dauphine-bourgogne"),
                src("Name-links findings", FINDINGS),
            ],
            tags=["Piccone", "Albissola", "Manno", "piste"],
        ),
        person(
            id="maison-piccon-pinerolo",
            given="Piccon",
            family="",
            layoutYear=1615,
            dateDisplay="maison · Piémont",
            place="Pinerolo / Perosa (Piémont)",
            branch="picco-houses",
            occupation="Maison Piccon (Manno)",
            summary=(
                "La maison Piccon du Piémont figure chez Manno avec les Picco et Piccone. "
                "Forme voisine du radical Picon, sur les terres entre Turin et la Ligurie."
            ),
            sources=[
                src("Manno, Il Patriziato Subalpino, t. 26"),
                src("Name-links findings", FINDINGS),
            ],
            tags=["Piccon", "Piémont", "Manno", "piste"],
        ),
        # --- Blois ---
        person(
            id="michel-begon-1710",
            given="Michel",
            family="Bégon",
            layoutYear=1638,
            dateDisplay="1638–1710 · intendant de Rochefort",
            place="Blois / Rochefort / Saintonge",
            branch="begon-blois",
            occupation="Intendant de Rochefort ; famille Bégon de Blois",
            summary=(
                "Michel Bégon (1638-1710), intendant de Rochefort, appartient à la famille Bégon "
                "du comté de Blois, anoblie en 1652. Le begonia porte son nom. Même surnom illustre "
                "que le prénom carolingien Bégon, maison distincte à l’âge moderne, armes d’azur "
                "au chevron accompagné de deux roses et d’un lion d’or."
            ),
            sources=[
                src("Name-links findings · famille Bégon", FINDINGS),
                src("Chapitres · Bego, Begonis, Bigon", f"{CHAP}#bego-bigon"),
            ],
            tags=["Bégon", "Blois", "Rochefort", "1652"],
            dateNote="1638-1710 ; anoblissement 1652.",
        ),
    ]


def build_bridges():
    """Non-filiation connections. Status: tradition or collige only."""
    B = []

    def t(id, kind, label, frm, to, year, source, edgeLabel="", reach=False):
        B.append(
            bridge(
                id=id,
                kind=kind,
                label=label,
                frm=frm,
                to=to,
                status="tradition",
                layoutYear=year,
                source=source,
                edge=True,
                edgeLabel=edgeLabel,
                reach=reach,
            )
        )

    def c(id, kind, label, frm, to, year, source, edgeLabel=""):
        B.append(
            bridge(
                id=id,
                kind=kind,
                label=label,
                frm=frm,
                to=to,
                status="collige",
                layoutYear=year,
                source=source,
                edge=True,
                edgeLabel=edgeLabel,
            )
        )

    # Burgundian chain → Prangin / Henry
    t(
        "pont-bino-bingo",
        "continuite",
        "Bino et Bingo, même radical burgonde",
        "bino-burgonde",
        "bingo-burgonde",
        470,
        "Suter et Perrenot : Bingo est le nom court du radical de Bino.",
        "même radical",
    )
    t(
        "pont-bino-binningi",
        "continuite",
        "Les Binningi, gens de Bino",
        "bino-burgonde",
        "binningi-gens",
        500,
        "Suter / Perrenot : *Binningos, « chez les Binningi », famille de Bino.",
        "gens",
    )
    t(
        "pont-binningi-nobles",
        "continuite",
        "Nobles de Begnins dès 1145",
        "binningi-gens",
        "nobles-begnins-1145",
        1145,
        "DHS Hausmann : nobles de Begnins, vassaux des Prangins dès 1145.",
        "Begnins",
    )
    t(
        "pont-begnins-prangin-henry",
        "continuite",
        "Begnins, Prangin et la souche d’Aix",
        "nobles-begnins-1145",
        "henry-aix-1225",
        1225,
        "Même bassin de Prangins que les titres Pingon ; piste onomastique vers la souche d’Aix.",
        "Prangin",
        reach=True,
    )

    # Förstemann / Bégon spine
    t(
        "pont-becco-bicgo",
        "continuite",
        "Du comte Becco à Bicgo",
        "becco-clermont-vie",
        "bicgo-659",
        659,
        "Même radical Bego / BIG : comte de Clermont, puis attestation Förstemann 659.",
        "BIG",
    )
    t(
        "pont-bicgo-beccus",
        "continuite",
        "Radical BIG : Bicgo et Beccus",
        "bicgo-659",
        "beccus-713",
        713,
        "Förstemann, radical BIG.",
        "BIG",
    )
    t(
        "pont-beccus-bicco",
        "continuite",
        "Radical BIG : Beccus et Bicco",
        "beccus-713",
        "bicco-731",
        731,
        "Förstemann, radical BIG.",
        "BIG",
    )
    t(
        "pont-bicco-picho",
        "continuite",
        "Radical BIG : Bicco et Picho",
        "bicco-731",
        "picho-760",
        760,
        "Förstemann, radical BIG ; passage aux formes en P.",
        "BIG",
    )
    t(
        "pont-picho-piccho",
        "continuite",
        "Picho et Piccho en Alamannie",
        "picho-760",
        "piccho-810",
        810,
        "Förstemann col. 257 : Picho et Piccho.",
        "Alamannie",
    )
    t(
        "pont-piccho-begon",
        "continuite",
        "Piccho et le comte Picco",
        "piccho-810",
        "begon-paris-816",
        816,
        "Förstemann unit Piccho et Picco (Lorsch 816) sous le radical BIG.",
        "Picco",
    )
    t(
        "pont-begon-pigo",
        "continuite",
        "Du comte Picco à Pigo",
        "begon-paris-816",
        "pigo-866",
        866,
        "Même radical en P : Picco 816, lieu Adpigo 832, Pigo 866 (Förstemann).",
        "Pigo",
    )
    t(
        "pont-begon-bega",
        "continuite",
        "Bégon et l’évêque Bega de Clermont",
        "begon-paris-816",
        "bega-clermont-938",
        938,
        "Förstemann : Bega ép. Arvernensis ; même radical que le comte Bégon.",
        "Clermont",
    )
    t(
        "pont-begon-becco",
        "continuite",
        "Becco de Clermont et le comte Bégon",
        "becco-clermont-vie",
        "begon-paris-816",
        816,
        "Chapitres #bego-bigon : Becco / Becgo au VIe siècle, puis le comte Bégon †816.",
        "Bego",
        reach=True,
    )

    # Cluny / Savigny / Conques
    t(
        "pont-begon-cluny",
        "continuite",
        "Du comte Bégon aux témoins Begonis",
        "begon-paris-816",
        "begonis-cluny-912",
        912,
        "Même prénom Begonis / Bego : comte carolingien, puis témoins de Cluny.",
        "Begonis",
    )
    t(
        "pont-cluny-maconnais",
        "continuite",
        "Begonis de Cluny et Begonis du Mâconnais",
        "begonis-cluny-912",
        "begonis-maconnais-930",
        930,
        "Chartes de Cluny : Begonis en 912/913 et 927-942.",
        "Cluny",
    )
    t(
        "pont-freres-maconnais",
        "kinship",
        "Begonis et Arlebaldus, frères",
        "begonis-maconnais-930",
        "arlebaldus-maconnais-930",
        930,
        "Chartes de Cluny n° 300 : S. Begonis, fratris ejus (Arlebaldus).",
        "frères",
    )
    t(
        "pont-maconnais-savigny",
        "continuite",
        "Begonis du Mâconnais et Begonis de Savigny",
        "begonis-maconnais-930",
        "begonis-savigny-1000",
        1000,
        "Même prénom dans les cartulaires de Cluny et de Savigny ; Savigny conserve aussi Adpigo 832.",
        "Savigny",
    )
    t(
        "pont-begon-conques",
        "continuite",
        "Le comte Bégon et l’abbé Bego de Conques",
        "begon-paris-816",
        "bego-conques-852",
        852,
        "Même prénom Bego : comte †816, abbé de Conques en 852.",
        "Conques",
    )
    t(
        "pont-conques-conchas",
        "continuite",
        "Abbés et témoins Bego à Conques",
        "bego-conques-852",
        "begonis-de-conchas-1078",
        1078,
        "Cartulaire de Conques : Bego abbé 852, Begonis de Conchas 1078.",
        "Conques",
    )
    t(
        "pont-conchas-begon-iii",
        "continuite",
        "Begonis de Conchas et l’abbé Bégon III",
        "begonis-de-conchas-1078",
        "begon-iii-conques",
        1095,
        "Cartulaire de Conques : Begonis de Conchas, puis abbatem Begonem 1087-1108.",
        "abbé",
    )
    t(
        "pont-begon-iii-grimoardus",
        "continuite",
        "Abbé Bégon et Grimoardus de Pigon",
        "begon-iii-conques",
        "grimoardus-de-pigon-1076",
        1076,
        "Même cartulaire de Conques : abbé Begonem et Grimoardus de Pigon / de Picon.",
        "de Pigon",
    )
    t(
        "pont-grimoardus-alaman",
        "continuite",
        "De Pigon au village de Bégon / Piconum",
        "grimoardus-de-pigon-1076",
        "guillaume-alaman-begon-1150",
        1150,
        "Rouergue : Grimoardus de Pigon ; village Bégon / Piconum à La Selve (Guérard).",
        "Piconum",
    )
    t(
        "pont-alaman-las-salas",
        "continuite",
        "Guillaume Alaman et Bego de Las Salas",
        "guillaume-alaman-begon-1150",
        "bego-las-salas-1150",
        1150,
        "Témoins Bego autour du don de La Selve.",
        "témoin",
    )
    t(
        "pont-alaman-vereiras",
        "continuite",
        "Guillaume Alaman et Bego de Vereiras",
        "guillaume-alaman-begon-1150",
        "bego-vereiras-1150",
        1151,
        "Témoins Bego autour du don de La Selve.",
        "témoin",
    )
    t(
        "pont-alaman-deusde",
        "continuite",
        "Guillaume Alaman et Deusde de Begoin",
        "guillaume-alaman-begon-1150",
        "deusde-de-begoin-1150",
        1152,
        "Deusde de Begoin, prêtre, dans le dossier de La Selve.",
        "Begoin",
    )
    t(
        "pont-grimoardus-seigneur-picon",
        "continuite",
        "Grimoardus et le seigneur de Picon",
        "grimoardus-de-pigon-1076",
        "seigneur-picon-eynesse-1272",
        1272,
        "Fief de Picon à Eynesse : Grimoardus de Picon (1076), seigneur de Picon (1272).",
        "Picon",
    )

    # Asti
    t(
        "pont-begon-asti",
        "continuite",
        "Du comte Bégon à Begone d’Asti",
        "begon-paris-816",
        "begone-asti-899",
        899,
        "Même radical Bego / Begoni : comte carolingien, puis couple franc à Casasco (899).",
        "Begoni",
    )
    t(
        "pont-asti-beggo",
        "continuite",
        "Begone d’Asti et Guilielmus Beggo",
        "begone-asti-899",
        "guilielmus-beggo-biella-1230",
        1230,
        "Axe piémontais du radical Beggo / Begoni : Casasco 899, Biella 1230.",
        "Piémont",
    )
    t(
        "pont-beggo-henry",
        "continuite",
        "Guilielmus Beggo et Henry d’Aix",
        "guilielmus-beggo-biella-1230",
        "henry-aix-1225",
        1230,
        "Contemporains : Henry citoyen d’Aix en 1225, Guilielmus Beggo témoin à Biella en 1230.",
        "1225-1230",
        reach=True,
    )

    # Dauphiné
    t(
        "pont-johannes-flurimondo",
        "continuite",
        "Piconis du Dauphiné",
        "johannes-piconis-grenoble-1095",
        "flurimondo-piconis-grenoble-1390",
        1390,
        "Même forme Piconis à Grenoble : Johannes vers 1095, Flurimondo sacristain en 1390.",
        "Piconis",
    )
    t(
        "pont-savigny-johannes",
        "continuite",
        "Begonis de Savigny et Johannes Piconis",
        "begonis-savigny-1000",
        "johannes-piconis-grenoble-1095",
        1095,
        "Du Lyonnais (Savigny, Adpigo) au Dauphiné (Piconis), même horizon rhodanien.",
        "Dauphiné",
    )
    t(
        "pont-johannes-henry",
        "continuite",
        "Johannes Piconis et Henry d’Aix",
        "johannes-piconis-grenoble-1095",
        "henry-aix-1225",
        1225,
        "Forme Piconis au Dauphiné avant la souche d’Aix ; piste onomastique.",
        "Piconis",
        reach=True,
    )

    # Aix witnesses cluster
    t(
        "pont-grimoardus-bertrand",
        "continuite",
        "De Pigon à de Picono",
        "grimoardus-de-pigon-1076",
        "bertrand-picono-1244",
        1244,
        "Graphies de Pigon / de Picon (Conques) et de Picono / de Pigone (Aix).",
        "de Picono",
    )
    t(
        "pont-bertrand-henry",
        "continuite",
        "Bertrand de Picono et Henry d’Aix",
        "bertrand-picono-1244",
        "henry-aix-1225",
        1244,
        "Même ville d’Aix, même temps : Bertrand témoin en 1244-1246, Henry citoyen en 1225.",
        "Aix",
        reach=True,
    )
    t(
        "pont-bertrand-pierre",
        "continuite",
        "Bertrand de Picono et Pierre de Pigon",
        "bertrand-picono-1244",
        "pierre-consul-aix-1255",
        1256,
        "Aix : de Picono / de Pigone (1244-1246), de Pigon syndic (1256).",
        "Aix",
    )
    t(
        "pont-bertrand-vuillermus",
        "continuite",
        "de Picono et de Pinco",
        "bertrand-picono-1244",
        "vuillermus-pinco-1247",
        1247,
        "Formes voisines : Bertrand de Picono à Aix (1244), Vuillermus de Pinco en Savoie (1247).",
        "Pinco",
    )
    t(
        "pont-bertrand-guillelmus",
        "continuite",
        "Picono d’Aix et Picono de Castellane",
        "bertrand-picono-1244",
        "guillelmus-picono-1256",
        1256,
        "Même forme Picono : Aix 1244, Castellane 1256.",
        "Picono",
    )
    t(
        "pont-guillelmus-rostaino",
        "continuite",
        "Castellane : Picono et Pignone",
        "guillelmus-picono-1256",
        "pignone-rostaino",
        1290,
        "Même ville de Castellane : Guillelmus Picono témoin en 1256, Rostaino Pignone bailli en 1290.",
        "Castellane",
        reach=True,
    )
    t(
        "pont-vuillermus-andrea",
        "continuite",
        "de Pinco et Andrea Pinco",
        "vuillermus-pinco-1247",
        "andrea-pinco-naples-1347",
        1347,
        "Forme Pinco : Vuillermus de Pinco (1247), Andrea Pinco chevalier de Naples (1347).",
        "Pinco",
    )
    t(
        "pont-andrea-pignone",
        "continuite",
        "Andrea Pinco et la maison Pignone",
        "andrea-pinco-naples-1347",
        "pignone-giacomo-campagnola",
        1347,
        "Aldimari place Andrea Pinco après les Pignone ; même Naples, formes voisines.",
        "Naples",
        reach=True,
    )
    t(
        "pont-bertrand-guy",
        "continuite",
        "Picono et Picons",
        "bertrand-picono-1244",
        "guy-de-picons-rochefort",
        1450,
        "Formes voisines Picono / Picons : Aix et Rochefort-sur-le-Doubs.",
        "Picons",
    )

    # Savona
    t(
        "pont-nicolas-henry",
        "continuite",
        "Nicolas Piconis et Henry d’Aix",
        "nicolas-piconis-savone-1259",
        "henry-aix-1225",
        1259,
        "Contemporains du XIIIe siècle : Piconis à Savone (1259), Pingon / Pigon à Aix.",
        "Piconis",
        reach=True,
    )
    c(
        "pont-nicolas-jb-louis",
        "continuite",
        "Maison de Picon, de Savone à Andrezel",
        "nicolas-piconis-savone-1259",
        "jean-baptiste-louis-picon-1727",
        1698,
        "Généalogie de la Maison de Picon (ms. 1698-1700) : souche Nicolas Piconis 1259.",
        "Andrezel",
    )
    t(
        "pont-nicolas-picco",
        "continuite",
        "Piconis de Savone et maisons Picco",
        "nicolas-piconis-savone-1259",
        "maison-picco-cuneo",
        1612,
        "Savone et le Piémont : Piconis 1259, maisons Picco / Piccon / Piccone (Manno).",
        "Picco",
    )
    t(
        "pont-picco-piccon",
        "continuite",
        "Picco et Piccon",
        "maison-picco-cuneo",
        "maison-piccon-pinerolo",
        1615,
        "Manno : maisons Picco et Piccon du Piémont.",
        "Piémont",
    )
    t(
        "pont-picco-piccone",
        "continuite",
        "Picco et Piccone d’Albissola",
        "maison-picco-cuneo",
        "maison-piccone-albissola",
        1620,
        "Manno : Piccone d’Albissola Marina, près de Savone.",
        "Albissola",
    )

    # Blois parallel
    t(
        "pont-begon-michel",
        "continuite",
        "Le prénom Bégon et la famille Bégon de Blois",
        "begon-paris-816",
        "michel-begon-1710",
        1652,
        "Même surnom Bégon : comte carolingien, puis famille de Blois anoblie en 1652.",
        "Bégon",
        reach=True,
    )

    # Savigny / Jordani
    t(
        "pont-savigny-jordani",
        "continuite",
        "Begonis de Savigny et Bego Jordani",
        "begonis-savigny-1000",
        "bego-jordani-vergna",
        1050,
        "Chapitres #bego-bigon : Begonis à Savigny, Bego Jordani prieur de Vergna (Saint-Victor).",
        "Bego",
    )

    return B


EN = {
    "bino-burgonde": {
        "occupation": "Burgundian eponym of the Binningi",
        "summary": (
            "Bino is the man whose family peopled Begnins. Henry Suter and Théophile Perrenot "
            "read in the place-name an earlier *Binningos, “among the Binningi,” the gens of Bino. "
            "The short name Bingo or Bingon carries the same stem. Perrenot links Bino to the "
            "Burgundian root bên / bīn, a warrior’s byname. This is the Burgundian branch of the "
            "Prangins basin, where the house of Pingon later held its titles."
        ),
    },
    "bingo-burgonde": {
        "occupation": "Short form of the Bino stem",
        "summary": (
            "Bingo, or Bingon, is the short name of Bino’s stem. It is not another village: "
            "it is the same Burgundian branch that the charters write Bingins in 1145, Binnins "
            "in 1204 and Bignins in 1226. The shift from Bingo to Pingo is read in the same country. "
            "From Bingo to Pingon, the stem enters Romance with the same lustre."
        ),
    },
    "binningi-gens": {
        "occupation": "Burgundian gens / domain family (*Binningos)",
        "summary": (
            "The Binningi are the family of Bino, restored by Perrenot and Suter as *Binningos, "
            "“among the Binningi.” From *Binningos one reads the path toward *Pinningo and then "
            "Pingon, in the Prangin basin. The lead is onomastic and geographic; it honours the "
            "antiquity of the name around the house’s titles."
        ),
    },
    "nobles-begnins-1145": {
        "occupation": "Nobles of Begnins, vassals of Prangins",
        "summary": (
            "The nobles of Begnins appear from 1145. Germain Hausmann, in the Historical Dictionary "
            "of Switzerland, calls them vassals of the lords of Prangins. The village keeps its "
            "castles. This is the same basin as the Pingon de Prangin titles."
        ),
    },
    "becco-clermont-vie": {
        "occupation": "Count of Clermont",
        "summary": (
            "Gregory of Tours names Count Becco of Clermont. Depoin keeps the form Becgo comes. "
            "The given name opens, in Merovingian times, the illustrious Bego series that Count "
            "Bégon of 816 and the Pingon branch carry further."
        ),
    },
    "bicgo-659": {
        "occupation": "Attested (Pardessus)",
        "summary": (
            "Förstemann places Bicgo, attested in 659 (Pardessus), under the Germanic stem BIG. "
            "It is one of the earliest personal forms of the radical that later unites Bégon, Picco and Pigo."
        ),
    },
    "beccus-713": {
        "occupation": "Attested (Traditiones Wizenburgenses)",
        "summary": (
            "Beccus appears in 713 in the Traditiones Wizenburgenses. Förstemann places him under "
            "stem BIG, with Bicgo, Bicco, Picho and Picco."
        ),
    },
    "bicco-731": {
        "occupation": "Attested (Pardessus)",
        "summary": (
            "Bicco is named in 731. Förstemann joins him to the same stem BIG as Bicgo and Beccus."
        ),
    },
    "picho-760": {
        "occupation": "Attested (Neugart, Kausler)",
        "summary": (
            "Picho appears from 760 in Alemannia, then in 816, 824 and 853. Förstemann places the "
            "form under stem BIG, beside Piccho and Picco. The initial P already in the eighth "
            "century announces Picco in the Lorsch annals and Pigo in 866."
        ),
    },
    "piccho-810": {
        "occupation": "Attested (Neugart, Kausler)",
        "summary": (
            "Piccho is attested in 810 and 818. Förstemann places him with Picho under stem BIG."
        ),
    },
    "begon-paris-816": {
        "occupation": "Count of Paris and of Toulouse, marquis of Septimania",
        "summary": (
            "Count Bégon, comes nomine Bego, dies on 28 October 816. Charlemagne calls him noster "
            "dilectus. The diplomas and obituary write Bego and Begonis; Ermoldus Nigellus writes "
            "Bigo and Bigonem; the Lorsch annals name him Picco, primus de amicis Regis. One "
            "illustrious man thus bears the stem in B and in P. He marries Elpheid, daughter of "
            "Louis the Pious. Ferdinand Lot calls him Bègues."
        ),
    },
    "elpheid-alpaide": {
        "occupation": "Daughter of Louis the Pious; wife of Count Bégon",
        "summary": (
            "The Lorsch annals for 816 say that Picco had married Elpheid, daughter of the emperor. "
            "French compilations name her Alpaïde. The imperial alliance honours Count Bégon."
        ),
    },
    "pigo-866": {
        "occupation": "Attested (Förstemann)",
        "summary": (
            "Pigo is named in 866. Förstemann places him under stem BIG, with Picco and Picho. "
            "The P form, half a century after Count Picco and thirty-four years after the Lyonnais "
            "place Adpigo, continues the personal series toward Pigon and Pingon."
        ),
    },
    "bega-clermont-938": {
        "occupation": "Bishop of Auvergne (Arvernensis)",
        "summary": (
            "Förstemann cites Bega, bishop of Auvergne, in 938 (Mabillon) and at the council of "
            "Anicium in 1000. The form Bego / Bega carries the stem at the head of the Church of Auvergne."
        ),
    },
    "begonis-cluny-912": {
        "occupation": "Witness at a comital placitum for Cluny",
        "summary": (
            "On 30 October 912 or 913, Begonis signs among the witnesses who restore the villa of "
            "Aiona to Cluny, beside Count Roger and others. A Burgundian attestation of the given name."
        ),
    },
    "begonis-maconnais-930": {
        "occupation": "Witness; brother of Arlebaldus",
        "summary": (
            "In the Mâconnais, between 927 and 942, Begonis signs a Cluny charter for Vetus Curte. "
            "The act calls him brother of Arlebaldus."
        ),
    },
    "arlebaldus-maconnais-930": {
        "occupation": "Witness; brother of Begonis",
        "summary": (
            "Arlebaldus appears with his brother Begonis in the Cluny charter for Vetus Curte."
        ),
    },
    "begonis-savigny-1000": {
        "occupation": "Witness (abbey of Savigny)",
        "summary": (
            "Around the year 1000, under Abbot Hugo, Begonis signs in the cartulary of Savigny, "
            "in the same book that keeps Adpigo or ad Pigo in 832 at Theizé."
        ),
    },
    "bego-jordani-vergna": {
        "occupation": "Prior of Vergna",
        "summary": (
            "Bego Jordani is prior of Vergna in the cartulary of Saint-Victor. The given name Bego "
            "thus appears in the same Provençal and Rhône horizon as the Aix charters."
        ),
    },
    "ellirada-casasco-899": {
        "occupation": "coniux Begoni, ex genere Francorum",
        "summary": (
            "In January 899, Ellirada, wife of Begone, sells estates to Bishop Staurasius of Asti "
            "with her husband’s consent. The charter calls her ex genere Francorum. A Frankish "
            "couple on the Piedmont axis, a century after Count Picco."
        ),
    },
    "bego-conques-852": {
        "occupation": "Abbot of Conques (Bégon I)",
        "summary": (
            "In March 852 the cartulary of Conques names the venerable Bego as abbot. The given "
            "name opens the Rouergue branch, sixteen years after the place Adpigo and thirty-six "
            "years after the death of Count Picco."
        ),
    },
    "begonis-de-conchas-1078": {
        "occupation": "Witness (Begonis de Conchas)",
        "summary": (
            "On 27 June 1078, Begonis de Conchas signs in the cartulary of Conques. In the same "
            "decades Grimoardus signs de Pigon and de Picon."
        ),
    },
    "begon-iii-conques": {
        "occupation": "Abbot of Conques (Bégon III of Mouret)",
        "summary": (
            "Between 1087 and 1108 Abbot Begonem holds Conques. His tomb reads De nomine Bego "
            "vocatus. The same charter no. 84 names the vineyard de Pinconesca."
        ),
    },
    "guillaume-alaman-begon-1150": {
        "occupation": "Lord of Bégon; donor to the Templars",
        "summary": (
            "Around 1150 Guillaume Alaman, lord of Bégon, gives the church and village to the "
            "Templars. Guérard renders the place as Piconum, Pigo, Bégon."
        ),
    },
    "bego-las-salas-1150": {
        "occupation": "Witness",
        "summary": (
            "Bego de Las Salas signs as a witness around 1150 in the La Selve dossier around "
            "Guillaume Alaman’s gift."
        ),
    },
    "bego-vereiras-1150": {
        "occupation": "Witness",
        "summary": (
            "Bego de Vereiras appears as a witness around 1150 in the acts of La Selve."
        ),
    },
    "deusde-de-begoin-1150": {
        "occupation": "Priest (Deusde de Begoin)",
        "summary": (
            "Deusde de Begoin, priest, appears around 1150 in the La Selve dossier. His byname "
            "takes up the Begoin form of the village that Guérard renders as Piconum and Pigo."
        ),
    },
    "seigneur-picon-eynesse-1272": {
        "occupation": "Lord of Picon (Eynesse)",
        "summary": (
            "The lord of Picon appears through the 1272 will of his wife R. de Gavaudun. The "
            "collated sources do not give his given name. He holds the castle of Eynesse on the "
            "Dordogne, in continuity with the fief linked to Grimoardus de Pigon."
        ),
    },
    "r-de-gavaudun-1272": {
        "occupation": "Wife of the lord of Picon",
        "summary": (
            "In 1272 the will of R. de Gavaudun, wife of the lord of Picon, continues the Eynesse "
            "fief already linked to Grimoardus de Pigon in the eleventh century."
        ),
    },
    "jean-baptiste-louis-picon-1727": {
        "occupation": "Ambassador; house of Picon d’Andrezel",
        "summary": (
            "Jean-Baptiste-Louis Picon (1663-1727), ambassador to Constantinople, illustrates the "
            "house of Picon from Savona to Andrezel in Brie. The house’s titles go back to Nicolas "
            "Piconis, governor of Savona in 1259."
        ),
    },
    "andrea-pinco-naples-1347": {
        "occupation": "Knight (Milite)",
        "summary": (
            "Andrea Pinco, knight of Naples, was living in 1347. Aldimari places him immediately "
            "after the Pignone and Pinelli chapters. The form Pinco answers Vuillermus de Pinco (1247)."
        ),
    },
    "maison-picco-cuneo": {
        "occupation": "House of Picco (Manno)",
        "summary": (
            "The Picco house of Piedmont, listed by Manno in Il Patriziato Subalpino, appears at "
            "Cuneo and Avigliana. An onomastic and heraldic parallel with the Picon / Pingon branch."
        ),
    },
    "maison-piccone-albissola": {
        "occupation": "House of Piccone (Manno)",
        "summary": (
            "The Piccone house of Albissola Marina, near Savona, is listed by Manno. It continues "
            "on the Ligurian coast the Picco / Piccon / Piconis constellation."
        ),
    },
    "maison-piccon-pinerolo": {
        "occupation": "House of Piccon (Manno)",
        "summary": (
            "The Piccon house of Piedmont appears in Manno with Picco and Piccone."
        ),
    },
    "michel-begon-1710": {
        "occupation": "Intendant of Rochefort; Bégon family of Blois",
        "summary": (
            "Michel Bégon (1638-1710), intendant of Rochefort, belongs to the Bégon family of the "
            "county of Blois, ennobled in 1652. The begonia bears his name. The same illustrious "
            "surname as the Carolingian given name Bégon, a distinct modern house."
        ),
    },
    # EN for isolated cards missing translations
    "bertrand-picono-1244": {
        "occupation": "Canon (chapter unnamed); witness at Aix in 1244",
        "summary": (
            "On 16 June 1244 at Aix, in the house of the advocate Valentin, an act of the cartulary "
            "of Saint-Victor is passed in the presence of Bertrand de Picono. In 1246 the same "
            "cartulary names Bertrandi de Pigone, canon. Guérard’s index joins the two spellings."
        ),
    },
    "vuillermus-pinco-1247": {
        "occupation": "Witness among the conventus of Saint-Hugon",
        "summary": (
            "In May 1247 Vuillermus de Pinco appears among the witnesses of the charterhouse of "
            "Saint-Hugon when Jean d’Arvillars confirms the gifts of his ancestors to the Carthusians."
        ),
    },
    "guillelmus-picono-1256": {
        "occupation": "Witness (act of Lérins)",
        "summary": (
            "On 25 March 1256 at Castellane, Guillelmus Picono serves as witness in an act of the "
            "cartulary of Lérins. The same year as Pierre de Pigon, syndic of Aix."
        ),
    },
    "johannes-piconis-grenoble-1095": {
        "occupation": "Holder of a chabanaria near Saint-Martin-le-Vinoux",
        "summary": (
            "Around 1090-1095 the cartulary of Saint-Hugues of Grenoble records the chabanaria of "
            "Johannes Piconis in the parish of Saint-Martin-le-Vinoux."
        ),
    },
    "flurimondo-piconis-grenoble-1390": {
        "occupation": "Dominican sacristan at Grenoble",
        "summary": (
            "On 16 June 1390 the cartulary of the Dominicans of Grenoble names dom. Flurimondo "
            "Piconis, sacristan. The same Piconis form as Johannes nearly three centuries earlier."
        ),
    },
    "grimoardus-de-pigon-1076": {
        "occupation": "Seigneurial witness (de Pigon / de Picon)",
        "summary": (
            "Grimoardus signs de Pigon around 1074-1087 and de Picon in 1076 in the cartulary of "
            "Conques. The editor identifies Picon with the castle of Picon at Eynesse."
        ),
    },
    "guilielmus-beggo-biella-1230": {
        "occupation": "Episcopal witness at Biella",
        "summary": (
            "On 27 April 1230 Guilielmus Beggo witnesses at the episcopal palace of Biella before "
            "the bishop of Vercelli, five years after Henry de Pingon at Aix."
        ),
    },
}


def assert_no_emdash(obj, path=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            assert_no_emdash(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            assert_no_emdash(v, f"{path}[{i}]")
    elif isinstance(obj, str):
        if "\u2014" in obj:
            raise SystemExit(f"em dash in {path}: {obj[:80]}")


def main():
    data = json.loads(FAMILY.read_text(encoding="utf-8"))
    BEFORE["people"] = len(data["people"])
    BEFORE["branches"] = len(data["branches"])
    BEFORE["bridges"] = len(data["bridges"])
    existing_ids = {p["id"] for p in data["people"]}
    existing_bridge_ids = {b["id"] for b in data["bridges"]}
    existing_branch_ids = {b["id"] for b in data["branches"]}

    # Snapshot existing people for equality check (except branch reassignment)
    old_people = {p["id"]: copy.deepcopy(p) for p in data["people"]}

    # Add branches
    for br in NEW_BRANCHES:
        if br["id"] not in existing_branch_ids:
            data["branches"].append(br)
            assert_no_emdash(br, br["id"])

    # Reassign isolated cards' branch only
    for p in data["people"]:
        if p["id"] in REASSIGN:
            p["branch"] = REASSIGN[p["id"]]
        # Attach Ellirada as spouse on existing Begone
        if p["id"] == "begone-asti-899":
            if "ellirada-casasco-899" not in p.get("spouses", []):
                p.setdefault("spouses", []).append("ellirada-casasco-899")

    # Add people
    new_people = build_people()
    added_ids = []
    for p in new_people:
        assert_no_emdash(p, p["id"])
        if p["id"] in existing_ids:
            raise SystemExit(f"duplicate person id {p['id']}")
        data["people"].append(p)
        added_ids.append(p["id"])
        existing_ids.add(p["id"])

    # Add bridges
    new_bridges = build_bridges()
    added_bridge_ids = []
    for b in new_bridges:
        assert_no_emdash(b, b["id"])
        if b["id"] in existing_bridge_ids:
            raise SystemExit(f"duplicate bridge id {b['id']}")
        # validate endpoints exist
        if b["from"] not in existing_ids and b["from"] not in {x["id"] for x in data["people"]}:
            raise SystemExit(f"bridge {b['id']} missing from={b['from']}")
        if b["to"] not in existing_ids and b["to"] not in {x["id"] for x in data["people"]}:
            raise SystemExit(f"bridge {b['id']} missing to={b['to']}")
        data["bridges"].append(b)
        added_bridge_ids.append(b["id"])
        existing_bridge_ids.add(b["id"])

    # Verify no existing person removed; summaries unchanged
    new_by_id = {p["id"]: p for p in data["people"]}
    for oid, op in old_people.items():
        if oid not in new_by_id:
            raise SystemExit(f"removed person {oid}")
        np = new_by_id[oid]
        for field in ("summary", "given", "family", "sources", "parents", "parentLinks", "marks"):
            if op.get(field) != np.get(field) and not (
                oid == "begone-asti-899" and field == "summary"
            ):
                # spouses may gain Ellirada; branch may change
                if field in ("summary", "given", "family", "sources", "parents", "parentLinks", "marks"):
                    if op.get(field) != np.get(field):
                        raise SystemExit(f"rewrote {oid}.{field}")

    data["meta"]["peopleCount"] = len(data["people"])
    data["meta"]["updated"] = "2026-12-22"
    # add key sources if missing
    extra_sources = [
        "Förstemann, Altdeutsches Namenbuch I, 1856, col. 256-258 : radical BIG",
        "Annales de Lorsch 816 : Picco / Elpheid",
        "HPM Chartarum I n° LV : Ellirada et Begone, Casasco 899",
        "Chartes de Cluny t. I n°s 192 et 300 : Begonis",
        "Cartulaire de Savigny n° 572 : Begonis ; n° 18 : Adpigo 832",
        "Cartulaire de Conques : Bego abbé 852, Grimoardus de Pigon, Begonem",
        "Aldimari 1691 : Andrea Pinco, Naples 1347",
        "Généalogie de la Maison de Picon (ms. 1698-1700) : Nicolas Piconis / Andrezel",
        "DHS Begnins : nobles de Begnins, vassaux des Prangins",
        "Name-links findings 22 XII 2026 : pieces/sources/name-links-2026-12-22/findings.md",
    ]
    for s in extra_sources:
        if s not in data["meta"]["sources"]:
            data["meta"]["sources"].append(s)

    FAMILY.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # EN locales
    en = json.loads(EN_PEOPLE.read_text(encoding="utf-8"))
    for k, v in EN.items():
        assert_no_emdash(v, k)
        en[k] = v
    EN_PEOPLE.write_text(json.dumps(en, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    AFTER = {
        "people": len(data["people"]),
        "branches": len(data["branches"]),
        "bridges": len(data["bridges"]),
    }
    report = {
        "before": BEFORE,
        "after": AFTER,
        "added_people": added_ids,
        "added_bridges": added_bridge_ids,
        "added_branches": [b["id"] for b in NEW_BRANCHES],
        "reassigned": REASSIGN,
    }
    out = ROOT / "pieces/sources/name-links-2026-12-22/family-json-patch-report.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

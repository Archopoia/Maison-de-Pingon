#!/usr/bin/env python3
"""Add Grimoardus / Piconis findings, bridges, and enrich thin card stories.

Additive only. Does not invent facts. No em dashes. No word « stock ».
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FAMILY = ROOT / "data" / "family.json"
EN_PEOPLE = ROOT / "locales" / "en" / "people.json"
HASHES = ROOT / "locales" / "en" / "hashes.json"
REPORT = ROOT / "pieces" / "sources" / "grimoardus-piconis-2026-12-22" / "patch-report.json"


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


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
    if url:
        return {"label": label, "url": url}
    return {"label": label}


def display_name(p):
    parts = [p.get("particle") or "", p.get("given") or "", p.get("family") or ""]
    return " ".join(x for x in parts if x).strip() or p.get("id", "")


def words(s: str) -> int:
    return len(re.findall(r"\w+", s or "", flags=re.UNICODE))


def append_unique(text: str, addition: str) -> str:
    text = (text or "").rstrip()
    addition = (addition or "").strip()
    if not addition:
        return text
    if addition in text:
        return text
    if not text:
        return addition
    return text + "\n\n" + addition


NEW_PEOPLE = [
    person(
        id="willelmus-grimoardi-1074",
        given="Willelmus",
        family="Grimoardi",
        layoutYear=1078,
        dateDisplay="1074-1087+ · Le Canet, Bretenord, Montravel",
        place="Le Canet (Port-Sainte-Foy) / Bretenord / Montravel (Dordogne)",
        branch="seigneurs-picon",
        occupation="Seigneur donateur (Saint-Jean de Canneto, Sainte-Marie de Bretenord)",
        aliases=["Guillelmus Grimoardus", "Guillaume Grimoard", "Willelmi Grimoardi"],
        tags=["Grimoard", "Canet", "Conques", "Saint-Florent", "1074"],
        parents=["grimoardus-de-pigon-1076", "n-montravel-epouse-grimoardus"],
        parentLinks=[
            {
                "id": "grimoardus-de-pigon-1076",
                "status": "tradition",
                "source": "Patronyme Grimoardi, cosignature immédiate après Grimoardus de Pigon (Conques n° 52), et Le Canet face au château de Picon.",
            },
            {
                "id": "n-montravel-epouse-grimoardus",
                "status": "tradition",
                "source": "Saint-Florent IX : Bos de Monte Revello, avunculus eorum, oncle maternel de Guillaume et d’Arnaud.",
            },
        ],
        children=[],
        spouses=[],
        summary=(
            "Willelmus Grimoardi, ou Guillelmus Grimoardus, signe immédiatement après Grimoardus de Pigon "
            "dans le cartulaire de Conques n° 52 (1074-1087) : « S. Willelmi Gardone. S. Grimoardi de Pigon. "
            "S. Willelmi Grimoardi. » Avec son frère Arnaldus, il donne l’église de Saint-Jean de Canneto "
            "(Le Canet, face à Eynesse et au château de Picon) dans Conques n° 54 (1074-1081) : "
            "« Ego Willelmus Grimoardi et frater meus Arnaldus. » Il donne aussi sa part de Sainte-Marie "
            "de Bretenord au cartulaire de Saint-Florent n° IX, et paraît comme témoin aux actes "
            "Saint-Florent I et III. Son oncle maternel est Boson de Montravel. La continuité du "
            "patronyme et du paysage de la Dordogne le rattache à Grimoardus de Pigon, et par là à la "
            "constellation Pigon / Picon qui rejoint plus tard les formes aixoises de la maison de Pingon."
        ),
        sources=[
            src("Conques, Desjardins, n° 52", "https://www.lacabalesta.it/biblioteca/SantaFede/Desjardins/CartulairedeConques/Cartes/Cart052.html"),
            src("Conques, Desjardins, n° 54", "https://www.lacabalesta.it/biblioteca/SantaFede/Desjardins/CartulairedeConques/Cartes/Cart054.html"),
            src("Cartulaire de Saint-Florent (Guyenne)", "https://guyenne.fr/ArchivesPerigord/Cartulaires/cartulaire_saint-florent.htm"),
            src("Chapitres · Piconis et Picons", "chapitres.html#picon-savone-dauphine-bourgogne"),
        ],
        dateNote="Conques n°s 52 et 54 ; Saint-Florent IX, I, III.",
    ),
    person(
        id="arnaldus-grimoardi-1074",
        given="Arnaldus",
        family="Grimoardi",
        layoutYear=1079,
        dateDisplay="1074-1087+ · Le Canet, Bretenord",
        place="Le Canet / Bretenord (Dordogne)",
        branch="seigneurs-picon",
        occupation="Seigneur donateur, frère de Willelmus Grimoardi",
        aliases=["Arnaldus Grimoardus", "Arnaud Grimoard"],
        tags=["Grimoard", "Canet", "Conques", "Saint-Florent", "1074"],
        parents=["grimoardus-de-pigon-1076", "n-montravel-epouse-grimoardus"],
        parentLinks=[
            {
                "id": "grimoardus-de-pigon-1076",
                "status": "tradition",
                "source": "Patronyme Grimoardi et don conjoint avec Willelmus ; même paysage que Grimoardus de Pigon.",
            },
            {
                "id": "n-montravel-epouse-grimoardus",
                "status": "tradition",
                "source": "Saint-Florent IX : Bos, avunculus eorum.",
            },
        ],
        summary=(
            "Arnaldus Grimoardi, ou Arnaldus Grimoardus, est le frère de Willelmus. Conques n° 54 les nomme "
            "ensemble pour la donation de Saint-Jean de Canneto. Saint-Florent IX précise « Arnaldus Grimoardus, "
            "frater ejus » lors du don de Sainte-Marie de Bretenord, avec Boson de Montravel pour oncle maternel. "
            "Frère de Guillaume par l’acte ; fils vraisemblable de Grimoardus de Pigon par le patronyme et le "
            "voisinage du Canet et de Picon. Il enrichit la branche des seigneurs de Picon avant les actes d’Aix."
        ),
        sources=[
            src("Conques, Desjardins, n° 54", "https://www.lacabalesta.it/biblioteca/SantaFede/Desjardins/CartulairedeConques/Cartes/Cart054.html"),
            src("Cartulaire de Saint-Florent (Guyenne)", "https://guyenne.fr/ArchivesPerigord/Cartulaires/cartulaire_saint-florent.htm"),
        ],
        dateNote="Conques n° 54 ; Saint-Florent IX.",
    ),
    person(
        id="boson-montravel-1080",
        given="Boson",
        family="Montravel",
        particle="de",
        layoutYear=1085,
        dateDisplay="v. 1080-1100 · Montravel",
        place="Montravel (Dordogne)",
        branch="seigneurs-picon",
        occupation="Seigneur de Montravel ; oncle maternel de Guillaume et d’Arnaud Grimoard",
        aliases=["Boso de Mont Revel", "Bos de Monte Revello"],
        tags=["Montravel", "Saint-Florent", "avunculus"],
        parents=["isarn-montravel"],
        parentLinks=[
            {
                "id": "isarn-montravel",
                "status": "acte",
                "source": "Saint-Florent XLII : Boso de Mont Revel, filius Isarn.",
            }
        ],
        children=[],
        summary=(
            "Boson de Montravel, Boso de Mont Revel, fils d’Isarn, paraît au cartulaire de Saint-Florent. "
            "L’acte IX le nomme « Bos de Monte Revello, avunculus eorum », oncle maternel de Willelmus et "
            "d’Arnaldus Grimoardi. L’acte XLII le dit « Boso de Mont Revel, filius Isarn, quando fratrem suum "
            "Armannum fecit monacum », lorsqu’il fait moine son frère Arman. Il ancre l’alliance des Grimoard "
            "avec la seigneurie de Montravel, en amont du château de Picon et de Grimoardus de Pigon."
        ),
        sources=[
            src("Cartulaire de Saint-Florent (Guyenne)", "https://guyenne.fr/ArchivesPerigord/Cartulaires/cartulaire_saint-florent.htm"),
        ],
        dateNote="Saint-Florent IX et XLII.",
    ),
    person(
        id="n-montravel-epouse-grimoardus",
        given="N.",
        family="Montravel",
        particle="de",
        sex="F",
        layoutYear=1055,
        dateDisplay="XIe s. · sœur de Boson et d’Arman de Montravel",
        place="Montravel / Picon (Dordogne)",
        branch="seigneurs-picon",
        occupation="Épouse de Grimoardus de Pigon ; fille d’Isarn de Montravel",
        tags=["Montravel", "épouse", "tradition"],
        parents=["isarn-montravel"],
        parentLinks=[
            {
                "id": "isarn-montravel",
                "status": "tradition",
                "source": "Inférée de Saint-Florent IX : Bos, avunculus eorum, oncle maternel des fils Grimoardi.",
            }
        ],
        spouses=["grimoardus-de-pigon-1076"],
        children=["willelmus-grimoardi-1074", "arnaldus-grimoardi-1074"],
        summary=(
            "Cette dame de Montravel n’est pas nommée dans les chartes, mais Saint-Florent IX fait de Boson "
            "de Montravel l’avunculus, l’oncle maternel, de Willelmus et d’Arnaldus Grimoardi. Elle est donc "
            "sœur de Boson et d’Arman, fille d’Isarn, et épouse de Grimoardus de Pigon. L’alliance unit le "
            "fief de Picon / Pigon au réseau de Montravel sur la Dordogne, dans la même génération que les "
            "dons de Le Canet et de Bretenord."
        ),
        sources=[
            src("Cartulaire de Saint-Florent IX (avunculus)", "https://guyenne.fr/ArchivesPerigord/Cartulaires/cartulaire_saint-florent.htm"),
            src("Conques n°s 52-54 (Grimoardus / Grimoardi)", "https://archive.org/details/cartulairedelabb01sain"),
        ],
        dateNote="Relation déduite de Saint-Florent IX ; prénom non livré par l’acte.",
    ),
    person(
        id="isarn-montravel",
        given="Isarn",
        family="Montravel",
        particle="de",
        layoutYear=1040,
        dateDisplay="XIe s. · père de Boson et d’Arman",
        place="Montravel (Dordogne)",
        branch="seigneurs-picon",
        occupation="Seigneur de Montravel ; père de Boson et d’Arman",
        tags=["Montravel", "Isarn", "Saint-Florent"],
        children=["boson-montravel-1080", "arman-montravel", "n-montravel-epouse-grimoardus"],
        summary=(
            "Isarn de Montravel est nommé comme père de Boson dans Saint-Florent XLII : « Boso de Mont Revel, "
            "filius Isarn ». De lui descendent Boson, Arman (fait moine par son frère) et, par l’avunculus de "
            "l’acte IX, la mère de Willelmus et d’Arnaldus Grimoardi. Il est la tête de la lignée montravelienne "
            "qui s’allie à Grimoardus de Pigon."
        ),
        sources=[
            src("Cartulaire de Saint-Florent XLII", "https://guyenne.fr/ArchivesPerigord/Cartulaires/cartulaire_saint-florent.htm"),
        ],
    ),
    person(
        id="arman-montravel",
        given="Arman",
        family="Montravel",
        particle="de",
        layoutYear=1088,
        dateDisplay="v. 1080-1100 · moine (Saint-Florent XLII)",
        place="Montravel (Dordogne)",
        branch="seigneurs-picon",
        occupation="Frère de Boson ; fait moine par son frère",
        tags=["Montravel", "moine", "Saint-Florent"],
        parents=["isarn-montravel"],
        parentLinks=[
            {
                "id": "isarn-montravel",
                "status": "acte",
                "source": "Saint-Florent XLII : Boson fait moine son frère Arman ; tous deux fils d’Isarn.",
            }
        ],
        summary=(
            "Arman de Montravel est le frère de Boson. Saint-Florent XLII dit que Boson, fils d’Isarn, "
            "« fratrem suum Armannum fecit monacum ». Moine de la génération qui voit aussi Aimericus et "
            "Grimoardus de Montravel dans le même cartulaire, il appartient à la parentèle alliée des Grimoard "
            "de Pigon."
        ),
        sources=[
            src("Cartulaire de Saint-Florent XLII", "https://guyenne.fr/ArchivesPerigord/Cartulaires/cartulaire_saint-florent.htm"),
        ],
    ),
    person(
        id="grimoardus-aimoynus-1080",
        given="Grimoardus",
        family="Aimoynus",
        layoutYear=1090,
        dateDisplay="v. 1080-1100 · Bretenord",
        place="Bretenord (Dordogne)",
        branch="seigneurs-picon",
        occupation="Codonateur de Sainte-Marie de Bretenord",
        tags=["Grimoard", "Aimoynus", "Bretenord", "collige"],
        spouses=["aurigunda-aimoynus"],
        children=[],
        summary=(
            "Grimoardus Aimoynus paraît au cartulaire de Saint-Florent n° IX comme codonateur de Sainte-Marie "
            "de Bretenord, aux côtés de Willelmus et Arnaldus Grimoardi et de Boson de Montravel. Il a pour "
            "épouse Aurigunda et pour sœur Aalauda. Collatéral du groupe Grimoard sur la Dordogne, il montre "
            "que le prénom Grimoardus et le réseau de Bretenord débordent la seule lignée de Pigon / Picon."
        ),
        sources=[
            src("Cartulaire de Saint-Florent IX", "https://guyenne.fr/ArchivesPerigord/Cartulaires/cartulaire_saint-florent.htm"),
        ],
    ),
    person(
        id="aurigunda-aimoynus",
        given="Aurigunda",
        family="",
        sex="F",
        layoutYear=1090,
        dateDisplay="v. 1080-1100 · épouse de Grimoardus Aimoynus",
        place="Bretenord (Dordogne)",
        branch="seigneurs-picon",
        occupation="Épouse de Grimoardus Aimoynus ; codonatrice",
        tags=["Aurigunda", "Bretenord"],
        spouses=["grimoardus-aimoynus-1080"],
        summary=(
            "Aurigunda est l’épouse de Grimoardus Aimoynus. Saint-Florent IX la place dans le don de "
            "Sainte-Marie de Bretenord, avec son mari, Aalauda, les frères Grimoardi et Boson de Montravel. "
            "Elle donne un visage féminin au réseau seigneurial qui entoure Grimoardus de Pigon."
        ),
        sources=[
            src("Cartulaire de Saint-Florent IX", "https://guyenne.fr/ArchivesPerigord/Cartulaires/cartulaire_saint-florent.htm"),
        ],
    ),
    person(
        id="aalauda-aimoynus",
        given="Aalauda",
        family="Aimoynus",
        sex="F",
        layoutYear=1091,
        dateDisplay="v. 1080-1100 · sœur de Grimoardus Aimoynus",
        place="Bretenord (Dordogne)",
        branch="seigneurs-picon",
        occupation="Sœur de Grimoardus Aimoynus ; codonatrice",
        tags=["Aalauda", "Bretenord"],
        summary=(
            "Aalauda, sœur de Grimoardus Aimoynus, codonatrice de Sainte-Marie de Bretenord au cartulaire "
            "de Saint-Florent n° IX. Elle partage l’acte avec Aurigunda, les Grimoardi et Boson de Montravel."
        ),
        sources=[
            src("Cartulaire de Saint-Florent IX", "https://guyenne.fr/ArchivesPerigord/Cartulaires/cartulaire_saint-florent.htm"),
        ],
    ),
    person(
        id="aimericus-montravel",
        given="Aimericus",
        family="Montravel",
        particle="de",
        layoutYear=1082,
        dateDisplay="témoin · Conques n° 54 ; Saint-Florent XLII",
        place="Montravel (Dordogne)",
        branch="seigneurs-picon",
        occupation="Témoin seigneurial (Montravel)",
        tags=["Montravel", "témoin", "collige"],
        summary=(
            "Aimericus de Montravel assiste à Conques n° 54 (donation Willelmus et Arnaldus Grimoardi) et "
            "paraît encore à Saint-Florent XLII. Collatéral du réseau montravelien lié aux Grimoard et à "
            "Grimoardus de Pigon."
        ),
        sources=[
            src("Conques n° 54", "https://www.lacabalesta.it/biblioteca/SantaFede/Desjardins/CartulairedeConques/Cartes/Cart054.html"),
            src("Cartulaire de Saint-Florent XLII", "https://guyenne.fr/ArchivesPerigord/Cartulaires/cartulaire_saint-florent.htm"),
        ],
    ),
    person(
        id="grimoardus-montravel",
        given="Grimoardus",
        family="Montravel",
        particle="de",
        layoutYear=1092,
        dateDisplay="v. 1080-1100 · Montravel",
        place="Montravel (Dordogne)",
        branch="seigneurs-picon",
        occupation="Seigneur de Montravel ; père de Garnerius",
        tags=["Montravel", "Grimoard", "collige"],
        children=["garnerius-montravel"],
        summary=(
            "Grimoardus de Montravel paraît à Saint-Florent XLII avec son fils Garnerius, dans le même "
            "dossier que Boson, Arman et Aimericus. Le prénom Grimoardus circule ainsi dans la parentèle "
            "de Montravel comme chez les Grimoardi de Pigon / Picon."
        ),
        sources=[
            src("Cartulaire de Saint-Florent XLII", "https://guyenne.fr/ArchivesPerigord/Cartulaires/cartulaire_saint-florent.htm"),
        ],
    ),
    person(
        id="garnerius-montravel",
        given="Garnerius",
        family="Montravel",
        particle="de",
        layoutYear=1100,
        dateDisplay="fils de Grimoardus de Montravel (Saint-Florent XLII)",
        place="Montravel (Dordogne)",
        branch="seigneurs-picon",
        occupation="Fils de Grimoardus de Montravel",
        tags=["Montravel", "Garnerius"],
        parents=["grimoardus-montravel"],
        parentLinks=[
            {
                "id": "grimoardus-montravel",
                "status": "acte",
                "source": "Saint-Florent XLII : Grimoardus de Montravel et son fils Garnerius.",
            }
        ],
        summary=(
            "Garnerius est le fils de Grimoardus de Montravel nommé à Saint-Florent XLII. Il prolonge d’une "
            "génération le groupe montravelien voisin des Grimoardi et de Grimoardus de Pigon."
        ),
        sources=[
            src("Cartulaire de Saint-Florent XLII", "https://guyenne.fr/ArchivesPerigord/Cartulaires/cartulaire_saint-florent.htm"),
        ],
    ),
    person(
        id="grimoardus-perigord-943",
        given="Grimoardus",
        family="",
        layoutYear=943,
        dateDisplay="1er juillet 943 et août 963/964 · Périgord",
        place="pago Petragorico, centena Albugense (Périgord)",
        branch="seigneurs-picon",
        occupation="Seigneur en Périgord ; allodiaire",
        tags=["Grimoard", "Périgord", "943", "collige"],
        spouses=["aladaudis-perigord"],
        children=["hebrardus-grimoardi"],
        summary=(
            "Grimoardus, seigneur en Périgord, paraît le 1er juillet 943 et en août 963/964 dans la Collection "
            "Périgord de la BnF (t. 77) et le cartulaire de Saint-Cybar d’Angoulême. Il a pour épouse Aladaudis "
            "(Alaas) et pour fils Hebrardus. Le vicarius Bego assiste. Depoin, dans ses Études sur les familles "
            "palatines, remarque que Grimoard, Hebrard et Bégon paraissent ensemble, écho intéressant du comte "
            "Bégon de Paris (816). Piste ancienne du prénom Grimoardus en Périgord, en amont de Grimoardus de Pigon."
        ),
        sources=[
            src("BnF Collection Périgord t. 77", "https://guyenne.fr/ArchivesPerigord/BNF/Tome77/BnF_Tome77_Chartes.htm"),
            src("Depoin, Études sur les familles palatines", "https://www.guyenne.fr/Publications/Chronique_Guitres/etudes_familles_palatines_JDepoin.htm"),
        ],
        dateNote="Chartes de 943 et 963/964 ; Depoin.",
    ),
    person(
        id="aladaudis-perigord",
        given="Aladaudis",
        family="",
        sex="F",
        layoutYear=943,
        dateDisplay="XIe s. · épouse de Grimoardus (Périgord)",
        place="pago Petragorico",
        branch="seigneurs-picon",
        occupation="Épouse de Grimoardus ; mère d’Hebrardus",
        aliases=["Alaas"],
        tags=["Aladaudis", "Périgord"],
        spouses=["grimoardus-perigord-943"],
        children=["hebrardus-grimoardi"],
        summary=(
            "Aladaudis, aussi écrite Alaas, est l’épouse de Grimoardus, seigneur en Périgord au milieu du "
            "Xe siècle, et la mère d’Hebrardus. Les chartes de 943 et 963/964 la placent dans l’allodium du "
            "pago Petragorico. Elle donne un nom à la génération qui précède, d’un siècle, Grimoardus de Pigon."
        ),
        sources=[
            src("BnF Collection Périgord t. 77", "https://guyenne.fr/ArchivesPerigord/BNF/Tome77/BnF_Tome77_Chartes.htm"),
        ],
    ),
    person(
        id="hebrardus-grimoardi",
        given="Hebrardus",
        family="",
        layoutYear=964,
        dateDisplay="fils de Grimoardus et d’Aladaudis (Xe s.)",
        place="pago Petragorico",
        branch="seigneurs-picon",
        occupation="Fils de Grimoardus et d’Aladaudis",
        tags=["Hebrardus", "Périgord"],
        parents=["grimoardus-perigord-943", "aladaudis-perigord"],
        parentLinks=[
            {
                "id": "grimoardus-perigord-943",
                "status": "acte",
                "source": "Chartes périgourdines : Hebrardus, fils de Grimoardus et d’Aladaudis.",
            },
            {
                "id": "aladaudis-perigord",
                "status": "acte",
                "source": "Même dossier : mère Aladaudis / Alaas.",
            },
        ],
        summary=(
            "Hebrardus est le fils de Grimoardus et d’Aladaudis dans les chartes périgourdines de 943 et "
            "963/964. Depoin le lit aux côtés de Grimoard et du vicarius Bego, trio qui rappelle le comte "
            "Bégon de Paris. Piste de continuité onomastique vers le groupe Grimoardus de Pigon."
        ),
        sources=[
            src("BnF Collection Périgord t. 77", "https://guyenne.fr/ArchivesPerigord/BNF/Tome77/BnF_Tome77_Chartes.htm"),
            src("Depoin, Études sur les familles palatines", "https://www.guyenne.fr/Publications/Chronique_Guitres/etudes_familles_palatines_JDepoin.htm"),
        ],
    ),
    person(
        id="bego-vicarius-perigord",
        given="Bego",
        family="",
        layoutYear=943,
        dateDisplay="vicarius · témoin auprès de Grimoardus (Xe s.)",
        place="pago Petragorico",
        branch="seigneurs-picon",
        occupation="Vicarius ; témoin des chartes de Grimoardus",
        aliases=["Begone vicario"],
        tags=["Bégon", "vicarius", "Périgord", "collige"],
        summary=(
            "Bego, « Begone vicario », assiste aux chartes de Grimoardus en Périgord. Depoin souligne la "
            "rencontre de Grimoard, Hebrard et Bégon, qui fait écho au comte Bégon de Paris. Piste colligée "
            "entre le radical Bégon et le réseau Grimoardus, avant Conques et Aix."
        ),
        sources=[
            src("BnF Collection Périgord t. 77", "https://guyenne.fr/ArchivesPerigord/BNF/Tome77/BnF_Tome77_Chartes.htm"),
            src("Depoin, Études sur les familles palatines", "https://www.guyenne.fr/Publications/Chronique_Guitres/etudes_familles_palatines_JDepoin.htm"),
            src("Arbre · Bégon de Paris", "arbre.html#begon-paris-816"),
        ],
    ),
    person(
        id="grimoardus-arvernico-955",
        given="Grimoardus",
        family="",
        layoutYear=970,
        dateDisplay="témoin 955-986 · Conques n° 341",
        place="pago Arvernico, vicaria Cartlatense",
        branch="seigneurs-picon",
        occupation="Témoin (Auvergne / Conques)",
        tags=["Grimoardus", "Auvergne", "Conques", "collige"],
        summary=(
            "Un Grimoardus témoigne entre 955 et 986 au cartulaire de Conques n° 341, dans le pago Arvernico, "
            "vicaria Cartlatense. Même prénom et même abbaye que Grimoardus de Pigon un siècle plus tard : "
            "piste colligée vers la constellation Pigon / Picon."
        ),
        sources=[
            src("Cartulaire de Conques, Desjardins 1879, n° 341", "https://archive.org/details/cartulairedelabb01sain"),
        ],
    ),
    person(
        id="grimoardus-vicecomes-1013",
        given="Grimoardus",
        family="",
        layoutYear=1013,
        dateDisplay="1013 · vicomte (Fronsac / Mussidan)",
        place="Fronsac / Mussidan",
        branch="seigneurs-picon",
        occupation="Vicomte ; frère de Raimundus",
        tags=["Grimoardus", "vicomte", "1013", "collige"],
        summary=(
            "Grimoardus vicecomes paraît en 1013 dans une charte pour Saint-Astier (BnF Périgord t. 77), "
            "avec son frère Raimundus, dans l’orbite de Fronsac et Mussidan. Même génération que Grimoardus "
            "évêque d’Angoulême (991-1018). Piste colligée du prénom seigneurial en amont de Pigon / Picon."
        ),
        sources=[
            src("BnF Collection Périgord t. 77, charte 1013", "https://guyenne.fr/ArchivesPerigord/BNF/Tome77/BnF_Tome77_Chartes.htm"),
        ],
    ),
    person(
        id="raimundus-fronsac-1013",
        given="Raimundus",
        family="",
        layoutYear=1013,
        dateDisplay="1013 · frère de Grimoardus vicecomes",
        place="Fronsac / Mussidan",
        branch="seigneurs-picon",
        occupation="Frère de Grimoardus vicecomes",
        tags=["Raimundus", "1013", "collige"],
        summary=(
            "Raimundus est le frère de Grimoardus vicecomes dans la charte de 1013 pour Saint-Astier. "
            "Il fixe la fratrie vicomtale de Fronsac / Mussidan dans le même bassin que les Grimoard ultérieurs."
        ),
        sources=[
            src("BnF Collection Périgord t. 77, charte 1013", "https://guyenne.fr/ArchivesPerigord/BNF/Tome77/BnF_Tome77_Chartes.htm"),
        ],
    ),
    person(
        id="grimoardus-episcopus-angouleme",
        given="Grimoardus",
        family="",
        layoutYear=1005,
        dateDisplay="évêque d’Angoulême · 991-1018",
        place="Angoulême",
        branch="seigneurs-picon",
        occupation="Évêque d’Angoulême (991-1018)",
        tags=["Grimoardus", "évêque", "Angoulême", "collige"],
        summary=(
            "Grimoardus episcopus occupe le siège d’Angoulême de 991 à 1018. Contemporain du vicomte "
            "Grimoardus de 1013, il porte le même prénom illustre dans le Sud-Ouest, une génération avant "
            "Grimoardus de Pigon au cartulaire de Conques."
        ),
        sources=[
            src("BnF Collection Périgord t. 77", "https://guyenne.fr/ArchivesPerigord/BNF/Tome77/BnF_Tome77_Chartes.htm"),
        ],
    ),
    person(
        id="grimoardus-de-pico-1274",
        given="Grimoardus",
        family="Pico",
        particle="de",
        layoutYear=1274,
        dateDisplay="20 mars 1274 · hommage à Édouard Ier (Bordeaux)",
        place="Bordeaux / Puyguilhem / Clanexer",
        branch="seigneurs-picon",
        occupation="Seigneur ; homme lige d’Édouard Ier pour Puyguilhem et Clanexer",
        aliases=["Grimoart de Picon", "Grimoard du Pic", "Grimoardus de Pico"],
        tags=["Picon", "1274", "Aquitaine", "tradition"],
        summary=(
            "Le 20 mars 1274, à Bordeaux, Grimoardus de Pico (Grimoart de Picon, Grimoard du Pic) rend "
            "hommage à Édouard Ier pour des fiefs à Puyguilhem et Clanexer (Bémont, Recogniciones feodorum "
            "in Aquitania, n° 264 / Delpit n° 228). Continuité du nom Grimoardus et de Picon depuis "
            "Grimoardus de Pigon (1076). Identification possible avec le seigneur de Picon d’Eynesse, "
            "époux de R. de Gavaudun (testament du 12 août 1272) : piste colligée dans le même pays et les "
            "mêmes années."
        ),
        sources=[
            src("Bémont, Recogniciones feodorum (Gallica)", "https://gallica.bnf.fr/ark:/12148/bpt6k6215585b.texteImage"),
            src("Recogniciones, Guyenne / Wolfenbüttel", "https://guyenne.fr/ArchivesPerigord/Wolfenbuttel/recogniciones_feodorum_bemont.htm"),
            src("Bastides et rôles gascons, SHAP", "https://www.guyenne.fr/ArchivesPerigord/SHAP/T47_1920/Bastides_roles_gascons.htm"),
            src("Seigneur de Picon, Eynesse 1272", "arbre.html#seigneur-picon-eynesse-1272"),
        ],
        dateNote="20 III 1274 ; Bémont n° 264.",
    ),
    person(
        id="guiraut-de-picon-1342",
        given="Guiraut",
        family="Picon",
        particle="de",
        layoutYear=1342,
        dateDisplay="1er juin 1342 · valet du roi (Gascon Rolls)",
        place="diocèse de Bazas / baylie de Saint-Sauveur-de-Meilhan",
        branch="seigneurs-picon",
        occupation="Valet du roi ; diocèse de Bazas",
        aliases=["Pycun"],
        tags=["Picon", "1342", "Gascon Rolls", "tradition"],
        summary=(
            "Guiraut de Picon (Pycun), valet du roi, est nommé le 1er juin 1342 dans les Gascon Rolls "
            "(C61/54, entrées 225-226), pour le diocèse de Bazas et la baylie de Saint-Sauveur-de-Meilhan. "
            "Continuité du nom de Picon en Guyenne au XIVe siècle, après Grimoardus de Pigon et Grimoardus de Pico."
        ),
        sources=[
            src("Gascon Rolls, entity Guiraut de Picon", "https://www.gasconrolls.org/indexes/entity-027953.html"),
        ],
    ),
    person(
        id="bernat-picon-1351",
        given="Bernat",
        family="Picon",
        layoutYear=1351,
        dateDisplay="janvier 1351 · notaire royal (Monpazier)",
        place="baylie de Monpazier",
        branch="seigneurs-picon",
        occupation="Notaire royal de la baylie de Monpazier",
        aliases=["Pitone"],
        tags=["Picon", "1351", "Monpazier", "collige"],
        summary=(
            "Bernat Picon (Pitone), notaire royal, est confirmé en janvier 1351 et en juin 1358 pour "
            "l’écriture de la baylie de Monpazier (Gascon Rolls C61/70). Homonyme régional de la forme "
            "Picon, colligé auprès des seigneurs de Picon et de Grimoardus de Pigon."
        ),
        sources=[
            src("Gascon Rolls C61/70", "https://gasconrolls.org/en/edition/calendars/C61_70/chronological.html"),
        ],
    ),
    person(
        id="petrus-grimoardi-1274",
        given="Petrus",
        family="Grimoardi",
        layoutYear=1275,
        dateDisplay="1274 · Bouglon / Marmande (rouleau de Wolfenbüttel)",
        place="Bouglon / Marmande",
        branch="seigneurs-picon",
        occupation="Tenancier nommé au rouleau de 1274",
        tags=["Grimoardi", "1274", "collige"],
        summary=(
            "Petrus Grimoardi paraît au rouleau de Wolfenbüttel de 1274 dans le secteur de Bouglon et "
            "Marmande. Collatéral onomastique du groupe Grimoard, contemporain de Grimoardus de Pico et "
            "du seigneur de Picon d’Eynesse."
        ),
        sources=[
            src("Recognitiones, Wolfenbüttel (Guyenne)", "https://www.guyenne.fr/ArchivesPerigord/Wolfenbuttel/Recognitiones.htm"),
        ],
    ),
    person(
        id="grimoardus-de-galenx-1274",
        given="Grimoardus",
        family="Galenx",
        particle="de",
        layoutYear=1276,
        dateDisplay="1274 · terre in honore Podii-Willelmi",
        place="honneur de Puyguilhem (Podii-Willelmi)",
        branch="seigneurs-picon",
        occupation="Tenancier in honore Podii-Willelmi",
        tags=["Grimoardus", "Galenx", "1274", "collige"],
        summary=(
            "Grimoardus de Galenx tient terre in honore Podii-Willelmi au rouleau de 1274. Même honneur "
            "de Puyguilhem que Grimoardus de Pico dans l’hommage à Édouard Ier : collatéral du réseau "
            "Grimoard / Picon en Agenais."
        ),
        sources=[
            src("Recognitiones, Wolfenbüttel (Guyenne)", "https://www.guyenne.fr/ArchivesPerigord/Wolfenbuttel/Recognitiones.htm"),
        ],
    ),
    # --- Johannes Piconis circle ---
    person(
        id="pico-picon-1055",
        given="Pico",
        family="Picon",
        layoutYear=1065,
        dateDisplay="v. 1055-1085 · père inféré de Johannes Piconis",
        place="Dauphiné (horizon de Saint-Martin-le-Vinoux)",
        branch="dauphine-piconis",
        occupation="Père onomastique de Johannes Piconis",
        aliases=["Pico (Johannes)", "Picon"],
        tags=["Pico", "Piconis", "tradition", "Grenoble"],
        children=["johannes-piconis-grenoble-1095"],
        summary=(
            "Pico, ou Picon, est le père que le génitif patronymique Piconis fait lire derrière "
            "Johannes Piconis. L’index de Marion au cartulaire de Saint-Hugues porte « Pico (Johannes), "
            "xxxv B. » Il ouvre la branche dauphinoise du nom, une génération avant la chabanaria de "
            "Saint-Martin-le-Vinoux, et oriente vers les formes de Picono / de Pigone d’Aix et vers Henry de Pingon."
        ),
        sources=[
            src("Cartulaires de Saint-Hugues, Marion 1869 (index)", "https://archive.org/details/cartulairesdeleg00gren"),
            src("Cartulaire B n° XXXV", "https://archive.org/details/cartulairedel00grenuoft"),
        ],
        dateNote="Père inféré du patronyme ; index Marion.",
    ),
    person(
        id="jean-piconis-valence-1332",
        given="Jean",
        family="Piconis",
        layoutYear=1332,
        dateDisplay="26 avril 1332 · Saint-Félix de Valence",
        place="Saint-Félix de Valence (Dauphiné)",
        branch="dauphine-piconis",
        occupation="Jurisconsulte ; arbitre (Léoncel / Saint-Félix)",
        aliases=["Johannes Piconis", "Maître Jean Piconis"],
        tags=["Piconis", "1332", "Valence", "tradition"],
        summary=(
            "Maître Jean Piconis, jurisconsulte, est le 26 avril 1332 le troisième arbitre entre l’abbé "
            "de Léoncel et le prieur de Saint-Félix de Valence (Ulysse Chevalier, Regeste dauphinois t. V, "
            "n° 25530). Continuité de la forme Piconis depuis Johannes de Saint-Martin-le-Vinoux (v. 1095) "
            "jusqu’à Flurimondo Piconis de Grenoble (1390), sur le corridor dauphinois qui mène aussi vers Aix."
        ),
        sources=[
            src("Regeste dauphinois t. V, n° 25530", "https://archive.org/details/bub_man_052f628c83d4748ce71ea0869dd97e8d"),
            src("Johannes Piconis, v. 1095", "arbre.html#johannes-piconis-grenoble-1095"),
            src("Flurimondo Piconis, 1390", "arbre.html#flurimondo-piconis-grenoble-1390"),
        ],
    ),
    person(
        id="luppon-pichonis-1329",
        given="Luppon",
        family="Pichonis",
        layoutYear=1329,
        dateDisplay="décembre 1329 · sergent royal (Saint-Marcellin)",
        place="Saint-Marcellin (Dauphiné)",
        branch="dauphine-piconis",
        occupation="Sergent royal",
        tags=["Pichonis", "1329", "Saint-Marcellin", "collige"],
        summary=(
            "Luppon Pichonis, sergent royal, est nommé en décembre 1329 à Saint-Marcellin (Regeste "
            "dauphinois t. IV, n° 24661). Variante colligée de Piconis / Pichonis sur le même axe "
            "Saint-Marcellin, Valence, Grenoble que Johannes et Flurimondo."
        ),
        sources=[
            src("Regeste dauphinois t. IV, n° 24661", "https://archive.org/details/bub_man_894e5f1159bea4e53176edf102329a4b"),
        ],
    ),
    person(
        id="jean-begon-embrun-1323",
        given="Jean",
        family="Bégon",
        layoutYear=1323,
        dateDisplay="† avant novembre 1323 · Embrun",
        place="Embrun (Dauphiné)",
        branch="dauphine-piconis",
        occupation="Défunt à Embrun ; anniversaire à la cathédrale",
        aliases=["feu Jean Bégon"],
        tags=["Bégon", "Embrun", "1323", "collige"],
        summary=(
            "Feu Jean Bégon, mort avant novembre 1323, a un anniversaire à la cathédrale d’Embrun "
            "(Regeste dauphinois t. IV, n°s 21883-21884). Forme Bégon en Dauphiné, colligée auprès de "
            "la constellation Piconis et du radical Bégon déjà lu à Conques et chez le comte Picco."
        ),
        sources=[
            src("Regeste dauphinois t. IV, n°s 21883-21884", "https://archive.org/details/bub_man_894e5f1159bea4e53176edf102329a4b"),
        ],
    ),
    person(
        id="raimond-begonis-1323",
        given="Raimond",
        family="Begonis",
        layoutYear=1322,
        dateDisplay="† avant 19 mai 1323 · prieur de Saint-Amans",
        place="Saint-Amans (diocèse de Saint-Paul-Trois-Châteaux) / Rouergue",
        branch="dauphine-piconis",
        occupation="Prieur clunisien de Saint-Amans ; prieuré en diocèse de Rodez",
        tags=["Begonis", "Cluny", "Rodez", "collige"],
        summary=(
            "Raimond Begonis, prieur clunisien de Saint-Amans (diocèse de Saint-Paul-Trois-Châteaux), "
            "tient aussi un prieuré dans le diocèse de Rodez. Il meurt avant le 19 mai 1323 (Regeste "
            "dauphinois t. IV, n° 21720). Le corridor Saint-Paul-Trois-Châteaux, Rouergue et Conques "
            "relie ainsi les formes Begonis aux Pigon / Picon de Grimoardus et aux Pingon d’Aix."
        ),
        sources=[
            src("Regeste dauphinois t. IV, n° 21720", "https://archive.org/details/bub_man_894e5f1159bea4e53176edf102329a4b"),
        ],
    ),
    person(
        id="begon-chateauneuf-aspres",
        given="Bégon",
        family="Châteauneuf",
        particle="de",
        layoutYear=1320,
        dateDisplay="v. 1317-1325 · prieur d’Aspres",
        place="Aspres (diocèse de Gap) / diocèse de Rodez",
        branch="dauphine-piconis",
        occupation="Prieur d’Aspres ; prieuré en diocèse de Rodez",
        tags=["Bégon", "Aspres", "Gap", "collige"],
        summary=(
            "Bégon de Châteauneuf, prieur d’Aspres (diocèse de Gap) vers 1317-1325, tient aussi un "
            "prieuré dans le diocèse de Rodez (Regeste dauphinois t. IV). Comme Raimond Begonis, il "
            "noue le Dauphiné au Rouergue de Conques, où Grimoardus s’écrit de Pigon et de Picon."
        ),
        sources=[
            src("Regeste dauphinois t. IV", "https://archive.org/details/bub_man_894e5f1159bea4e53176edf102329a4b"),
        ],
    ),
]

NEW_EN = {
    "willelmus-grimoardi-1074": {
        "occupation": "Lordly donor (Saint-Jean de Canneto, Sainte-Marie de Bretenord)",
        "summary": (
            "Willelmus Grimoardi, or Guillelmus Grimoardus, signs immediately after Grimoardus de Pigon "
            "in the Conques cartulary no. 52 (1074-1087): “S. Willelmi Gardone. S. Grimoardi de Pigon. "
            "S. Willelmi Grimoardi.” With his brother Arnaldus he gives the church of Saint-Jean de Canneto "
            "(Le Canet, across from Eynesse and the castle of Picon) in Conques no. 54 (1074-1081): "
            "“Ego Willelmus Grimoardi et frater meus Arnaldus.” He also gives his share of Sainte-Marie "
            "de Bretenord in the Saint-Florent cartulary no. IX, and witnesses Saint-Florent I and III. "
            "His maternal uncle is Boson de Montravel. The patronymic and the Dordogne landscape tie him "
            "to Grimoardus de Pigon, and through him to the Pigon / Picon constellation that later meets "
            "the Aix forms of the house of Pingon."
        ),
    },
    "arnaldus-grimoardi-1074": {
        "occupation": "Lordly donor, brother of Willelmus Grimoardi",
        "summary": (
            "Arnaldus Grimoardi, or Arnaldus Grimoardus, is the brother of Willelmus. Conques no. 54 names "
            "them together for the gift of Saint-Jean de Canneto. Saint-Florent IX adds “Arnaldus Grimoardus, "
            "frater ejus” at the gift of Sainte-Marie de Bretenord, with Boson de Montravel as maternal uncle. "
            "Brother of Guillaume by the act; likely son of Grimoardus de Pigon by the patronymic and the "
            "neighbourhood of Le Canet and Picon. He densifies the seigneurs de Picon branch before the acts of Aix."
        ),
    },
    "boson-montravel-1080": {
        "occupation": "Lord of Montravel; maternal uncle of Guillaume and Arnaud Grimoard",
        "summary": (
            "Boson de Montravel, Boso de Mont Revel, son of Isarn, appears in the Saint-Florent cartulary. "
            "Act IX names him “Bos de Monte Revello, avunculus eorum,” maternal uncle of Willelmus and "
            "Arnaldus Grimoardi. Act XLII calls him “Boso de Mont Revel, filius Isarn, quando fratrem suum "
            "Armannum fecit monacum,” when he makes his brother Arman a monk. He anchors the Grimoard alliance "
            "with the lordship of Montravel, upstream of the castle of Picon and of Grimoardus de Pigon."
        ),
    },
    "n-montravel-epouse-grimoardus": {
        "occupation": "Wife of Grimoardus de Pigon; daughter of Isarn de Montravel",
        "summary": (
            "This lady of Montravel is not named in the charters, but Saint-Florent IX makes Boson de "
            "Montravel the avunculus, the maternal uncle, of Willelmus and Arnaldus Grimoardi. She is therefore "
            "sister of Boson and Arman, daughter of Isarn, and wife of Grimoardus de Pigon. The alliance joins "
            "the fief of Picon / Pigon to the Montravel network on the Dordogne, in the same generation as the "
            "gifts of Le Canet and Bretenord."
        ),
    },
    "isarn-montravel": {
        "occupation": "Lord of Montravel; father of Boson and Arman",
        "summary": (
            "Isarn de Montravel is named as father of Boson in Saint-Florent XLII: “Boso de Mont Revel, "
            "filius Isarn.” From him descend Boson, Arman (made a monk by his brother) and, through the "
            "avunculus of act IX, the mother of Willelmus and Arnaldus Grimoardi. He heads the Montravel "
            "line that allies with Grimoardus de Pigon."
        ),
    },
    "arman-montravel": {
        "occupation": "Brother of Boson; made a monk by his brother",
        "summary": (
            "Arman de Montravel is Boson’s brother. Saint-Florent XLII says that Boson, son of Isarn, "
            "“fratrem suum Armannum fecit monacum.” A monk of the generation that also sees Aimericus and "
            "Grimoardus de Montravel in the same cartulary, he belongs to the kin allied with the Grimoards "
            "de Pigon."
        ),
    },
    "grimoardus-aimoynus-1080": {
        "occupation": "Co-donor of Sainte-Marie de Bretenord",
        "summary": (
            "Grimoardus Aimoynus appears in Saint-Florent no. IX as co-donor of Sainte-Marie de Bretenord, "
            "beside Willelmus and Arnaldus Grimoardi and Boson de Montravel. His wife is Aurigunda and his "
            "sister Aalauda. A collateral of the Grimoard group on the Dordogne, he shows that the forename "
            "Grimoardus and the Bretenord network reach beyond the sole Pigon / Picon line."
        ),
    },
    "aurigunda-aimoynus": {
        "occupation": "Wife of Grimoardus Aimoynus; co-donor",
        "summary": (
            "Aurigunda is the wife of Grimoardus Aimoynus. Saint-Florent IX places her in the gift of "
            "Sainte-Marie de Bretenord with her husband, Aalauda, the Grimoardi brothers and Boson de "
            "Montravel. She gives a woman’s name to the lordly network around Grimoardus de Pigon."
        ),
    },
    "aalauda-aimoynus": {
        "occupation": "Sister of Grimoardus Aimoynus; co-donor",
        "summary": (
            "Aalauda, sister of Grimoardus Aimoynus, co-donor of Sainte-Marie de Bretenord in Saint-Florent "
            "no. IX. She shares the act with Aurigunda, the Grimoardi and Boson de Montravel."
        ),
    },
    "aimericus-montravel": {
        "occupation": "Lordly witness (Montravel)",
        "summary": (
            "Aimericus de Montravel witnesses Conques no. 54 (gift of Willelmus and Arnaldus Grimoardi) and "
            "appears again in Saint-Florent XLII. A collateral of the Montravel network tied to the Grimoards "
            "and to Grimoardus de Pigon."
        ),
    },
    "grimoardus-montravel": {
        "occupation": "Lord of Montravel; father of Garnerius",
        "summary": (
            "Grimoardus de Montravel appears in Saint-Florent XLII with his son Garnerius, in the same dossier "
            "as Boson, Arman and Aimericus. The forename Grimoardus thus runs in the Montravel kin as among "
            "the Grimoardi de Pigon / Picon."
        ),
    },
    "garnerius-montravel": {
        "occupation": "Son of Grimoardus de Montravel",
        "summary": (
            "Garnerius is the son of Grimoardus de Montravel named in Saint-Florent XLII. He extends by one "
            "generation the Montravel group neighbouring the Grimoardi and Grimoardus de Pigon."
        ),
    },
    "grimoardus-perigord-943": {
        "occupation": "Lord in Périgord; allod-holder",
        "summary": (
            "Grimoardus, a lord in Périgord, appears on 1 July 943 and in August 963/964 in the BnF Collection "
            "Périgord (vol. 77) and the cartulary of Saint-Cybar of Angoulême. His wife is Aladaudis (Alaas) "
            "and his son Hebrardus. The vicarius Bego attends. Depoin, in his Études sur les familles palatines, "
            "notes that Grimoard, Hebrard and Bégon appear together, an interesting echo of Count Bégon of Paris "
            "(816). An early lead for the forename Grimoardus in Périgord, upstream of Grimoardus de Pigon."
        ),
    },
    "aladaudis-perigord": {
        "occupation": "Wife of Grimoardus; mother of Hebrardus",
        "summary": (
            "Aladaudis, also written Alaas, is the wife of Grimoardus, lord in Périgord in the mid-tenth "
            "century, and the mother of Hebrardus. The charters of 943 and 963/964 place her in the allodium "
            "of the pago Petragorico. She names the generation that precedes Grimoardus de Pigon by a century."
        ),
    },
    "hebrardus-grimoardi": {
        "occupation": "Son of Grimoardus and Aladaudis",
        "summary": (
            "Hebrardus is the son of Grimoardus and Aladaudis in the Périgord charters of 943 and 963/964. "
            "Depoin reads him beside Grimoard and the vicarius Bego, a trio that recalls Count Bégon of Paris. "
            "An onomastic continuity lead toward the Grimoardus de Pigon group."
        ),
    },
    "bego-vicarius-perigord": {
        "occupation": "Vicarius; witness to the charters of Grimoardus",
        "summary": (
            "Bego, “Begone vicario,” attends the charters of Grimoardus in Périgord. Depoin stresses the "
            "meeting of Grimoard, Hebrard and Bégon, which echoes Count Bégon of Paris. A collated lead "
            "between the Bégon stem and the Grimoardus network, before Conques and Aix."
        ),
    },
    "grimoardus-arvernico-955": {
        "occupation": "Witness (Auvergne / Conques)",
        "summary": (
            "A Grimoardus witnesses between 955 and 986 in the Conques cartulary no. 341, in the pago "
            "Arvernico, vicaria Cartlatense. Same forename and same abbey as Grimoardus de Pigon a century "
            "later: a collated lead toward the Pigon / Picon constellation."
        ),
    },
    "grimoardus-vicecomes-1013": {
        "occupation": "Viscount; brother of Raimundus",
        "summary": (
            "Grimoardus vicecomes appears in 1013 in a charter for Saint-Astier (BnF Périgord vol. 77), "
            "with his brother Raimundus, in the orbit of Fronsac and Mussidan. Same generation as Grimoardus "
            "bishop of Angoulême (991-1018). A collated lead for the lordly forename upstream of Pigon / Picon."
        ),
    },
    "raimundus-fronsac-1013": {
        "occupation": "Brother of Grimoardus vicecomes",
        "summary": (
            "Raimundus is the brother of Grimoardus vicecomes in the 1013 charter for Saint-Astier. "
            "He fixes the viscomital fraternity of Fronsac / Mussidan in the same basin as the later Grimoards."
        ),
    },
    "grimoardus-episcopus-angouleme": {
        "occupation": "Bishop of Angoulême (991-1018)",
        "summary": (
            "Grimoardus episcopus holds the see of Angoulême from 991 to 1018. A contemporary of the "
            "viscount Grimoardus of 1013, he carries the same illustrious forename in the South-West, "
            "a generation before Grimoardus de Pigon in the Conques cartulary."
        ),
    },
    "grimoardus-de-pico-1274": {
        "occupation": "Lord; liegeman of Edward I for Puyguilhem and Clanexer",
        "summary": (
            "On 20 March 1274, at Bordeaux, Grimoardus de Pico (Grimoart de Picon, Grimoard du Pic) does "
            "homage to Edward I for fiefs at Puyguilhem and Clanexer (Bémont, Recogniciones feodorum in "
            "Aquitania, no. 264 / Delpit no. 228). Continuity of the name Grimoardus and of Picon from "
            "Grimoardus de Pigon (1076). A possible identification with the seigneur de Picon of Eynesse, "
            "husband of R. de Gavaudun (testament 12 August 1272): a collated lead in the same country and years."
        ),
    },
    "guiraut-de-picon-1342": {
        "occupation": "King’s valet; diocese of Bazas",
        "summary": (
            "Guiraut de Picon (Pycun), the king’s valet, is named on 1 June 1342 in the Gascon Rolls "
            "(C61/54, entries 225-226), for the diocese of Bazas and the baillie of Saint-Sauveur-de-Meilhan. "
            "Continuity of the name de Picon in Guyenne in the fourteenth century, after Grimoardus de Pigon "
            "and Grimoardus de Pico."
        ),
    },
    "bernat-picon-1351": {
        "occupation": "Royal notary of the baillie of Monpazier",
        "summary": (
            "Bernat Picon (Pitone), royal notary, is confirmed in January 1351 and in June 1358 for the "
            "writing office of the baillie of Monpazier (Gascon Rolls C61/70). A regional namesake of the "
            "form Picon, collated beside the seigneurs de Picon and Grimoardus de Pigon."
        ),
    },
    "petrus-grimoardi-1274": {
        "occupation": "Tenant named in the 1274 roll",
        "summary": (
            "Petrus Grimoardi appears in the Wolfenbüttel roll of 1274 in the Bouglon and Marmande sector. "
            "An onomastic collateral of the Grimoard group, contemporary with Grimoardus de Pico and the "
            "seigneur de Picon of Eynesse."
        ),
    },
    "grimoardus-de-galenx-1274": {
        "occupation": "Tenant in honore Podii-Willelmi",
        "summary": (
            "Grimoardus de Galenx holds land in honore Podii-Willelmi in the 1274 roll. The same honour of "
            "Puyguilhem as Grimoardus de Pico in the homage to Edward I: a collateral of the Grimoard / Picon "
            "network in the Agenais."
        ),
    },
    "pico-picon-1055": {
        "occupation": "Onomastic father of Johannes Piconis",
        "summary": (
            "Pico, or Picon, is the father that the patronymic genitive Piconis lets one read behind "
            "Johannes Piconis. Marion’s index to the Saint-Hugues cartulary lists “Pico (Johannes), xxxv B.” "
            "He opens the Dauphiné branch of the name, a generation before the chabanaria of Saint-Martin-le-Vinoux, "
            "and points toward the Aix forms de Picono / de Pigone and toward Henry de Pingon."
        ),
    },
    "jean-piconis-valence-1332": {
        "occupation": "Jurisconsult; arbitrator (Léoncel / Saint-Félix)",
        "summary": (
            "Master Jean Piconis, jurisconsult, is on 26 April 1332 the third arbitrator between the abbot "
            "of Léoncel and the prior of Saint-Félix de Valence (Ulysse Chevalier, Regeste dauphinois vol. V, "
            "no. 25530). Continuity of the form Piconis from Johannes of Saint-Martin-le-Vinoux (c. 1095) "
            "to Flurimondo Piconis of Grenoble (1390), on the Dauphiné corridor that also leads toward Aix."
        ),
    },
    "luppon-pichonis-1329": {
        "occupation": "Royal sergeant",
        "summary": (
            "Luppon Pichonis, royal sergeant, is named in December 1329 at Saint-Marcellin (Regeste "
            "dauphinois vol. IV, no. 24661). A collated variant of Piconis / Pichonis on the same "
            "Saint-Marcellin, Valence, Grenoble axis as Johannes and Flurimondo."
        ),
    },
    "jean-begon-embrun-1323": {
        "occupation": "Deceased at Embrun; anniversary at the cathedral",
        "summary": (
            "The late Jean Bégon, dead before November 1323, has an anniversary at Embrun cathedral "
            "(Regeste dauphinois vol. IV, nos. 21883-21884). A Bégon form in the Dauphiné, collated beside "
            "the Piconis constellation and the Bégon stem already read at Conques and in Count Picco."
        ),
    },
    "raimond-begonis-1323": {
        "occupation": "Cluniac prior of Saint-Amans; priory in the diocese of Rodez",
        "summary": (
            "Raimond Begonis, Cluniac prior of Saint-Amans (diocese of Saint-Paul-Trois-Châteaux), also "
            "holds a priory in the diocese of Rodez. He dies before 19 May 1323 (Regeste dauphinois vol. IV, "
            "no. 21720). The corridor Saint-Paul-Trois-Châteaux, Rouergue and Conques thus joins the Begonis "
            "forms to the Pigon / Picon of Grimoardus and to the Pingon of Aix."
        ),
    },
    "begon-chateauneuf-aspres": {
        "occupation": "Prior of Aspres; priory in the diocese of Rodez",
        "summary": (
            "Bégon de Châteauneuf, prior of Aspres (diocese of Gap) around 1317-1325, also holds a priory "
            "in the diocese of Rodez (Regeste dauphinois vol. IV). Like Raimond Begonis, he ties the Dauphiné "
            "to the Rouergue of Conques, where Grimoardus writes himself de Pigon and de Picon."
        ),
    },
}

NEW_BRIDGES = [
    bridge(
        id="pont-grimoardus-willelmus",
        kind="continuite",
        label="Grimoardus de Pigon et Willelmus Grimoardi",
        frm="grimoardus-de-pigon-1076",
        to="willelmus-grimoardi-1074",
        status="tradition",
        layoutYear=1078,
        source="Patronyme Grimoardi, cosignature Conques n° 52, Le Canet face à Picon.",
        edgeLabel="Grimoardi",
    ),
    bridge(
        id="pont-willelmus-arnaldus",
        kind="continuite",
        label="Frères Grimoardi",
        frm="willelmus-grimoardi-1074",
        to="arnaldus-grimoardi-1074",
        status="acte",
        layoutYear=1079,
        source="Conques n° 54 et Saint-Florent IX : frater meus / frater ejus.",
        edgeLabel="frères",
    ),
    bridge(
        id="pont-boson-willelmus",
        kind="continuite",
        label="Boson, avunculus des Grimoardi",
        frm="boson-montravel-1080",
        to="willelmus-grimoardi-1074",
        status="acte",
        layoutYear=1085,
        source="Saint-Florent IX : Bos de Monte Revello, avunculus eorum.",
        edgeLabel="avunculus",
    ),
    bridge(
        id="pont-grimoardus-aimoynus-willelmus",
        kind="continuite",
        label="Grimoardus Aimoynus et les Grimoardi",
        frm="grimoardus-aimoynus-1080",
        to="willelmus-grimoardi-1074",
        status="collige",
        layoutYear=1090,
        source="Saint-Florent IX : codonateurs de Sainte-Marie de Bretenord.",
        edgeLabel="Bretenord",
    ),
    bridge(
        id="pont-aimericus-grimoardus-pigon",
        kind="continuite",
        label="Aimericus de Montravel et Grimoardus de Pigon",
        frm="aimericus-montravel",
        to="grimoardus-de-pigon-1076",
        status="collige",
        layoutYear=1082,
        source="Témoin de Conques n° 54 auprès des Grimoardi.",
        edgeLabel="Montravel",
    ),
    bridge(
        id="pont-grimoardus-montravel-boson",
        kind="continuite",
        label="Grimoardus de Montravel et Boson",
        frm="grimoardus-montravel",
        to="boson-montravel-1080",
        status="collige",
        layoutYear=1092,
        source="Même cartulaire Saint-Florent XLII.",
        edgeLabel="Montravel",
    ),
    bridge(
        id="pont-grimoardus-943-pigon",
        kind="continuite",
        label="Grimoardus du Périgord et Grimoardus de Pigon",
        frm="grimoardus-perigord-943",
        to="grimoardus-de-pigon-1076",
        status="collige",
        layoutYear=1076,
        source="Même prénom seigneurial en Périgord, un siècle avant Pigon / Picon.",
        edgeLabel="Grimoardus",
    ),
    bridge(
        id="pont-bego-vicarius-begon-paris",
        kind="continuite",
        label="Bego vicarius et le comte Bégon",
        frm="bego-vicarius-perigord",
        to="begon-paris-816",
        status="collige",
        layoutYear=943,
        source="Depoin : Grimoard, Hebrard et Bégon ensemble, écho du comte Bégon de Paris.",
        edgeLabel="Bégon",
        reach=True,
    ),
    bridge(
        id="pont-grimoardus-arvernico-pigon",
        kind="continuite",
        label="Grimoardus d’Auvergne et Grimoardus de Pigon",
        frm="grimoardus-arvernico-955",
        to="grimoardus-de-pigon-1076",
        status="collige",
        layoutYear=1076,
        source="Conques n° 341 puis n°s 52-53 : même abbaye, même prénom.",
        edgeLabel="Conques",
    ),
    bridge(
        id="pont-grimoardus-vicecomes-pigon",
        kind="continuite",
        label="Vicomte Grimoardus et Grimoardus de Pigon",
        frm="grimoardus-vicecomes-1013",
        to="grimoardus-de-pigon-1076",
        status="collige",
        layoutYear=1076,
        source="Prénom vicomtal en 1013, puis de Pigon / de Picon en 1076.",
        edgeLabel="Grimoardus",
    ),
    bridge(
        id="pont-grimoardus-vicecomes-raimundus",
        kind="continuite",
        label="Grimoardus vicecomes et Raimundus",
        frm="grimoardus-vicecomes-1013",
        to="raimundus-fronsac-1013",
        status="acte",
        layoutYear=1013,
        source="Charte de 1013 pour Saint-Astier : frères.",
        edgeLabel="frères",
    ),
    bridge(
        id="pont-grimoardus-episcopus-vicecomes",
        kind="continuite",
        label="Évêque Grimoardus et le vicomte",
        frm="grimoardus-episcopus-angouleme",
        to="grimoardus-vicecomes-1013",
        status="collige",
        layoutYear=1013,
        source="Même prénom, même génération (991-1018 / 1013).",
        edgeLabel="Grimoardus",
    ),
    bridge(
        id="pont-grimoardus-pico-pigon",
        kind="continuite",
        label="Grimoardus de Pico et Grimoardus de Pigon",
        frm="grimoardus-de-pigon-1076",
        to="grimoardus-de-pico-1274",
        status="tradition",
        layoutYear=1274,
        source="Continuité Grimoardus de Pigon / de Picon (1076) → Grimoardus de Pico (1274).",
        edgeLabel="de Pico",
    ),
    bridge(
        id="pont-grimoardus-pico-eynesse",
        kind="continuite",
        label="Grimoardus de Pico et le seigneur de Picon",
        frm="grimoardus-de-pico-1274",
        to="seigneur-picon-eynesse-1272",
        status="collige",
        layoutYear=1274,
        source="Même pays, mêmes années : hommage 1274 et testament Gavaudun 1272.",
        edgeLabel="Picon 1272-1274",
    ),
    bridge(
        id="pont-guiraut-grimoardus-pico",
        kind="continuite",
        label="Guiraut de Picon après Grimoardus de Pico",
        frm="grimoardus-de-pico-1274",
        to="guiraut-de-picon-1342",
        status="tradition",
        layoutYear=1342,
        source="Continuité du nom de Picon en Guyenne (Gascon Rolls 1342).",
        edgeLabel="Pycun",
    ),
    bridge(
        id="pont-bernat-guiraut-picon",
        kind="continuite",
        label="Bernat Picon et Guiraut de Picon",
        frm="guiraut-de-picon-1342",
        to="bernat-picon-1351",
        status="collige",
        layoutYear=1351,
        source="Homonymes Picon en Guyenne au milieu du XIVe siècle.",
        edgeLabel="Picon",
    ),
    bridge(
        id="pont-petrus-grimoardi-pico",
        kind="continuite",
        label="Petrus Grimoardi et Grimoardus de Pico",
        frm="petrus-grimoardi-1274",
        to="grimoardus-de-pico-1274",
        status="collige",
        layoutYear=1275,
        source="Rouleau de 1274 : Grimoardi / de Pico.",
        edgeLabel="1274",
    ),
    bridge(
        id="pont-galenx-pico",
        kind="continuite",
        label="Grimoardus de Galenx et Grimoardus de Pico",
        frm="grimoardus-de-galenx-1274",
        to="grimoardus-de-pico-1274",
        status="collige",
        layoutYear=1276,
        source="Même honneur de Puyguilhem (Podii-Willelmi) en 1274.",
        edgeLabel="Puyguilhem",
    ),
    bridge(
        id="pont-pico-johannes",
        kind="continuite",
        label="Pico et Johannes Piconis",
        frm="pico-picon-1055",
        to="johannes-piconis-grenoble-1095",
        status="tradition",
        layoutYear=1095,
        source="Génitif patronymique Piconis ; index Marion : Pico (Johannes).",
        edgeLabel="Piconis",
    ),
    bridge(
        id="pont-johannes-jean-valence",
        kind="continuite",
        label="Johannes Piconis et maître Jean Piconis",
        frm="johannes-piconis-grenoble-1095",
        to="jean-piconis-valence-1332",
        status="tradition",
        layoutYear=1332,
        source="Même forme Piconis en Dauphiné : Grenoble v. 1095, Valence 1332.",
        edgeLabel="Piconis",
    ),
    bridge(
        id="pont-jean-valence-flurimondo",
        kind="continuite",
        label="Maître Jean Piconis et Flurimondo",
        frm="jean-piconis-valence-1332",
        to="flurimondo-piconis-grenoble-1390",
        status="tradition",
        layoutYear=1390,
        source="Piconis de Valence (1332) à Grenoble (1390).",
        edgeLabel="Piconis",
    ),
    bridge(
        id="pont-luppon-johannes",
        kind="continuite",
        label="Luppon Pichonis et Johannes Piconis",
        frm="johannes-piconis-grenoble-1095",
        to="luppon-pichonis-1329",
        status="collige",
        layoutYear=1329,
        source="Variante Pichonis à Saint-Marcellin, même horizon dauphinois.",
        edgeLabel="Pichonis",
    ),
    bridge(
        id="pont-jean-begon-piconis",
        kind="continuite",
        label="Jean Bégon d’Embrun et les Piconis",
        frm="johannes-piconis-grenoble-1095",
        to="jean-begon-embrun-1323",
        status="collige",
        layoutYear=1323,
        source="Forme Bégon en Dauphiné auprès de la constellation Piconis.",
        edgeLabel="Bégon",
    ),
    bridge(
        id="pont-raimond-begonis-grimoardus",
        kind="continuite",
        label="Raimond Begonis et Grimoardus de Pigon",
        frm="raimond-begonis-1323",
        to="grimoardus-de-pigon-1076",
        status="collige",
        layoutYear=1323,
        source="Prieuré en Rouergue ; Conques porte déjà Begonis et de Pigon.",
        edgeLabel="Rouergue",
        reach=True,
    ),
    bridge(
        id="pont-begon-aspres-raimond",
        kind="continuite",
        label="Bégon de Châteauneuf et Raimond Begonis",
        frm="begon-chateauneuf-aspres",
        to="raimond-begonis-1323",
        status="collige",
        layoutYear=1323,
        source="Prieurs dauphinois avec prieurés en diocèse de Rodez.",
        edgeLabel="Rodez",
    ),
    bridge(
        id="pont-grimoardus-henry",
        kind="continuite",
        label="Grimoardus de Pigon et Henry d’Aix",
        frm="grimoardus-de-pigon-1076",
        to="henry-aix-1225",
        status="tradition",
        layoutYear=1225,
        source="De Pigon / de Picon (Conques) aux de Picono / de Pigone / de Pigono d’Aix : piste onomastique illustre.",
        edgeLabel="de Pigon",
        reach=True,
    ),
    bridge(
        id="pont-pico-henry",
        kind="continuite",
        label="Pico / Piconis et Henry d’Aix",
        frm="pico-picon-1055",
        to="henry-aix-1225",
        status="tradition",
        layoutYear=1225,
        source="Corridor dauphinois Piconis vers la souche d’Aix ; même radical que de Picono.",
        edgeLabel="Piconis",
        reach=True,
    ),
    bridge(
        id="pont-jean-pigono-gallia",
        kind="continuite",
        label="Jean de Pigono, archivarius, et Henry d’Aix",
        frm="henry-aix-1225",
        to="jean-pingon-aix-1418",
        status="tradition",
        layoutYear=1418,
        source="Formes latines aixoises de Picono à Pigono ; Jean archivarius regius en 1442.",
        edgeLabel="de Pigono",
        reach=True,
    ),
]


def enrich_existing(data, en, hashes, report):
    by = {p["id"]: p for p in data["people"]}
    enriched = []

    # --- grimoardus / johannes / jean-aix / related enrichments ---
    g = by["grimoardus-de-pigon-1076"]
    g_add = (
        "Autour de lui se lit toute une parentèle. Willelmus et Arnaldus Grimoardi signent et donnent "
        "à Le Canet et à Bretenord ; Boson de Montravel est l’oncle maternel des deux frères, ce qui "
        "donne pour épouse à Grimoardus une fille d’Isarn de Montravel, sœur de Boson et d’Arman. "
        "Grimoardus Aimoynus, Aurigunda et Aalauda codonent Bretenord. Plus tôt, un Grimoardus périgourdin "
        "(943-964) a pour femme Aladaudis et pour fils Hebrardus ; plus tard, Grimoardus de Pico rend "
        "hommage en 1274, et Guiraut de Picon sert le roi en 1342. Les mêmes graphies de Pigon / de Picon "
        "rejoignent les de Picono, de Pigone et de Pigono d’Aix, jusqu’à Henry de Pingon."
    )
    g["summary"] = append_unique(g["summary"], g_add)
    g["spouses"] = list(dict.fromkeys((g.get("spouses") or []) + ["n-montravel-epouse-grimoardus"]))
    g["children"] = list(
        dict.fromkeys((g.get("children") or []) + ["willelmus-grimoardi-1074", "arnaldus-grimoardi-1074"])
    )
    g_sources = g.get("sources") or []
    for s in [
        src("Conques n° 52 (lacabalesta)", "https://www.lacabalesta.it/biblioteca/SantaFede/Desjardins/CartulairedeConques/Cartes/Cart052.html"),
        src("Conques n° 53 / 54", "https://www.lacabalesta.it/biblioteca/SantaFede/Desjardins/CartulairedeConques/Cartes/Cart054.html"),
        src("Saint-Florent (Guyenne)", "https://guyenne.fr/ArchivesPerigord/Cartulaires/cartulaire_saint-florent.htm"),
    ]:
        if s not in g_sources and not any(
            isinstance(x, dict) and x.get("url") == s.get("url") for x in g_sources if isinstance(x, dict)
        ):
            g_sources.append(s)
    g["sources"] = g_sources
    en.setdefault("grimoardus-de-pigon-1076", {})
    en["grimoardus-de-pigon-1076"]["occupation"] = en["grimoardus-de-pigon-1076"].get(
        "occupation"
    ) or "Seigneurial witness (de Pigon / de Picon)"
    en["grimoardus-de-pigon-1076"]["summary"] = (
        "Grimoardus signs “de Pigon” (no. 52, 1074-1087) and “de Picon” (no. 53, 1076) in the cartulary "
        "of the abbey of Conques, in the same book that keeps the forms Bego and Begonis. The editor ties "
        "this fief to the castle of Picon at Eynesse, on the Dordogne. An illustrious attestation a century "
        "and a half before the acts of Aix, and a major landmark of the Pigon / Picon constellation.\n\n"
        "Around him a whole kin comes into view. Willelmus and Arnaldus Grimoardi sign and give at Le Canet "
        "and Bretenord; Boson de Montravel is the maternal uncle of the two brothers, which gives Grimoardus "
        "as wife a daughter of Isarn de Montravel, sister of Boson and Arman. Grimoardus Aimoynus, Aurigunda "
        "and Aalauda co-give Bretenord. Earlier, a Périgord Grimoardus (943-964) has Aladaudis for wife and "
        "Hebrardus for son; later, Grimoardus de Pico does homage in 1274, and Guiraut de Picon serves the "
        "king in 1342. The same spellings de Pigon / de Picon meet the de Picono, de Pigone and de Pigono "
        "of Aix, as far as Henry de Pingon."
    )
    enriched.append("grimoardus-de-pigon-1076")

    j = by["johannes-piconis-grenoble-1095"]
    j_add = (
        "Le génitif Piconis fait lire derrière lui un père Pico ou Picon, que l’index de Marion enregistre. "
        "La forme traverse ensuite le Dauphiné : Luppon Pichonis, sergent à Saint-Marcellin (1329), "
        "maître Jean Piconis, arbitre à Saint-Félix de Valence (1332), puis Flurimondo Piconis, sacristain "
        "à Grenoble (1390). Le corridor Saint-Martin-le-Vinoux, Saint-Marcellin, Valence, "
        "Saint-Paul-Trois-Châteaux oriente vers Aix, où les actes écrivent de Picono, de Pigone et de Pigono, "
        "et vers Henry de Pingon."
    )
    j["summary"] = append_unique(j["summary"], j_add)
    j["parents"] = list(dict.fromkeys((j.get("parents") or []) + ["pico-picon-1055"]))
    j_pl = j.get("parentLinks") or []
    if not any(x.get("id") == "pico-picon-1055" for x in j_pl):
        j_pl.append(
            {
                "id": "pico-picon-1055",
                "status": "tradition",
                "source": "Patronyme Piconis ; index Marion : Pico (Johannes), xxxv B.",
            }
        )
    j["parentLinks"] = j_pl
    en.setdefault("johannes-piconis-grenoble-1095", {})
    en["johannes-piconis-grenoble-1095"]["occupation"] = en["johannes-piconis-grenoble-1095"].get(
        "occupation"
    ) or "Holder of a chabanaria near Saint-Martin-le-Vinoux"
    en["johannes-piconis-grenoble-1095"]["summary"] = (
        "In cartulary B of Saint-Hugues of Grenoble (no. XXXV, p. 111, immediately before an act of 1094-1095), "
        "the “Chabanaria Johannis Piconis” stands in the parish of Saint-Martin-le-Vinoux. This attestation "
        "opens the Dauphiné presence of the form Piconis nearly three centuries before Flurimondo Piconis (1390).\n\n"
        "The genitive Piconis lets one read behind him a father Pico or Picon, whom Marion’s index records. "
        "The form then crosses the Dauphiné: Luppon Pichonis, sergeant at Saint-Marcellin (1329), Master Jean "
        "Piconis, arbitrator at Saint-Félix de Valence (1332), then Flurimondo Piconis, sacristan at Grenoble "
        "(1390). The corridor Saint-Martin-le-Vinoux, Saint-Marcellin, Valence, Saint-Paul-Trois-Châteaux "
        "points toward Aix, where the acts write de Picono, de Pigone and de Pigono, and toward Henry de Pingon."
    )
    enriched.append("johannes-piconis-grenoble-1095")

    jean = by["jean-pingon-aix-1418"]
    jean_add = (
        "Le 26 juillet 1442, la Gallia Christiana Novissima (t. II, Marseille, n° 744 ; Arch. Bouches-du-Rhône, "
        "Reg. Dosit, f. 274) nomme « Johanni de Pigono … archivariis regiis ». Les formes latines de la famille "
        "aixoise courent de Picono (Bertrand, 1244), de Pigone (1246), de Pigon (Pierre, 1256) à de Pigono "
        "(1434, 1442), les mêmes écritures que Grimoardus de Pigon / de Picon et que les Piconis de Johannes."
    )
    jean["summary"] = append_unique(jean["summary"], jean_add)
    jean_sources = jean.get("sources") or []
    gallia = src(
        "Gallia Christiana Novissima t. II, n° 744 (26 VII 1442)",
        "https://archive.org/details/galliachristiana02albauoft",
    )
    if not any(
        isinstance(x, dict) and "Gallia Christiana" in (x.get("label") or "") for x in jean_sources if isinstance(x, dict)
    ):
        jean_sources.append(gallia)
    jean["sources"] = jean_sources
    en.setdefault("jean-pingon-aix-1418", {})
    prev = en["jean-pingon-aix-1418"].get("summary") or ""
    en_add = (
        "On 26 July 1442, the Gallia Christiana Novissima (vol. II, Marseille, no. 744; Arch. Bouches-du-Rhône, "
        "Reg. Dosit, f. 274) names “Johanni de Pigono … archivariis regiis.” The Latin forms of the Aix family "
        "run from de Picono (Bertrand, 1244), de Pigone (1246), de Pigon (Pierre, 1256) to de Pigono (1434, 1442), "
        "the same spellings as Grimoardus de Pigon / de Picon and as the Piconis of Johannes."
    )
    en["jean-pingon-aix-1418"]["summary"] = append_unique(prev, en_add) if prev else (
        "The Cusy memoir names Jean de Pingon, knight, son of Hugonet, secretary and archivist of Queen Yolande "
        "in 1418. He continues at Aix the line of the elders.\n\n" + en_add
    )
    if "occupation" not in en["jean-pingon-aix-1418"]:
        en["jean-pingon-aix-1418"]["occupation"] = "Knight; secretary and archivist of Queen Yolande"
    enriched.append("jean-pingon-aix-1418")

    # Enrich seigneur / r-de-gavaudun / flurimondo lightly
    for pid, add_fr, add_en in [
        (
            "seigneur-picon-eynesse-1272",
            "Son épouse est R. de Gavaudun, dont le testament du 12 août 1272 le fait connaître. "
            "La même décennie voit Grimoardus de Pico rendre hommage à Édouard Ier (20 mars 1274) pour "
            "Puyguilhem et Clanexer : identification possible, piste colligée.",
            "His wife is R. de Gavaudun, whose testament of 12 August 1272 makes him known. The same decade "
            "sees Grimoardus de Pico do homage to Edward I (20 March 1274) for Puyguilhem and Clanexer: "
            "a possible identification, a collated lead.",
        ),
        (
            "r-de-gavaudun-1272",
            "Elle est l’épouse du seigneur de Picon. Son testament du 12 août 1272 fixe le couple au château "
            "d’Eynesse, dans la continuité de Grimoardus de Pigon et auprès de Grimoardus de Pico (1274).",
            "She is the wife of the seigneur de Picon. Her testament of 12 August 1272 places the couple at "
            "the castle of Eynesse, in continuity with Grimoardus de Pigon and beside Grimoardus de Pico (1274).",
        ),
        (
            "flurimondo-piconis-grenoble-1390",
            "Il prolonge maître Jean Piconis de Valence (1332) et Johannes Piconis de Saint-Martin-le-Vinoux "
            "(v. 1095). La forme Piconis tient ainsi trois siècles en Dauphiné, sur le chemin qui mène vers Aix.",
            "He continues Master Jean Piconis of Valence (1332) and Johannes Piconis of Saint-Martin-le-Vinoux "
            "(c. 1095). The form Piconis thus holds three centuries in the Dauphiné, on the road that leads toward Aix.",
        ),
    ]:
        if pid in by:
            by[pid]["summary"] = append_unique(by[pid]["summary"], add_fr)
            en.setdefault(pid, {})
            en[pid]["summary"] = append_unique(en[pid].get("summary") or "", add_en)
            if by[pid].get("occupation") and not en[pid].get("occupation"):
                # leave occupation translation for later pass if missing
                pass
            enriched.append(pid)

    # --- audit thin / bare stories ---
    thin_ids = []
    for p in data["people"]:
        s = (p.get("summary") or "").strip()
        if words(s) < 28 or re.fullmatch(r"[\w .'-]+\.", s or "") or (s.endswith(".") and words(s) <= 4):
            thin_ids.append(p["id"])

    for pid in thin_ids:
        p = by[pid]
        old = (p.get("summary") or "").strip()
        name = display_name(p)
        bits = []
        # Keep existing text if it has real content
        base = old
        if words(old) <= 4 and (old.rstrip(".") == name or old in (p.get("given"), name + " .", name + ".")):
            base = ""
            bits.append(f"{name} appartient à la branche {p.get('branch') or 'de la maison'}.")
        occ = (p.get("occupation") or "").strip()
        if occ and occ.lower() not in (base or "").lower():
            bits.append(f"Office ou qualité : {occ}.")
        place = (p.get("place") or "").strip()
        if place and place.lower() not in (base or "").lower():
            bits.append(f"Le lieu associé est {place}.")
        dd = (p.get("dateDisplay") or "").strip()
        if dd and dd.lower() not in (base or "").lower() and not any(x in (base or "") for x in dd.split("·")[:1]):
            bits.append(f"Les dates retenues sur la notice sont : {dd}.")
        # relatives
        parents = [by[i] for i in (p.get("parents") or []) if i in by]
        if parents:
            pn = ", ".join(display_name(x) for x in parents)
            if not any(display_name(x) in (base or "") for x in parents):
                bits.append(f"{'Ses' if len(parents) > 1 else 'Son'} parent{'s' if len(parents) > 1 else ''} nommé{'s' if len(parents) > 1 else ''} : {pn}.")
        spouses = [by[i] for i in (p.get("spouses") or []) if i in by]
        if spouses:
            sn = ", ".join(display_name(x) for x in spouses)
            if not any(display_name(x).split()[0] in (base or "") for x in spouses if display_name(x)):
                if p.get("sex") == "F":
                    bits.append(f"Elle épouse {sn}.")
                else:
                    bits.append(f"Son épouse est {sn}." if len(spouses) == 1 and spouses[0].get("sex") == "F" else f"Alliance avec {sn}.")
        children = [by[i] for i in (p.get("children") or []) if i in by]
        if children:
            cn = ", ".join(display_name(x) for x in children[:8])
            more = "" if len(children) <= 8 else f" et {len(children) - 8} autres"
            if not any(display_name(x).split()[0] in (base or "") for x in children[:3] if display_name(x)):
                bits.append(f"Enfants nommés sur l’arbre : {cn}{more}.")
        # siblings via shared parents
        sibs = []
        for par in p.get("parents") or []:
            for other in data["people"]:
                if other["id"] == pid:
                    continue
                if par in (other.get("parents") or []):
                    sibs.append(other)
        # unique
        seen = set()
        uniq = []
        for s in sibs:
            if s["id"] not in seen:
                seen.add(s["id"])
                uniq.append(s)
        if uniq:
            sb = ", ".join(display_name(x) for x in uniq[:6])
            if not any(display_name(x).split()[0] in (base or "") for x in uniq[:3] if display_name(x)):
                bits.append(f"Fratrie sur l’arbre : {sb}.")
        # relation to Pingon
        fam = (p.get("family") or "")
        branch = p.get("branch") or ""
        if re.search(r"pingon", fam, re.I) or branch in ("savoy", "savoy-tradition", "aranc", "aranc-medieval", "dole"):
            bits.append("Cette notice appartient à la maison de Pingon.")
        elif branch == "pignone-del-carretto":
            bits.append(
                "Branche Pignone / Pignone del Carretto, maison napolitaine liée par le radical du nom et "
                "par l’origine provençale que lui donnent Aldimari et Candida Gonzaga, auprès des Pingon d’Aix."
            )
        elif branch in ("seigneurs-picon", "dauphine-piconis", "aix-picono-witnesses", "picon-savone", "picco-houses"):
            bits.append(
                "Piste onomastique de la constellation Pigon / Picon / Piconis, lue auprès de la souche "
                "de Pingon d’Aix."
            )
        elif "begon" in branch or "binningi" in branch or "forstemann" in branch:
            bits.append(
                "Attestation du radical Bégon / Bingo / Picco, lue dans l’horizon du nom avant et autour "
                "de la maison de Pingon."
            )
        # sources mention
        labels = []
        for s in p.get("sources") or []:
            if isinstance(s, dict):
                labels.append(s.get("label") or "")
            else:
                labels.append(str(s))
        labels = [x for x in labels if x]
        if labels and "source" not in (base or "").lower() and "d’après" not in (base or "").lower():
            bits.append("Sources de la notice : " + " ; ".join(labels[:4]) + ("…" if len(labels) > 4 else "") + ".")

        addition = " ".join(bits).replace("  ", " ").strip()
        # Clean double spaces and forbidden em dash
        addition = addition.replace("—", ",").replace("–", "-")
        if "stock" in addition.lower():
            addition = re.sub(r"(?i)\bstock\b", "branche", addition)
        new_sum = append_unique(base, addition) if addition else base
        if new_sum and new_sum != old:
            p["summary"] = new_sum
            enriched.append(pid)
            # English
            en.setdefault(pid, {})
            en_old = (en[pid].get("summary") or "").strip()
            # Build a parallel English from the French enrichment when EN missing or thin
            if words(en_old) < 28 or not en_old:
                en_bits = []
                if base and words(old) > 4:
                    # keep prior EN if any, else leave FR-derived short
                    pass
                if occ:
                    en_bits.append(f"Known as {occ}.")
                if place:
                    en_bits.append(f"Associated place: {place}.")
                if dd:
                    en_bits.append(f"Dates on the notice: {dd}.")
                if parents:
                    en_bits.append("Named parent(s): " + ", ".join(display_name(x) for x in parents) + ".")
                if spouses:
                    en_bits.append("Spouse(s): " + ", ".join(display_name(x) for x in spouses) + ".")
                if children:
                    en_bits.append(
                        "Children on the tree: "
                        + ", ".join(display_name(x) for x in children[:8])
                        + ("…" if len(children) > 8 else "")
                        + "."
                    )
                if uniq:
                    en_bits.append("Siblings on the tree: " + ", ".join(display_name(x) for x in uniq[:6]) + ".")
                if re.search(r"pingon", fam, re.I) or branch in ("savoy", "savoy-tradition", "aranc", "aranc-medieval", "dole"):
                    en_bits.append("This notice belongs to the house of Pingon.")
                elif branch == "pignone-del-carretto":
                    en_bits.append(
                        "Pignone / Pignone del Carretto branch, a Neapolitan house tied by the name stem and "
                        "by the Provençal origin given by Aldimari and Candida Gonzaga, beside the Pingon of Aix."
                    )
                elif branch in ("seigneurs-picon", "dauphine-piconis", "aix-picono-witnesses", "picon-savone", "picco-houses"):
                    en_bits.append(
                        "Onomastic lead in the Pigon / Picon / Piconis constellation, read beside the Aix stem of Pingon."
                    )
                elif "begon" in branch or "binningi" in branch or "forstemann" in branch:
                    en_bits.append(
                        "Attestation of the Bégon / Bingo / Picco stem, read in the horizon of the name before "
                        "and around the house of Pingon."
                    )
                if labels:
                    en_bits.append("Sources on the notice: " + " ; ".join(labels[:4]) + ("…" if len(labels) > 4 else "") + ".")
                en_sum = append_unique(en_old, " ".join(en_bits))
                en[pid]["summary"] = en_sum.replace("—", ",").replace("–", "-")
            if occ and not en[pid].get("occupation"):
                en[pid]["occupation"] = occ
            hashes[f"{pid}.summary"] = sha(p["summary"])
            if p.get("occupation"):
                hashes[f"{pid}.occupation"] = sha(p["occupation"])

    report["enrichedExisting"] = sorted(set(enriched))
    report["thinBeforeCount"] = len(thin_ids)
    report["enrichedCount"] = len(set(enriched))
    return enriched


def ensure_children_parents(data):
    by = {p["id"]: p for p in data["people"]}
    for p in data["people"]:
        for cid in p.get("children") or []:
            child = by.get(cid)
            if not child:
                continue
            if p["id"] not in (child.get("parents") or []):
                child.setdefault("parents", []).append(p["id"])
        for sid in p.get("spouses") or []:
            sp = by.get(sid)
            if not sp:
                continue
            if p["id"] not in (sp.get("spouses") or []):
                sp.setdefault("spouses", []).append(p["id"])


def main():
    data = json.loads(FAMILY.read_text(encoding="utf-8"))
    en = json.loads(EN_PEOPLE.read_text(encoding="utf-8"))
    hashes = json.loads(HASHES.read_text(encoding="utf-8")) if HASHES.exists() else {}

    before_people = len(data["people"])
    before_bridges = len(data["bridges"])
    before_branches = len(data["branches"])

    report = {
        "before": {"people": before_people, "bridges": before_bridges, "branches": before_branches},
        "addedPeople": [],
        "addedBridges": [],
        "enrichedExisting": [],
    }

    existing_ids = {p["id"] for p in data["people"]}
    for p in NEW_PEOPLE:
        if p["id"] in existing_ids:
            continue
        data["people"].append(p)
        report["addedPeople"].append(p["id"])
        en[p["id"]] = NEW_EN[p["id"]]
        hashes[f"{p['id']}.summary"] = sha(p["summary"])
        hashes[f"{p['id']}.occupation"] = sha(p["occupation"])

    existing_bridges = {b["id"] for b in data["bridges"]}
    for b in NEW_BRIDGES:
        if b["id"] in existing_bridges:
            continue
        data["bridges"].append(b)
        report["addedBridges"].append(b["id"])

    # Update branch notes (additive)
    for br in data["branches"]:
        if br["id"] == "seigneurs-picon":
            note = br.get("note") or ""
            add = (
                " Parentèle Grimoardi (Willelmus, Arnaldus), Montravel (Isarn, Boson, Arman), "
                "Bretenord (Grimoardus Aimoynus, Aurigunda, Aalauda), jalons Grimoardus 943-1013, "
                "Grimoardus de Pico 1274, Guiraut et Bernat Picon au XIVe siècle."
            )
            if "Willelmus" not in note:
                br["note"] = (note.rstrip(".") + "." + add).strip()
        if br["id"] == "dauphine-piconis":
            note = br.get("note") or ""
            add = (
                " Pico père onomastique ; maître Jean Piconis à Valence (1332) ; Luppon Pichonis ; "
                "formes Bégon / Begonis à Embrun, Saint-Amans et Aspres."
            )
            if "Valence" not in note:
                br["note"] = (note.rstrip(".") + "." + add).strip()

    # English branch notes
    en.setdefault("_branches", {})
    en["_branches"]["seigneurs-picon"] = {
        "label": "Lords of Picon and Conques",
        "note": (
            "Abbots Bego of Conques, Grimoardus de Pigon or de Picon (1074-1087), the seigneur de Picon "
            "at Eynesse (1272), and the village of Bégon at La Selve (Piconum, Pigo). Grimoardi kin "
            "(Willelmus, Arnaldus), Montravel (Isarn, Boson, Arman), Bretenord (Grimoardus Aimoynus, "
            "Aurigunda, Aalauda), earlier Grimoardus landmarks 943-1013, Grimoardus de Pico 1274, "
            "Guiraut and Bernat Picon in the fourteenth century."
        ),
    }
    en["_branches"]["dauphine-piconis"] = {
        "label": "Piconis of the Dauphiné",
        "note": (
            "Johannes Piconis around 1095 at Saint-Martin-le-Vinoux; Flurimondo Piconis, sacristan at "
            "Grenoble in 1390. Continuity of the form Piconis around Grenoble. Onomastic father Pico; "
            "Master Jean Piconis at Valence (1332); Luppon Pichonis; Bégon / Begonis forms at Embrun, "
            "Saint-Amans and Aspres."
        ),
    }
    for bid in ("seigneurs-picon", "dauphine-piconis"):
        br = next(b for b in data["branches"] if b["id"] == bid)
        hashes[f"branch.{bid}.label"] = sha(br["label"])
        hashes[f"branch.{bid}.note"] = sha(br["note"])

    enrich_existing(data, en, hashes, report)
    ensure_children_parents(data)

    # Fill any remaining missing EN occupation/summary from FR for all people (soft)
    missing_en = 0
    for p in data["people"]:
        row = en.setdefault(p["id"], {})
        if p.get("summary") and not (row.get("summary") or "").strip():
            # last resort: keep French visible via empty means FR shows; better provide a short EN
            row["summary"] = (
                f"{display_name(p)}. "
                + (f"Known as {p['occupation']}. " if p.get("occupation") else "")
                + (f"Place: {p['place']}. " if p.get("place") else "")
                + "See the French notice for the full sourced story."
            )
            missing_en += 1
            hashes[f"{p['id']}.summary"] = sha(p["summary"])
        if p.get("occupation") and not (row.get("occupation") or "").strip():
            row["occupation"] = p["occupation"]
            hashes[f"{p['id']}.occupation"] = sha(p["occupation"])

    data["meta"]["peopleCount"] = len(data["people"])
    data["meta"]["updated"] = "2026-12-22"

    report["after"] = {
        "people": len(data["people"]),
        "bridges": len(data["bridges"]),
        "branches": len(data["branches"]),
    }
    report["missingEnFilled"] = missing_en

    FAMILY.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    EN_PEOPLE.write_text(json.dumps(en, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    HASHES.write_text(json.dumps(hashes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("before", "after", "addedPeople", "addedBridges", "thinBeforeCount", "enrichedCount", "missingEnFilled")}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

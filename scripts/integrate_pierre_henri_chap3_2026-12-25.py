#!/usr/bin/env python3
"""Integrate Pierre-Henri de Pingon, tapuscrit inédit, chap. III (pp. 175–[248]).

Adds the newly documented people, reconciles the five date questions with
traces, and enriches existing notices. Parent links drawn from the monograph
alone stay dotted (tradition / collige).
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

SRC = "Pierre-Henri de Pingon, tapuscrit inédit, chap. III"


def sha(s: str) -> str:
    s = s.replace("&amp;", "&").replace("&nbsp;", " ")
    out, buf = [], []
    for ch in s.replace("\r\n", "\n").replace("\r", "\n"):
        if ch.isspace():
            buf.append(" ")
        else:
            if buf:
                out.append(" ")
                buf = []
            out.append(ch)
    text = "".join(out).strip()
    while "> <" in text:
        text = text.replace("> <", "><")
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def cite(page: str) -> str:
    return f"{SRC}, p. {page}"


def P(**kwargs):
    rec = {
        "birth": kwargs.pop("birth", ""),
        "death": kwargs.pop("death", ""),
        "parents": kwargs.pop("parents", []),
        "spouses": kwargs.pop("spouses", []),
        "children": kwargs.pop("children", []),
        "parentLinks": kwargs.pop("parentLinks", []),
        "tags": kwargs.pop("tags", []),
        "sources": kwargs.pop("sources", []),
        "arms": kwargs.pop("arms", ["pingon-pleines"]),
    }
    rec.update(kwargs)
    return rec


def link(pid, status, source):
    return {"id": pid, "status": status, "source": source}


def by_id(data):
    return {p["id"]: p for p in data["people"]}


def add_child(person, cid):
    kids = person.setdefault("children", [])
    if cid not in kids:
        kids.append(cid)


def add_source(person, src):
    srcs = person.setdefault("sources", [])
    if src not in srcs:
        srcs.append(src)


def append_summary(person, extra):
    text = (person.get("summary") or "").rstrip()
    if extra.strip() and extra.strip() not in text:
        person["summary"] = (text + "\n\n" + extra.strip()).strip()


NEW = []


def add(rec):
    NEW.append(rec)


# --- Cusy ---
add(P(
    id="charles-auguste-de-sales",
    given="Charles-Auguste",
    family="de Sales",
    particle="",
    birth="1606-01-01",
    death="1660-02-06",
    place="Annecy",
    sex="M",
    branch="savoy",
    occupation="Prévôt de Genève ; prince-évêque de Genève ; biographe de saint François de Sales",
    summary="Fils de Louis de Sales et de Claudine-Philiberte de Pingon, Charles-Auguste de Sales naît le 1er janvier 1606. Il étudie à Lyon, au collège de la Trinité, devient prévôt de Genève en 1630, nommé par Urbain VIII, puis prince-évêque de Genève. Il écrit la Vie de saint François de Sales en 1634 et le Pourpris historique de la Maison de Sales-Thorens en 1659. De 1640 à 1659, il correspond avec Samuel Guichenon. Il meurt le 6 février 1660 au château de Trésum, à Annecy. Au château de Sales, à Thorens, un tableau généalogique porte le losange de sa mère et une vue ancienne du château de Cusy.",
    tags=["1606", "1660", "Sales", "Genève"],
    parents=["louis-de-sales", "philiberte-pingon-sales"],
    parentLinks=[
        link("louis-de-sales", "tradition", cite("186–188") + " : Charles-Auguste, fils de Louis de Sales et de Claudine-Philiberte de Pingon."),
        link("philiberte-pingon-sales", "tradition", cite("186–188") + " : fils de Claudine-Philiberte de Pingon."),
    ],
    sources=[cite("186–188"), cite("198")],
    arms=[],
    layoutYear=1606,
    dateDisplay="né le 1er janvier 1606",
))

add(P(
    id="claude-marine-cusy",
    given="Claude-Marine",
    family="Pingon",
    particle="de",
    birth="1623-10-04",
    death="",
    place="La Cueille",
    sex="F",
    branch="savoy",
    occupation="Religieuse ursuline à Chambéry",
    summary="Fille d’Aimé de Pingon, baron de Cusy, et de Suzanne de Montmayeur, Claude-Marine naît le 4 octobre 1623 au château de La Cueille, en Bugey, et elle est baptisée le même jour dans la chapelle Saint-Antoine ; la marraine est la marquise de Meximieux. Elle entre chez les ursulines de Chambéry. Le mémoire de Cusy la nommait déjà à côté de Claude-Eugène.",
    tags=["1623", "Cusy", "ursuline"],
    parents=["ayme", "suzanne-montmayeur"],
    parentLinks=[
        link("ayme", "tradition", cite("189") + " : Claude-Marine, fille d’Aimé et de Suzanne de Montmayeur."),
        link("suzanne-montmayeur", "tradition", cite("189") + " : fille de Suzanne de Montmayeur."),
    ],
    sources=[cite("189")],
    arms=["pingon-cusy"],
    layoutYear=1623,
    dateDisplay="née le 4 octobre 1623",
))

add(P(
    id="madeleine-ursuline-cusy",
    given="Madeleine",
    family="Pingon",
    particle="de",
    birth="",
    death="",
    dateDisplay="XVIIe siècle",
    layoutYear=1624,
    place="Chambéry",
    sex="F",
    branch="savoy",
    occupation="Religieuse ursuline à Chambéry",
    summary="Fille d’Aimé de Pingon, baron de Cusy, et de Suzanne de Montmayeur, Madeleine de Pingon entre chez les ursulines de Chambéry, avec sa sœur Claude-Marine. Le tapuscrit la nomme parmi les huit enfants d’Aimé, sans millésime de naissance.",
    tags=["Cusy", "ursuline"],
    parents=["ayme", "suzanne-montmayeur"],
    parentLinks=[
        link("ayme", "tradition", cite("189") + " : Madeleine, fille d’Aimé et de Suzanne de Montmayeur."),
        link("suzanne-montmayeur", "tradition", cite("189") + " : fille de Suzanne de Montmayeur."),
    ],
    sources=[cite("189")],
    arms=["pingon-cusy"],
))

add(P(
    id="philibert-jumeau-1620",
    given="Philibert",
    family="Pingon",
    particle="de",
    birth="1620-12-28",
    death="1620-12",
    dateDisplay="né le 28 décembre 1620 ; mort environ quarante heures après",
    dateNote="Jumeau d’Innocent. Baptisé sous la cheminée, puis voué à Notre-Dame des Hermites. Livre de raison d’Aimé de Pingon, cité par le tapuscrit.",
    layoutYear=1620,
    place="Cusy",
    sex="M",
    branch="savoy",
    occupation="Mort en bas âge",
    summary="Fils d’Aimé de Pingon et de Suzanne de Montmayeur, Philibert naît à Cusy le 28 décembre 1620, jumeau d’Innocent. Le Livre de raison d’Aimé dit qu’il est baptisé sous la cheminée, puis voué à Notre-Dame des Hermites dans la chapelle Saint-Joseph de Cusy. Les deux jumeaux meurent environ quarante heures après leur naissance.",
    tags=["1620", "Cusy", "jumeaux"],
    parents=["ayme", "suzanne-montmayeur"],
    parentLinks=[
        link("ayme", "tradition", cite("189–190") + " : Philibert, jumeau d’Innocent, né le 28 décembre 1620."),
        link("suzanne-montmayeur", "tradition", cite("189–190") + " : fils de Suzanne de Montmayeur."),
    ],
    sources=[cite("189–190")],
    arms=["pingon-cusy"],
))

add(P(
    id="innocent-jumeau-1620",
    given="Innocent",
    family="Pingon",
    particle="de",
    birth="1620-12-28",
    death="1620-12",
    dateDisplay="né le 28 décembre 1620 ; mort environ quarante heures après",
    dateNote="Jumeau de Philibert. Même récit du Livre de raison d’Aimé.",
    layoutYear=1620,
    place="Cusy",
    sex="M",
    branch="savoy",
    occupation="Mort en bas âge",
    summary="Fils d’Aimé de Pingon et de Suzanne de Montmayeur, Innocent naît à Cusy le 28 décembre 1620, jumeau de Philibert. Le Livre de raison d’Aimé joint les deux naissances au vœu à Notre-Dame des Hermites. Innocent meurt environ quarante heures après sa naissance.",
    tags=["1620", "Cusy", "jumeaux"],
    parents=["ayme", "suzanne-montmayeur"],
    parentLinks=[
        link("ayme", "tradition", cite("189–190") + " : Innocent, jumeau de Philibert, né le 28 décembre 1620."),
        link("suzanne-montmayeur", "tradition", cite("189–190") + " : fils de Suzanne de Montmayeur."),
    ],
    sources=[cite("189–190")],
    arms=["pingon-cusy"],
))

add(P(
    id="marie-montmayeur-cusy",
    given="Marie",
    family="Montmayeur",
    particle="de",
    birth="",
    death="",
    dateDisplay="héritière de Cusy en 1702",
    layoutYear=1702,
    place="Cusy",
    sex="F",
    branch="savoy",
    occupation="Cousine germaine de Claude-Eugène ; héritière de Cusy par arrêt de 1702",
    summary="Marie de Montmayeur, cousine germaine de Claude-Eugène de Pingon, épouse Jacques-Denis de Vidomne de Saint-Ange. Un arrêt de 1702 lui attribue la succession de Cusy, contre l’ordre de Malte et contre le marquis de Sales. Le tapuscrit reprend cette attribution, déjà connue par les dossiers du Sénat de Savoie.",
    tags=["1702", "Cusy", "Montmayeur"],
    spouses=["jacques-denis-vidomne"],
    children=["joseph-marie-vidomne"],
    sources=[cite("196"), "Archives de la Savoie, SA 24 et SA 51"],
    arms=[],
))

add(P(
    id="jacques-denis-vidomne",
    given="Jacques-Denis",
    family="Vidomne de Saint-Ange",
    particle="de",
    birth="",
    death="",
    dateDisplay="époux de Marie de Montmayeur",
    layoutYear=1702,
    place="Cusy",
    sex="M",
    branch="savoy",
    occupation="Époux de Marie de Montmayeur, héritière de Cusy",
    summary="Jacques-Denis de Vidomne de Saint-Ange est l’époux de Marie de Montmayeur, que l’arrêt de 1702 déclare héritière de Cusy. Leur fils Joseph-Marie de Vidomne plaide encore en 1737 contre François, marquis de Sales.",
    tags=["1702", "Vidomne", "Cusy"],
    spouses=["marie-montmayeur-cusy"],
    children=["joseph-marie-vidomne"],
    sources=[cite("196")],
    arms=[],
))

add(P(
    id="joseph-marie-vidomne",
    given="Joseph-Marie",
    family="Vidomne",
    particle="de",
    birth="",
    death="",
    dateDisplay="procès encore pendant en 1737",
    layoutYear=1737,
    place="Cusy",
    sex="M",
    branch="savoy",
    occupation="Avocat au Sénat de Savoie ; baron de Cusy",
    summary="Fils de Marie de Montmayeur et de Jacques-Denis de Vidomne de Saint-Ange, Joseph-Marie de Vidomne, avocat au Sénat de Savoie, plaide encore en 1737 contre François, marquis de Sales, pour la baronnie de Cusy. Le tapuscrit le dit encore en possession de Cusy et de Bonvillaret.",
    tags=["1737", "Vidomne", "Cusy"],
    parents=["jacques-denis-vidomne", "marie-montmayeur-cusy"],
    parentLinks=[
        link("marie-montmayeur-cusy", "tradition", cite("197") + " : Joseph-Marie de Vidomne, fils de Marie de Montmayeur."),
        link("jacques-denis-vidomne", "tradition", cite("196–197") + " : fils de Jacques-Denis de Vidomne de Saint-Ange."),
    ],
    sources=[cite("197")],
    arms=[],
))

add(P(
    id="joseph-marie-du-fresnay",
    given="Joseph-Marie",
    family="du Fresnay",
    particle="",
    birth="",
    death="",
    dateDisplay="Cusy jusqu’à la vente du 3 vendémiaire an V",
    layoutYear=1796,
    place="Cusy",
    sex="M",
    branch="savoy",
    occupation="Détenteur de Cusy à la Révolution",
    summary="Joseph-Marie du Fresnay, époux de la fille de Joseph de Vidomne, tient Cusy à la Révolution. Le fief est vendu le 3 vendémiaire an V. Le tapuscrit place cette vente dans la suite de la succession de Claude-Eugène, sans faire de du Fresnay un Pingon.",
    tags=["Cusy", "Révolution"],
    sources=[cite("197") + ", note 1"],
    arms=[],
))

# --- Marthod ---
add(P(
    id="philibert-marthod",
    given="Philibert",
    family="Pingon",
    particle="de",
    birth="",
    death="",
    dateDisplay="mort à Santhià",
    layoutYear=1620,
    place="Marthod",
    sex="M",
    branch="savoy",
    occupation="Gentilhomme archer de la garde ; lieutenant au régiment de Fleschet ; coseigneur de Marthod, Cornillon et Duines",
    summary="Fils de Charles-Emmanuel de Pingon et de Pétronille de Salins, Philibert de Pingon est gentilhomme archer de la garde de Son Altesse Royale et lieutenant d’infanterie au régiment de Fleschet. Coseigneur de Marthod, Cornillon et Duines, il meurt à Santhià. Son fils Antoine devient grand bailli de l’archevêché de Tarentaise.",
    tags=["Marthod", "Santhià"],
    parents=["charles-emmanuel-pingon", "petronille-salins"],
    children=["antoine-bailli-tarentaise"],
    parentLinks=[
        link("charles-emmanuel-pingon", "tradition", cite("200") + " : Philibert, fils de Charles-Emmanuel et de Pétronille de Salins."),
        link("petronille-salins", "tradition", cite("200") + " : fils de Pétronille de Salins."),
    ],
    sources=[cite("200")],
))

add(P(
    id="antoine-bailli-tarentaise",
    given="Antoine",
    family="Pingon",
    particle="de",
    birth="",
    death="1665-07-12",
    dateDisplay="inhumé le 12 juillet 1665",
    dateNote="Mort sans postérité dans sa maison-forte de Moûtiers ; inhumé aux Cordeliers de Moûtiers le 12 juillet 1665.",
    layoutYear=1665,
    place="Moûtiers",
    sex="M",
    branch="savoy",
    occupation="Aide de camp des armées de Son Altesse Royale ; grand bailli de l’archevêché de Tarentaise",
    summary="Fils de Philibert de Pingon, Antoine est aide de camp des armées de Son Altesse Royale et grand bailli de l’archevêché de Tarentaise. Il meurt sans descendance dans sa maison-forte de Moûtiers et il est inhumé aux Cordeliers de Moûtiers le 12 juillet 1665. Le tapuscrit cite l’abbé Million, Mémoires de l’Académie de Val d’Isère, tome I, 1867, pages 251–252.",
    tags=["1665", "Moûtiers", "Tarentaise"],
    parents=["philibert-marthod"],
    parentLinks=[
        link("philibert-marthod", "tradition", cite("200") + " : Antoine, fils de Philibert, grand bailli de Tarentaise."),
    ],
    sources=[cite("200"), "Abbé Million, Mém. Acad. de Val d’Isère, t. I, 1867, p. 251–252"],
))

add(P(
    id="catherine-visitandine-annecy",
    given="Catherine",
    family="Pingon",
    particle="de",
    birth="",
    death="",
    dateDisplay="XVIIe siècle",
    layoutYear=1630,
    place="Annecy",
    sex="F",
    branch="savoy",
    occupation="Visitandine à Annecy",
    summary="Catherine de Pingon est visitandine à Annecy. Le tapuscrit la dit tante des filles d’Antoine-François : elle est donc sœur d’Antoine-François, fille de Charles-Emmanuel et de Pétronille de Salins. Deux des filles d’Antoine-François entrent à la Visitation d’Annecy avec elle. Le tapuscrit cite E. Lecouturier, 1933, pages 181, 368 et 425.",
    tags=["Annecy", "Visitation"],
    parents=["charles-emmanuel-pingon", "petronille-salins"],
    parentLinks=[
        link("charles-emmanuel-pingon", "tradition", cite("202") + " : Catherine, tante des filles d’Antoine-François, donc fille de Charles-Emmanuel."),
        link("petronille-salins", "tradition", cite("202") + " : même fratrie, mère Pétronille de Salins."),
    ],
    sources=[cite("202"), "E. Lecouturier, Françoise-Madeleine de Chaugy, Paris, 1933, p. 181, 368, 425"],
))

add(P(
    id="charles-auguste-avocat-annecy",
    given="Charles-Auguste",
    family="Pingon",
    particle="de",
    birth="",
    death="avant le 16 septembre 1663",
    dateDisplay="mort avant son père, le 16 septembre 1663",
    layoutYear=1650,
    place="Annecy",
    sex="M",
    branch="savoy",
    occupation="Avocat au souverain Sénat de Savoie",
    summary="Fils aîné d’Antoine-François de Pingon, Charles-Auguste est avocat au souverain Sénat de Savoie. Il meurt avant son père, décédé à Annecy le 16 septembre 1663.",
    tags=["Annecy", "Sénat"],
    parents=["antoine-francois-annecy"],
    parentLinks=[
        link("antoine-francois-annecy", "tradition", cite("202") + " : Charles-Auguste, fils aîné d’Antoine-François, avocat au Sénat, prédécédé."),
    ],
    sources=[cite("202")],
))

add(P(
    id="francois-duines",
    given="François",
    family="Pingon",
    particle="de",
    birth="",
    death="",
    dateDisplay="vivant en 1702 et 1712",
    dateNote="Donation universelle de 1712 à Antoine de Pingon, seigneur de Prangin. Âgé et malade à Annecy à la fin de 1714.",
    layoutYear=1712,
    place="Annecy",
    sex="M",
    branch="savoy",
    occupation="Seigneur de Duines, Cornillon et Marthod",
    summary="Fils d’Antoine-François de Pingon, François est seigneur de Duines, Cornillon et Marthod. En 1702, il revendique la succession de Claude-Eugène. En 1712, les trois fils de François sont morts ; il déshérite ses deux filles et fait donation universelle de tous ses biens à son cousin au cinquième degré, noble Antoine de Pingon, seigneur de Prangin, pour que le nom demeure. À la fin de 1714, il est âgé et malade à Annecy. Le tapuscrit le dit dernier mâle descendant en ligne directe d’Emmanuel-Philibert après 1699, dans cette branche.",
    tags=["1702", "1712", "Duines", "Annecy"],
    parents=["antoine-francois-annecy"],
    parentLinks=[
        link("antoine-francois-annecy", "tradition", cite("202–203") + " : François, fils d’Antoine-François, vivant en 1702 et 1712."),
    ],
    sources=[cite("202–203"), cite("208"), cite("232")],
))

add(P(
    id="jean-francois-annecy-1663",
    given="Jean-François",
    family="Pingon",
    particle="de",
    birth="",
    death="",
    dateDisplay="vivant en 1663",
    layoutYear=1663,
    place="Annecy",
    sex="M",
    branch="savoy",
    occupation="Fils puîné d’Antoine-François",
    summary="Fils d’Antoine-François de Pingon, Jean-François est nommé avec son frère François dans le testament de leur père. Il est vivant en 1663. Le tapuscrit ne lui donne pas d’autre office.",
    tags=["1663", "Annecy"],
    parents=["antoine-francois-annecy"],
    parentLinks=[
        link("antoine-francois-annecy", "tradition", cite("202") + " : Jean-François, fils puîné, nommé avec François dans le testament."),
    ],
    sources=[cite("202")],
))

add(P(
    id="marguerite-seyssel",
    given="Marguerite",
    family="Pingon",
    particle="de",
    birth="",
    death="",
    dateDisplay="XVIIe siècle",
    layoutYear=1650,
    place="Seyssel",
    sex="F",
    branch="savoy",
    occupation="Supérieure de la Visitation de Seyssel",
    summary="Fille d’Antoine-François de Pingon, Marguerite est supérieure de la Visitation de Seyssel. Elle est l’une des six filles, dont cinq religieuses : deux bernardines à Annecy, deux visitandines à Annecy, et Marguerite à Seyssel.",
    tags=["Seyssel", "Visitation"],
    parents=["antoine-francois-annecy"],
    parentLinks=[
        link("antoine-francois-annecy", "tradition", cite("202") + " : Marguerite, supérieure de la Visitation de Seyssel, fille d’Antoine-François."),
    ],
    sources=[cite("202")],
))

add(P(
    id="jeanne-bernardine-annecy",
    given="Jeanne",
    family="Pingon",
    particle="de",
    birth="",
    death="",
    dateDisplay="XVIIe siècle",
    layoutYear=1650,
    place="Annecy",
    sex="F",
    branch="savoy",
    occupation="Bernardine à Annecy",
    summary="Jeanne de Pingon est bernardine à Annecy. Le tapuscrit la dit cousine germaine des filles d’Antoine-François, sans nommer son père. Deux des filles d’Antoine-François entrent chez les bernardines avec elle. Aucun lien de parenté n’est tiré au-delà de cette cousinage.",
    tags=["Annecy", "bernardine"],
    sources=[cite("202")],
    dateNote="Cousine germaine des filles d’Antoine-François. Le père n’est pas nommé.",
))

# --- Louis III / Pingon / Prangin ---
add(P(
    id="philibert-balthazard",
    given="Philibert-Balthazard",
    family="Pingon",
    particle="de",
    birth="",
    death="après le 17 mai 1585",
    dateDisplay="testament mutuel du 17 mai 1585",
    layoutYear=1585,
    place="Prangin (Lochieu)",
    sex="M",
    branch="savoy",
    occupation="Fils de Louis III ; mort jeune, sans postérité",
    summary="Fils de Louis de Pingon, troisième du nom, et de Melchionne de Luyrieu, Philibert-Balthazard fait le 17 mai 1585 un testament mutuel avec son frère aîné Antoine-Louis. Sa mort prématurée, sans postérité, fait passer les terres au-delà du Mont du Chat et Prangin à François-Annet.",
    tags=["1585", "Prangin"],
    parents=["louis-prangin", "melchionne-luyrieu"],
    parentLinks=[
        link("louis-prangin", "tradition", cite("205") + " : Philibert-Balthazard, fils de Louis III et de Melchionne de Luyrieu."),
        link("melchionne-luyrieu", "tradition", cite("205") + " : fils de Melchionne de Luyrieu."),
    ],
    sources=[cite("205"), cite("207")],
))

add(P(
    id="balthazard-melchior",
    given="Balthazard-Melchior",
    family="Pingon",
    particle="de",
    birth="",
    death="1591",
    dateDisplay="tué à Pontcharra en 1591",
    layoutYear=1591,
    place="Pingon (La Motte)",
    sex="M",
    branch="savoy",
    occupation="Page de Dom Amédée de Savoie ; destiné à l’ordre de Malte",
    summary="Fils de Louis de Pingon et de Melchionne de Luyrieu, Balthazard-Melchior est destiné à l’ordre de Malte par le testament du 17 mai 1585. Page de Dom Amédée de Savoie, il est tué à la journée de Pontcharra, en 1591. Le tapuscrit propose, sans l’établir, de le rapprocher du Balthazard de Pingon cité par F. Lachèvre, Bibliographie des recueils collectifs de poésies du XVIe siècle, 1922, page 225.",
    tags=["1591", "Pontcharra", "Malte"],
    parents=["louis-prangin", "melchionne-luyrieu"],
    parentLinks=[
        link("louis-prangin", "tradition", cite("205") + " : Balthazard-Melchior, fils de Louis III, tué à Pontcharra."),
        link("melchionne-luyrieu", "tradition", cite("205") + " : fils de Melchionne de Luyrieu."),
    ],
    sources=[cite("205"), "F. Lachèvre, 1922, p. 225 (piste)"],
))

add(P(
    id="joseph-pingon-rome-1678",
    given="Joseph",
    family="Pingon",
    particle="de",
    birth="vers 1660",
    death="1678-05-06",
    dateDisplay="mort à Rome le 6 mai 1678, à dix-huit ans",
    layoutYear=1678,
    place="Rome",
    sex="M",
    branch="savoy",
    occupation="Mort à Rome à dix-huit ans",
    summary="Le tapuscrit compte Joseph parmi les sept fils de Victor-Amédée de Pingon. Il meurt à Rome le 6 mai 1678, âgé de dix-huit ans. Le mémoire de Cusy, écrit vers 1660, ne le nomme pas parmi les six enfants alors connus : Joseph naît donc après ce mémoire, ou hors de sa liste.",
    tags=["1678", "Rome"],
    parents=["victor-amedee-pingon", "barbe-salteur"],
    parentLinks=[
        link("victor-amedee-pingon", "tradition", cite("206") + " : Joseph, l’un des sept fils de Victor-Amédée, mort à Rome le 6 mai 1678."),
        link("barbe-salteur", "tradition", cite("206") + " : même fratrie, mère Barbe Salteur selon le mémoire de Cusy."),
    ],
    sources=[cite("206")],
))

add(P(
    id="charles-tonsure-1654",
    given="Charles",
    family="Pingon",
    particle="de",
    birth="",
    death="",
    dateDisplay="tonsuré le 27 février 1654",
    layoutYear=1654,
    place="Grenoble",
    sex="M",
    branch="savoy",
    occupation="Tonsuré par l’évêque de Grenoble",
    summary="Le tapuscrit compte Charles parmi les fils de Victor-Amédée de Pingon. L’évêque de Grenoble le tonsure le 27 février 1654. Il n’est pas le Charles-Louis, mort enfant, que le mémoire de Cusy donne à Antoine-Louis.",
    tags=["1654", "Grenoble"],
    parents=["victor-amedee-pingon", "barbe-salteur"],
    parentLinks=[
        link("victor-amedee-pingon", "tradition", cite("206") + " : Charles, tonsuré le 27 février 1654, fils de Victor-Amédée."),
        link("barbe-salteur", "tradition", cite("206") + " : même fratrie."),
    ],
    sources=[cite("206")],
))

add(P(
    id="jacques-rhin-1672",
    given="Jacques",
    family="Pingon",
    particle="de",
    birth="",
    death="1672",
    dateDisplay="tué sur le Rhin à la Pentecôte 1672",
    dateNote="Distinct de Jacques-Louis, né le 9 septembre 1640 et mort six mois après, selon le mémoire de Cusy.",
    layoutYear=1672,
    place="Pingon (La Motte)",
    sex="M",
    branch="savoy",
    occupation="Tué sur le Rhin, à la frontière de Hollande",
    summary="Le tapuscrit compte Jacques parmi les fils de Victor-Amédée de Pingon : il est tué sur le Rhin, à la frontière de Hollande, le jour de la Pentecôte 1672. Il ne se confond pas avec Jacques-Louis, né le 9 septembre 1640 et mort six mois après, que le mémoire de Cusy dit déjà mort vers 1660.",
    tags=["1672", "Rhin"],
    parents=["victor-amedee-pingon", "barbe-salteur"],
    parentLinks=[
        link("victor-amedee-pingon", "tradition", cite("206") + " : Jacques, tué sur le Rhin à la Pentecôte 1672, distinct de Jacques-Louis mort en bas âge."),
        link("barbe-salteur", "tradition", cite("206") + " : même fratrie."),
    ],
    sources=[cite("206")],
))

add(P(
    id="isabelle-pingon-1682",
    given="Isabelle",
    family="Pingon",
    particle="de",
    birth="",
    death="",
    dateDisplay="héritière au testament de 1682",
    layoutYear=1682,
    place="Pingon (La Motte)",
    sex="F",
    branch="savoy",
    occupation="Fille de Victor-Amédée ; héritière au testament cassé de 1682",
    summary="Isabelle de Pingon est l’une des trois filles que le testament de Victor-Amédée du 27 décembre 1682 institue héritières, avec Anne-Marie et Pauline. L’acte du 19 mai 1695 casse ce testament au profit de Louis de Pingon de Prangin.",
    tags=["1682", "La Motte"],
    parents=["victor-amedee-pingon", "barbe-salteur"],
    parentLinks=[
        link("victor-amedee-pingon", "tradition", cite("206") + " : Isabelle, l’une des trois filles héritières du testament de 1682."),
        link("barbe-salteur", "tradition", cite("206") + " : même fratrie."),
    ],
    sources=[cite("206")],
))

add(P(
    id="pauline-pingon-1682",
    given="Pauline",
    family="Pingon",
    particle="de",
    birth="",
    death="",
    dateDisplay="héritière au testament de 1682",
    layoutYear=1682,
    place="Pingon (La Motte)",
    sex="F",
    branch="savoy",
    occupation="Fille de Victor-Amédée ; héritière au testament cassé de 1682",
    summary="Pauline de Pingon est l’une des trois filles instituées héritières par le testament de Victor-Amédée du 27 décembre 1682, avec Anne-Marie et Isabelle. L’acte du 19 mai 1695 casse ce testament.",
    tags=["1682", "La Motte"],
    parents=["victor-amedee-pingon", "barbe-salteur"],
    parentLinks=[
        link("victor-amedee-pingon", "tradition", cite("206") + " : Pauline, héritière au testament de 1682."),
        link("barbe-salteur", "tradition", cite("206") + " : même fratrie."),
    ],
    sources=[cite("206")],
))

add(P(
    id="francois-de-clermont",
    given="François",
    family="de Clermont",
    particle="",
    birth="",
    death="",
    dateDisplay="époux de Claire de Pingon",
    layoutYear=1660,
    place="Saint-Cassin",
    sex="M",
    branch="savoy",
    occupation="Baron de Saint-Cassin ; seigneur de Rubod",
    summary="François de Clermont, baron de Saint-Cassin et seigneur de Rubod, épouse Claire de Pingon, que le tapuscrit dit quatrième fille de Victor-Amédée. Leurs enfants sont cités au testament de 1682.",
    tags=["Saint-Cassin", "Rubod"],
    spouses=["claire-pingon-1637"],
    sources=[cite("206")],
    arms=[],
))

add(P(
    id="francois-eugene-saint-chef",
    given="François-Eugène",
    family="Pingon",
    particle="de",
    birth="",
    death="",
    dateDisplay="preuves le 6 juin 1680",
    layoutYear=1680,
    place="Saint-Chef",
    sex="M",
    branch="savoy",
    occupation="Chanoine de Saint-Théudère, à Saint-Chef",
    summary="Fils de Louis de Pingon, seigneur de Prangin, et frère d’Antoine, François-Eugène fait ses preuves de noblesse le 6 juin 1680, en même temps que son frère, pour l’église collégiale de Saint-Théudère à Saint-Chef, en Dauphiné. Il reste chanoine de Saint-Chef. Le tapuscrit renvoie au dépôt Daudens et aux travaux Pollier, aux Archives de la Haute-Savoie.",
    tags=["1680", "Saint-Chef"],
    parents=["louis-prangin-1634", "marguerite-armassieres"],
    parentLinks=[
        link("louis-prangin-1634", "tradition", cite("208") + " : François-Eugène, frère d’Antoine, chanoine de Saint-Chef, preuves du 6 juin 1680."),
        link("marguerite-armassieres", "tradition", cite("208") + " : même fratrie qu’Antoine, fils de Louis et de Marguerite-Marie d’Armassières."),
    ],
    sources=[cite("208"), "AD Haute-Savoie, dépôt Daudens, travaux Pollier"],
))

add(P(
    id="louise-chanoinesse-saint-antoine",
    given="Louise",
    family="Pingon",
    particle="de",
    birth="",
    death="",
    dateDisplay="réfugiée à Marlioz à la fin de 1790",
    layoutYear=1790,
    place="Marlioz",
    sex="F",
    branch="savoy",
    occupation="Chanoinesse de Saint-Antoine",
    summary="Louise de Pingon, chanoinesse de Saint-Antoine, est dite tante de Gaspard de Pingon. Elle arrive à Marlioz à la fin de 1790, avec d’autres parentes. Si elle est tante de Gaspard, elle est sœur d’Antoine, seigneur de Prangin : le tapuscrit pose ce degré, et les travaux Pollier restent à ouvrir pour le confirmer.",
    tags=["1790", "Marlioz", "Saint-Antoine"],
    sources=[cite("226")],
    dateNote="Tante de Gaspard selon le tapuscrit. Le tapuscrit ne nomme pas son père. Si elle est sœur d’Antoine, ce degré reste à confirmer dans le dépôt Daudens.",
))

add(P(
    id="louise-soeur-marlioz-1790",
    given="Louise",
    family="Pingon",
    particle="de",
    birth="",
    death="",
    dateDisplay="arrivée à Marlioz à la fin de 1790",
    layoutYear=1790,
    place="Marlioz",
    sex="F",
    branch="savoy",
    occupation="Parente réfugiée à Marlioz",
    summary="Le tapuscrit nomme, parmi les arrivées à Marlioz à la fin de 1790, « sa sœur Louise », après Louise de Pingon, chanoinesse de Saint-Antoine, tante de Gaspard. La phrase peut désigner la sœur de Gaspard ou la sœur de la chanoinesse. Le degré exact reste à vérifier dans les travaux Pollier et le dépôt Daudens. Aucun père n’est donc inscrit sur cette fiche.",
    tags=["1790", "Marlioz"],
    sources=[cite("226")],
    dateNote="Filiation ambiguë dans le tapuscrit : sœur de Gaspard, ou sœur de la chanoinesse.",
    arms=["pingon-pleines"],
))

add(P(
    id="jeanne-reine-pingon",
    given="Jeanne-Reine",
    family="Pingon",
    particle="de",
    birth="1744",
    death="1800",
    dateDisplay="1744–1800",
    dateNote="Les chapitres la disent sœur d’Aimé-Vincent, 1744–1800. Le tapuscrit écrit Reine-Jeanne, arrivée à Marlioz à la fin de 1790 avec son mari le comte de Menon. Le testament de 1837 nomme Jeanne-Reine de Pingon, mère d’une Menon de Ville.",
    layoutYear=1744,
    place="Sallenôves",
    sex="F",
    branch="savoy",
    occupation="Sœur d’Aimé-Vincent-Gaspard ; épouse du comte de Menon",
    summary="Jeanne-Reine de Pingon, que le tapuscrit écrit Reine-Jeanne, est la sœur d’Aimé-Vincent-Gaspard selon les chapitres, née en 1744 et morte en 1800. À la fin de 1790, elle arrive de France à Marlioz avec son mari, le comte de Menon. En 1837, un testament de Savoie nomme Jeanne-Reine de Pingon, déjà morte, mère de Jeanne-Claudine-Madeleine-Sophie de Menon de Ville. Les deux écritures, Reine-Jeanne et Jeanne-Reine, désignent la même alliance Menon ; le registre de naissance n’a pas été rouvert dans cette passe.",
    tags=["1744", "1800", "Menon", "Marlioz"],
    parents=["hiacynthe-sallenoves", "louise-malyvert"],
    spouses=["comte-de-menon"],
    parentLinks=[
        link("hiacynthe-sallenoves", "tradition", "Chapitres : Jeanne-Reine, sœur d’Aimé-Vincent, 1744–1800. " + cite("226") + " : Reine-Jeanne de Pingon et le comte de Menon à Marlioz."),
        link("louise-malyvert", "tradition", "Même fratrie, mère Louise-Catherine de Malyvert."),
    ],
    sources=[cite("226"), "Archives de la Savoie, 6FS 162, folio 106, testament de 1837"],
))

add(P(
    id="comte-de-menon",
    given="N.",
    family="de Menon",
    particle="",
    birth="",
    death="",
    dateDisplay="arrivé à Marlioz à la fin de 1790",
    layoutYear=1790,
    place="Marlioz",
    sex="M",
    branch="savoy",
    occupation="Comte de Menon ; époux de Reine-Jeanne de Pingon",
    summary="Le comte de Menon, dont le tapuscrit ne donne pas le prénom, arrive de France à Marlioz à la fin de 1790 avec sa femme Reine-Jeanne de Pingon. Le testament de 1837 nomme ensuite une Menon de Ville, fille de Jeanne-Reine de Pingon.",
    tags=["1790", "Menon"],
    spouses=["jeanne-reine-pingon"],
    sources=[cite("226")],
    arms=[],
))

# --- Aranc rectors, no invented parents ---
RECTORS = [
    ("claude-recteur-aranc-1493", "Claude", "1493", "Curé d’Aranc", "1493",
     "Claude de Pingon est curé d’Aranc en 1493, premier de la liste des recteurs que le tapuscrit donne pour la chapelle Saint-Michel, fondée le 24 janvier 1457 par Michel de Pingon. Il ne se confond pas avec messire Claude, voisin vivant le 26 janvier 1635, ni avec feu noble Claude, père de Benoît."),
    ("humbert-recteur-aranc-1513", "Humbert", "1513", "Recteur de Saint-Michel d’Aranc", "1513",
     "Humbert de Pingon est recteur de Saint-Michel d’Aranc en 1513, selon la liste du tapuscrit. Aucun acte de cette passe ne le rattache à un père nommé."),
    ("pierre-recteur-aranc-1521", "Pierre", "1521", "Recteur de Saint-Michel d’Aranc", "1521",
     "Pierre de Pingon est recteur de Saint-Michel d’Aranc en 1521. La liste du tapuscrit le distingue des autres Pierre de la maison."),
    ("benoit-recteur-aranc-1584", "Benoît", "1584", "Recteur de Saint-Michel d’Aranc", "1584",
     "Benoît de Pingon est recteur de Saint-Michel d’Aranc en 1584. Il est distinct de noble Benoît, fils de feu Claude, acheteur en 1635."),
    ("joseph-cure-lacour-1623", "Joseph", "1623", "Curé de Lacour", "1623",
     "Joseph de Pingon est curé de Lacour en 1623, dans la liste des recteurs de la chapelle d’Aranc. Le lieu Lacour n’est pas autrement situé par le tapuscrit."),
    ("charles-humbert-recteur-1640", "Charles-Humbert", "1640", "Recteur de Saint-Michel d’Aranc", "1640",
     "Charles-Humbert de Pingon est recteur de Saint-Michel d’Aranc en 1640."),
    ("benoit-cure-aranc-1661", "Benoît", "1661", "Curé d’Aranc", "1661",
     "Benoît de Pingon est curé d’Aranc en 1661. La même année, Jean-Antoine de Pingon est dit recteur de la chapelle. Les deux qualités, curé et recteur, restent côte à côte : le tapuscrit ne dit pas que ce Benoît soit Jean-Antoine, ni le Benoît de 1635."),
    ("francois-recteur-aranc-1709", "François", "1709", "Recteur de Saint-Michel d’Aranc", "1709",
     "François de Pingon est recteur de Saint-Michel d’Aranc en 1709, avec son frère Antoine. Le tapuscrit dit la fraternité, sans nommer le père."),
    ("antoine-recteur-aranc-1709", "Antoine", "1709", "Recteur de Saint-Michel d’Aranc", "1709",
     "Antoine de Pingon est recteur de Saint-Michel d’Aranc en 1709, avec son frère François. Il ne se confond pas avec Antoine, vicaire de Corlier, né en 1680."),
    ("marc-recteur-aranc-1722", "Marc", "1722", "Recteur de Saint-Michel d’Aranc", "1722",
     "Marc de Pingon est recteur de Saint-Michel d’Aranc en 1722."),
    ("melchior-recteur-aranc-1757", "Melchior", "1757", "Recteur de Saint-Michel d’Aranc", "1757",
     "Melchior de Pingon est recteur de Saint-Michel d’Aranc en 1757."),
    ("jean-baptiste-recteur-aranc-1782", "Jean-Baptiste", "1782", "Recteur de Saint-Michel d’Aranc", "1782",
     "Jean-Baptiste de Pingon est recteur de Saint-Michel d’Aranc en 1782, après la mort d’Augustin, chanoine de Lagnieu, le 28 septembre 1781. Il ne se confond pas avec Jean-Baptiste, père de Claude-Antoine, mort à Falletans en 1729."),
    ("pierre-recteur-aranc-1785", "Pierre", "1785", "Recteur de Saint-Michel d’Aranc", "1785",
     "Pierre de Pingon est recteur de Saint-Michel d’Aranc en 1785, dernier de la liste que le tapuscrit mène de 1493 à 1785."),
]

for rid, given, year, occ, layout, summary in RECTORS:
    add(P(
        id=rid,
        given=given,
        family="Pingon",
        particle="de",
        birth="",
        death="",
        dateDisplay=f"nommé ou cité en {year}",
        dateNote=f"Liste des recteurs de Saint-Michel d’Aranc, {cite('241')}. Colligé : aucun lien de parenté n’est tiré faute d’acte.",
        layoutYear=int(layout),
        place="Aranc",
        sex="M",
        branch="collateral",
        occupation=occ,
        summary=summary + " Fiche colligée : le tapuscrit donne le nom, l’année et la qualité, sans filiation.",
        tags=[year, "Aranc", "Saint-Michel", "colligé"],
        sources=[cite("241")],
    ))

# --- Dole ---
add(P(
    id="jean-pingon-dole",
    given="Jean",
    family="Pingon",
    particle="de",
    birth="",
    death="",
    dateDisplay="milieu du XVIIe siècle",
    layoutYear=1650,
    place="Dôle",
    sex="M",
    branch="dole",
    occupation="Époux de Claudine de Cœur ; souche de Dole selon le tapuscrit",
    summary="Jean de Pingon et demoiselle Claudine de Cœur sont donnés, au milieu du XVIIe siècle, comme fondateurs de la souche des Pingon de Dole en Franche-Comté, et comme grands-parents de Claude-Antoine, né en 1698. Si cette lecture tient, ils seraient les parents de Jean-Baptiste, que les actes disent père de Claude-Antoine et originel du Bugey. Ce lien reste celui du tapuscrit, en attendant les registres du Bugey et de Dole. Une passe antérieure avait écarté Jean et Claudine Decœur faute d’acte relu.",
    tags=["Dôle", "Cœur"],
    spouses=["claudine-coeur"],
    children=["jean-baptiste-etrepigney"],
    sources=[cite("242")],
    dateNote="Filiation vers Jean-Baptiste citée par le tapuscrit, non encore confirmée par un registre primaire.",
))

add(P(
    id="claudine-coeur",
    given="Claudine",
    family="Cœur",
    particle="de",
    birth="",
    death="",
    dateDisplay="épouse de Jean de Pingon",
    layoutYear=1650,
    place="Dôle",
    sex="F",
    branch="dole",
    occupation="Épouse de Jean de Pingon",
    summary="Demoiselle Claudine de Cœur épouse Jean de Pingon. Le tapuscrit les donne comme grands-parents de Claude-Antoine de Pingon, né à Étrepigney en 1698. Le lien avec Jean-Baptiste, père de Claude-Antoine dans les actes, attend encore un registre primaire.",
    tags=["Dôle", "Cœur"],
    spouses=["jean-pingon-dole"],
    children=["jean-baptiste-etrepigney"],
    sources=[cite("242")],
    arms=[],
))


EN = {}


def en_put(pid, occupation, summary, date_note=None, given=None):
    row = {"occupation": occupation, "summary": summary}
    if date_note:
        row["dateNote"] = date_note
    if given:
        row["given"] = given
    EN[pid] = row


# English for new people — written to pass french_in_en.
en_put("charles-auguste-de-sales",
       "Provost of Geneva; prince-bishop of Geneva; biographer of Saint Francis de Sales",
       "Son of Louis de Sales and of Claudine-Philiberte de Pingon, Charles-Auguste de Sales is born on 1 January 1606. He studies at Lyon, at the College of the Trinity, becomes provost of Geneva in 1630, named by Urban VIII, then prince-bishop of Geneva. He writes the Life of Saint Francis de Sales in 1634 and the historical survey of the House of Sales-Thorens in 1659. From 1640 to 1659 he corresponds with Samuel Guichenon. He dies on 6 February 1660 at the castle of Trésum, at Annecy. At the castle of Sales, at Thorens, a genealogical painting bears the lozenge of his mother and an old view of the castle of Cusy.")
en_put("claude-marine-cusy",
       "Ursuline nun at Chambéry",
       "Daughter of Aimé de Pingon, baron of Cusy, and of Suzanne de Montmayeur, Claude-Marine is born on 4 October 1623 at the castle of La Cueille, in the Bugey, and is baptized the same day in the chapel of Saint-Antoine; the godmother is the marquise of Meximieux. She enters the Ursulines of Chambéry. The Cusy memoir already named her beside Claude-Eugène.")
en_put("madeleine-ursuline-cusy",
       "Ursuline nun at Chambéry",
       "Daughter of Aimé de Pingon, baron of Cusy, and of Suzanne de Montmayeur, Madeleine de Pingon enters the Ursulines of Chambéry, with her sister Claude-Marine. The typescript names her among the eight children of Aimé, without a year of birth.",
       "Seventeenth century. Named among the eight children of Aimé.")
en_put("philibert-jumeau-1620",
       "Died in infancy",
       "Son of Aimé de Pingon and of Suzanne de Montmayeur, Philibert is born at Cusy on 28 December 1620, twin of Innocent. The family book of Aimé says he is baptized under the chimney, then vowed to Our Lady of Einsiedeln in the chapel of Saint-Joseph at Cusy. The two twins die about forty hours after birth.",
       "Twin of Innocent. Baptized under the chimney, then vowed to Our Lady of Einsiedeln. Family book of Aimé de Pingon, cited by the typescript.")
en_put("innocent-jumeau-1620",
       "Died in infancy",
       "Son of Aimé de Pingon and of Suzanne de Montmayeur, Innocent is born at Cusy on 28 December 1620, twin of Philibert. The family book of Aimé joins the two births to the vow to Our Lady of Einsiedeln. Innocent dies about forty hours after birth.",
       "Twin of Philibert. Same account in the family book of Aimé.")
en_put("marie-montmayeur-cusy",
       "First cousin of Claude-Eugène; heir of Cusy by a ruling of 1702",
       "Marie de Montmayeur, first cousin of Claude-Eugène de Pingon, marries Jacques-Denis de Vidomne de Saint-Ange. A ruling of 1702 awards her the succession of Cusy, against the order of Malta and against the marquis de Sales. The typescript repeats this award, already known from the files of the Senate of Savoy.")
en_put("jacques-denis-vidomne",
       "Husband of Marie de Montmayeur, heir of Cusy",
       "Jacques-Denis de Vidomne de Saint-Ange is the husband of Marie de Montmayeur, whom the ruling of 1702 declares heir of Cusy. Their son Joseph-Marie de Vidomne still pleads in 1737 against François, marquis de Sales.")
en_put("joseph-marie-vidomne",
       "Advocate at the Senate of Savoy; baron of Cusy",
       "Son of Marie de Montmayeur and of Jacques-Denis de Vidomne de Saint-Ange, Joseph-Marie de Vidomne, advocate at the Senate of Savoy, still pleads in 1737 against François, marquis de Sales, for the barony of Cusy. The typescript still places him in possession of Cusy and of Bonvillaret.")
en_put("joseph-marie-du-fresnay",
       "Holder of Cusy at the Revolution",
       "Joseph-Marie du Fresnay, husband of the daughter of Joseph de Vidomne, holds Cusy at the Revolution. The fief is sold on 3 Vendémiaire year V. The typescript places this sale in the sequel of the succession of Claude-Eugène, without making du Fresnay a Pingon.")
en_put("philibert-marthod",
       "Archer of the guard; lieutenant in the Fleschet regiment; co-lord of Marthod, Cornillon and Duines",
       "Son of Charles-Emmanuel de Pingon and of Pétronille de Salins, Philibert de Pingon is a gentleman archer of the guard of His Royal Highness and a lieutenant of infantry in the Fleschet regiment. Co-lord of Marthod, Cornillon and Duines, he dies at Santhià. His son Antoine becomes grand bailiff of the archbishopric of Tarentaise.")
en_put("antoine-bailli-tarentaise",
       "Aide-de-camp of the armies of His Royal Highness; grand bailiff of the archbishopric of Tarentaise",
       "Son of Philibert de Pingon, Antoine is aide-de-camp of the armies of His Royal Highness and grand bailiff of the archbishopric of Tarentaise. He dies without issue in his fortified house at Moûtiers and is buried with the Cordeliers of Moûtiers on 12 July 1665. The typescript cites Abbé Million, Mémoires de l’Académie de Val d’Isère, volume I, 1867, pages 251–252.",
       "Died without issue in his fortified house at Moûtiers; buried with the Cordeliers of Moûtiers on 12 July 1665.")
en_put("catherine-visitandine-annecy",
       "Visitandine at Annecy",
       "Catherine de Pingon is a Visitandine at Annecy. The typescript calls her aunt of the daughters of Antoine-François: she is therefore a sister of Antoine-François, daughter of Charles-Emmanuel and of Pétronille de Salins. Two of the daughters of Antoine-François enter the Visitation of Annecy with her. The typescript cites E. Lecouturier, 1933, pages 181, 368 and 425.")
en_put("charles-auguste-avocat-annecy",
       "Advocate at the sovereign Senate of Savoy",
       "Eldest son of Antoine-François de Pingon, Charles-Auguste is an advocate at the sovereign Senate of Savoy. He dies before his father, who dies at Annecy on 16 September 1663.")
en_put("francois-duines",
       "Lord of Duines, Cornillon and Marthod",
       "Son of Antoine-François de Pingon, François is lord of Duines, Cornillon and Marthod. In 1702 he claims the succession of Claude-Eugène. By 1712, François’s three sons are dead; he disinherits his two daughters and makes a universal donation of all his goods to his cousin in the fifth degree, noble Antoine de Pingon, lord of Prangin, so that the name endures. At the end of 1714 he is aged and ill at Annecy. The typescript calls him the last male descendant in the direct line of Emmanuel-Philibert after 1699, in this branch.",
       "Universal donation of 1712 to Antoine de Pingon, lord of Prangin. Aged and ill at Annecy at the end of 1714.")
en_put("jean-francois-annecy-1663",
       "Younger son of Antoine-François",
       "Son of Antoine-François de Pingon, Jean-François is named with his brother François in their father’s will. He is living in 1663. The typescript gives him no other office.")
en_put("marguerite-seyssel",
       "Superior of the Visitation of Seyssel",
       "Daughter of Antoine-François de Pingon, Marguerite is superior of the Visitation of Seyssel. She is one of the six daughters, of whom five are nuns: two Bernardines at Annecy, two Visitandines at Annecy, and Marguerite at Seyssel.")
en_put("jeanne-bernardine-annecy",
       "Bernardine nun at Annecy",
       "Jeanne de Pingon is a Bernardine at Annecy. The typescript calls her first cousin of the daughters of Antoine-François, without naming her father. Two of the daughters of Antoine-François enter the Bernardines with her. No further kinship is drawn beyond that cousinhood.",
       "First cousin of the daughters of Antoine-François. The father is not named.")
en_put("philibert-balthazard",
       "Son of Louis III; died young, without issue",
       "Son of Louis de Pingon, third of the name, and of Melchionne de Luyrieu, Philibert-Balthazard makes on 17 May 1585 a mutual will with his elder brother Antoine-Louis. His early death, without issue, passes the lands beyond the Mont du Chat and Prangin to François-Annet.")
en_put("balthazard-melchior",
       "Page of Dom Amédée of Savoy; destined for the order of Malta",
       "Son of Louis de Pingon and of Melchionne de Luyrieu, Balthazard-Melchior is destined for the order of Malta by the will of 17 May 1585. Page of Dom Amédée of Savoy, he is killed at the day of Pontcharra, in 1591. The typescript proposes, without establishing it, to compare him with the Balthazard de Pingon cited by F. Lachèvre, bibliography of collective poetry of the sixteenth century, 1922, page 225.")
en_put("joseph-pingon-rome-1678",
       "Died at Rome at eighteen",
       "The typescript counts Joseph among the seven sons of Victor-Amédée de Pingon. He dies at Rome on 6 May 1678, aged eighteen. The Cusy memoir, written about 1660, does not name him among the six children then known: Joseph is therefore born after that memoir, or outside its list.")
en_put("charles-tonsure-1654",
       "Tonsured by the bishop of Grenoble",
       "The typescript counts Charles among the sons of Victor-Amédée de Pingon. The bishop of Grenoble tonsures him on 27 February 1654. He is not Charles-Louis, who died as a child, whom the Cusy memoir gives to Antoine-Louis.")
en_put("jacques-rhin-1672",
       "Killed on the Rhine, on the Dutch frontier",
       "The typescript counts Jacques among the sons of Victor-Amédée de Pingon: he is killed on the Rhine, on the Dutch frontier, on Whit Sunday 1672. He is not Jacques-Louis, born on 9 September 1640 and dead six months later, whom the Cusy memoir already records as dead about 1660.",
       "Distinct from Jacques-Louis, born on 9 September 1640 and dead six months later, according to the Cusy memoir.")
en_put("isabelle-pingon-1682",
       "Daughter of Victor-Amédée; heir under the cancelled will of 1682",
       "Isabelle de Pingon is one of the three daughters whom the will of Victor-Amédée of 27 December 1682 institutes as heirs, with Anne-Marie and Pauline. The act of 19 May 1695 cancels that will in favour of Louis de Pingon of Prangin.")
en_put("pauline-pingon-1682",
       "Daughter of Victor-Amédée; heir under the cancelled will of 1682",
       "Pauline de Pingon is one of the three daughters instituted as heirs by the will of Victor-Amédée of 27 December 1682, with Anne-Marie and Isabelle. The act of 19 May 1695 cancels that will.")
en_put("francois-de-clermont",
       "Baron of Saint-Cassin; lord of Rubod",
       "François de Clermont, baron of Saint-Cassin and lord of Rubod, marries Claire de Pingon, whom the typescript calls the fourth daughter of Victor-Amédée. Their children are cited in the will of 1682.")
en_put("francois-eugene-saint-chef",
       "Canon of Saint-Théudère, at Saint-Chef",
       "Son of Louis de Pingon, lord of Prangin, and brother of Antoine, François-Eugène makes his proofs of nobility on 6 June 1680, at the same time as his brother, for the collegiate church of Saint-Théudère at Saint-Chef, in Dauphiné. He remains a canon of Saint-Chef. The typescript refers to the Daudens deposit and the Pollier papers, at the Archives of Haute-Savoie.")
en_put("louise-chanoinesse-saint-antoine",
       "Canoness of Saint-Antoine",
       "Louise de Pingon, canoness of Saint-Antoine, is called aunt of Gaspard de Pingon. She arrives at Marlioz at the end of 1790, with other kinswomen. If she is aunt of Gaspard, she is a sister of Antoine, lord of Prangin: the typescript states that degree, and the Pollier papers remain to be opened to confirm it.",
       "Aunt of Gaspard according to the typescript. The typescript does not name her father. If she is a sister of Antoine, that degree remains to be confirmed in the Daudens deposit.")
en_put("louise-soeur-marlioz-1790",
       "Kinswoman taking refuge at Marlioz",
       "The typescript names, among the arrivals at Marlioz at the end of 1790, “sa sœur Louise”, after Louise de Pingon, canoness of Saint-Antoine, aunt of Gaspard. The sentence may mean the sister of Gaspard or the sister of the canoness. The exact degree remains to be checked in the Pollier papers and the Daudens deposit. No father is therefore entered on this card.",
       "Ambiguous filiation in the typescript: sister of Gaspard, or sister of the canoness.")
en_put("jeanne-reine-pingon",
       "Sister of Aimé-Vincent-Gaspard; wife of the count of Menon",
       "Jeanne-Reine de Pingon, whom the typescript writes Reine-Jeanne, is the sister of Aimé-Vincent-Gaspard according to the chapters, born in 1744 and dead in 1800. At the end of 1790 she arrives from France at Marlioz with her husband, the count of Menon. In 1837 a will of Savoy names Jeanne-Reine de Pingon, already dead, mother of Jeanne-Claudine-Madeleine-Sophie de Menon de Ville. The two writings, Reine-Jeanne and Jeanne-Reine, point to the same Menon alliance; the birth register was not reopened in this pass.",
       "The chapters call her sister of Aimé-Vincent, 1744–1800. The typescript writes Reine-Jeanne, arrived at Marlioz at the end of 1790 with her husband the count of Menon. The will of 1837 names Jeanne-Reine de Pingon, mother of a Menon de Ville.")
en_put("comte-de-menon",
       "Count of Menon; husband of Reine-Jeanne de Pingon",
       "The count of Menon, whose given name the typescript does not give, arrives from France at Marlioz at the end of 1790 with his wife Reine-Jeanne de Pingon. The will of 1837 then names a Menon de Ville, daughter of Jeanne-Reine de Pingon.")
en_put("jean-pingon-dole",
       "Husband of Claudine de Cœur; stem of Dole according to the typescript",
       "Jean de Pingon and demoiselle Claudine de Cœur are given, in the middle of the seventeenth century, as founders of the stem of the Pingon of Dole in Franche-Comté, and as grandparents of Claude-Antoine, born in 1698. If that reading holds, they would be the parents of Jean-Baptiste, whom the acts call father of Claude-Antoine and a native of the Bugey. That link remains that of the typescript, pending the registers of the Bugey and of Dole. An earlier pass had set Jean and Claudine Decœur aside for want of a reread act.",
       "Filiation toward Jean-Baptiste cited by the typescript, not yet confirmed by a primary register.")
en_put("claudine-coeur",
       "Wife of Jean de Pingon",
       "Demoiselle Claudine de Cœur marries Jean de Pingon. The typescript gives them as grandparents of Claude-Antoine de Pingon, born at Étrepigney in 1698. The link with Jean-Baptiste, father of Claude-Antoine in the acts, still awaits a primary register.")

for rid, given, year, occ, layout, summary in RECTORS:
    en_occ = {
        "Curé d’Aranc": "Parish priest of Aranc",
        "Recteur de Saint-Michel d’Aranc": "Rector of Saint-Michel of Aranc",
        "Curé de Lacour": "Parish priest of Lacour",
    }[occ]
    en_put(rid, en_occ,
           f"{given} de Pingon is named in {year} as {en_occ.lower()}, in the list of rectors of the chapel of Saint-Michel of Aranc. The card is collated: the typescript gives the name, the year and the quality, without a filiation.",
           f"List of the rectors of Saint-Michel of Aranc, Pierre-Henri de Pingon, unpublished typescript, chap. III, p. 241. Collated: no kinship is drawn for want of an act.")


def enrich(data):
    ix = by_id(data)

    # children wiring
    for cid, parents in [
        ("charles-auguste-de-sales", ["louis-de-sales", "philiberte-pingon-sales"]),
        ("claude-marine-cusy", ["ayme", "suzanne-montmayeur"]),
        ("madeleine-ursuline-cusy", ["ayme", "suzanne-montmayeur"]),
        ("philibert-jumeau-1620", ["ayme", "suzanne-montmayeur"]),
        ("innocent-jumeau-1620", ["ayme", "suzanne-montmayeur"]),
        ("joseph-marie-vidomne", ["jacques-denis-vidomne", "marie-montmayeur-cusy"]),
        ("philibert-marthod", ["charles-emmanuel-pingon", "petronille-salins"]),
        ("catherine-visitandine-annecy", ["charles-emmanuel-pingon", "petronille-salins"]),
        ("antoine-bailli-tarentaise", ["philibert-marthod"]),
        ("charles-auguste-avocat-annecy", ["antoine-francois-annecy"]),
        ("francois-duines", ["antoine-francois-annecy"]),
        ("jean-francois-annecy-1663", ["antoine-francois-annecy"]),
        ("marguerite-seyssel", ["antoine-francois-annecy"]),
        ("philibert-balthazard", ["louis-prangin", "melchionne-luyrieu"]),
        ("balthazard-melchior", ["louis-prangin", "melchionne-luyrieu"]),
        ("joseph-pingon-rome-1678", ["victor-amedee-pingon", "barbe-salteur"]),
        ("charles-tonsure-1654", ["victor-amedee-pingon", "barbe-salteur"]),
        ("jacques-rhin-1672", ["victor-amedee-pingon", "barbe-salteur"]),
        ("isabelle-pingon-1682", ["victor-amedee-pingon", "barbe-salteur"]),
        ("pauline-pingon-1682", ["victor-amedee-pingon", "barbe-salteur"]),
        ("francois-eugene-saint-chef", ["louis-prangin-1634", "marguerite-armassieres"]),
        ("jeanne-reine-pingon", ["hiacynthe-sallenoves", "louise-malyvert"]),
        ("jean-baptiste-etrepigney", ["jean-pingon-dole", "claudine-coeur"]),
    ]:
        for pid in parents:
            if pid in ix:
                add_child(ix[pid], cid)

    # spouses
    claire = ix["claire-pingon-1637"]
    if "francois-de-clermont" not in claire.setdefault("spouses", []):
        claire["spouses"].append("francois-de-clermont")
    append_summary(claire, "Le tapuscrit de Pierre-Henri de Pingon, chapitre III, page 206, la dit quatrième fille de Victor-Amédée et épouse de François de Clermont, baron de Saint-Cassin, seigneur de Rubod. Leurs enfants sont cités au testament de 1682.")
    add_source(claire, cite("206"))

    # Dole parents on Jean-Baptiste: keep acte parents empty; add tradition parents without erasing acts of his own life
    jb = ix["jean-baptiste-etrepigney"]
    jb["parents"] = ["jean-pingon-dole", "claudine-coeur"]
    jb["parentLinks"] = [
        link("jean-pingon-dole", "tradition", cite("242") + " : Jean de Pingon et Claudine de Cœur, grands-parents de Claude-Antoine. Le lien vers Jean-Baptiste est celui du tapuscrit, en attendant un registre primaire."),
        link("claudine-coeur", "tradition", cite("242") + " : même lecture, mère Claudine de Cœur."),
    ]
    append_summary(jb, "Pierre-Henri de Pingon, dans le tapuscrit inédit, chapitre III, page 242, donne Jean de Pingon et Claudine de Cœur comme fondateurs de la souche de Dole et grands-parents de Claude-Antoine. Si Jean-Baptiste est leur fils, la cadette de Franche-Comté remonte d’une génération de plus. Les actes relus jusqu’ici nomment Jean-Baptiste père de Claude-Antoine, originel du Bugey, sans nommer ses propres parents. Les deux lectures restent côte à côte.")
    add_source(jb, cite("242"))

    # --- date reconciliations and enrichments ---
    h = ix["hiacynthe-sallenoves"]
    h.setdefault("aliases", [])
    if "Marie-François-Hyacinthe (Hiacynthe)" not in h["aliases"]:
        h["aliases"].append("Marie-François-Hyacinthe (Hiacynthe)")
    h["given"] = "Hyacinthe"
    h["birth"] = "1714"
    h["summary"] = h["summary"].replace(
        "Hyacinthe de Pingon, né en 1720 et mort en 1773",
        "Hyacinthe de Pingon, né en 1714 selon le tapuscrit de Pierre-Henri de Pingon, et mort en 1773",
    )
    h["dateNote"] = "Le tapuscrit le dit né en 1714 (47 ans en avril 1761). La fiche portait 1720 et le prénom composé Marie-François-Hyacinthe : cette date et ce prénom appartiennent à son frère, le chevalier de Malte, né à Annecy le 21 juillet 1720. L’ancienne lecture reste notée ici."
    h["dateDisplay"] = "né en 1714"
    append_summary(h, "Pierre-Henri de Pingon, tapuscrit inédit, chapitre III, pages 209 et 214, dit Hyacinthe né en 1714 : il a 47 ans en avril 1761. Par son mariage avec Louise-Catherine de Malyvert, il acquiert Sallenôves, Marlioz, Feuillasse, Mattegnin et Conflans. Physiocrate, il essaie le semoir dès 1753 ; il est conseiller de la noblesse du Pays de Gex le 31 mai 1763, et membre de la Société des Bons Amis. La correspondance avec Voltaire court les 22 mars, 28 mars, 3 avril, 5 avril et 31 mai 1761, puis le 25 septembre 1765, avec un pouvoir à Voltaire signé par la comtesse de Pingon et M. de Grilli. La fiche portait jusqu’ici 1720 et le prénom Marie-François-Hyacinthe : le tapuscrit rend cette date et ce prénom au frère, le chevalier de Malte.")
    add_source(h, cite("209–217"))

    m = ix["marie-hyacinthe-malte"]
    m["birth"] = "1720-07-21"
    m["dateDisplay"] = "né à Annecy le 21 juillet 1720"
    m["dateNote"] = "Né à Annecy le 21 juillet 1720, selon le tapuscrit, page 218. La fiche n’avait pas de naissance ; la date 1720 avait été portée sur Hyacinthe, l’époux de Malyvert."
    append_summary(m, "Pierre-Henri de Pingon, chapitre III, page 218, le dit né à Annecy le 21 juillet 1720. Il étudie au collège des jésuites de Valence, puis prend des leçons auprès de Jean-Jacques Rousseau à Chambéry en 1738–1739 : le livre de raison d’Antoine, au 15 mars 1739, note 50 livres payées par le marquis de Challes. Reçu chevalier de Malte, il est commandeur des Feuillets en 1767, puis des Échelles. En avril 1761, un membre de sa commanderie est à Maconnex, au Pays de Gex.")
    add_source(m, cite("214"))
    add_source(m, cite("218"))

    g = ix["gaspard-chanoine-lyon"]
    g["death"] = "1796-01-11"
    g["place"] = "Lyon → Marlioz"
    g["dateNote"] = "Naissance conservée : 6 février 1718, d’après Olivier. Le tapuscrit, page 218, écrit né à Annecy le 6 octobre 1718 : variante à vérifier sur le registre. Mort au château de Marlioz le 11 janvier 1796, âgé de 78 ans, selon le tapuscrit, page 230. La fiche disait « après 1790 »."
    g["dateDisplay"] = "† 11 janvier 1796"
    append_summary(g, "Pierre-Henri de Pingon, chapitre III, pages 218 à 230, suit sa carrière : lettres de naturalité (Archives du Rhône, E 2332, pièce 3), chanoine-comte de Lyon le 12 novembre 1742, grand-prêtre le 16 janvier 1776, chamarier en 1779, aumônier du roi de Sardaigne, pension sur Saint-Bénigne. En août 1786, lors de l’émeute des deux sous à Lyon, Gaspard et le chanoine de La Magdelaine persuadent les ouvriers en soie de rentrer paisiblement chez eux. Selon Pierre-Henri de Pingon, les chanoines-comtes exerçaient une sorte de patronage sur les pauvres et intercédaient pour les ouvriers en temps de crise. Beyssac le cite dans une loge. Il signe la protestation du 9 novembre 1790, tient un rôle dans la conspiration royaliste de Lyon, fuit le 16 décembre 1790 avec le comte de Rully, est arrêté à Belley, et arrive à Marlioz le 25 décembre 1790. Le 20 avril 1781, devant Me Dugueyt à Lyon, il reconnaît les Pingon de Dole et d’Aranc. Il meurt au château de Marlioz le 11 janvier 1796, âgé de 78 ans. Pour la naissance, Olivier donne le 6 février 1718 ; le tapuscrit donne le 6 octobre 1718. La date d’Olivier reste celle de la fiche, et la variante est une piste de registre.")
    add_source(g, cite("218–230"))
    add_source(g, "AD Rhône E 2332, pièce 3")
    add_source(g, "AD Rhône E3 9460, Me Dugueyt, 20 avril 1781")

    a = ix["aime-vincent"]
    a["death"] = "1820-04-09"
    a["dateNote"] = "Mort à Genève le 9 avril 1820, âgé de 72 ans, inhumé à Marlioz, selon le tapuscrit, pages 231 et 238. La fiche portait 1819, d’après Mareschal et l’A.N.D.S. Les deux lectures restent notées ; la date du tapuscrit est désormais celle du décès."
    a["dateDisplay"] = "† 9 avril 1820"
    a["summary"] = a["summary"].replace(
        "et meurt à Genève en 1819.",
        "et meurt à Genève le 9 avril 1820, selon le tapuscrit de Pierre-Henri de Pingon ; Mareschal et l’A.N.D.S. donnaient 1819.",
    )
    append_summary(a, "Pierre-Henri de Pingon, chapitre III, pages 225 à 231, le dit né au château de Feuillasse. Il vend Feuillasse et Matignin le 22 juin 1786, bâtit l’hôtel de Pingon au 14 rue Saint-Antoine à Chambéry, est arrêté le 12 septembre 1793 et libéré le 22 brumaire an III grâce aux témoignages des habitants de Marlioz, Chavannoz, Contamine et Savigny. Dénoncé pour avoir fait dire la messe chez lui, Aimé-Vincent est de nouveau arrêté, puis détenu à Paris, à La Grande Force, de 1798 à mars 1800, où le docteur Guillotin le soigne ; Aimé-Vincent trouve ses visites trop chères et ne lui fait guère confiance (lettre du 17 août 1799). Marie-Catherine de Montessus meurt à Fribourg. Il se remarie en 1802 avec Marie-Suzanne-Henriette de Benoist de la Prunarède, rachète Notre-Dame de l’Aumône à Rumilly en 1805–1808, et meurt à Genève le 9 avril 1820, âgé de 72 ans, inhumé à Marlioz. Mareschal et l’A.N.D.S. donnaient 1819 : cette lecture antérieure reste dans la note de date.")
    add_source(a, cite("225–231"))

    jfd = ix["jean-francois-dominique-cusy"]
    jfd["dateNote"] = "Naissance conservée : 1617, notice de maison. Le tapuscrit, page 189, écrit né à Cusy le 4 août 1627, tué au siège de Turin le 18 septembre 1641 : variante à vérifier. La mort en 1641 demeure."
    append_summary(jfd, "Pierre-Henri de Pingon, chapitre III, page 189, le dit né à Cusy le 4 août 1627 et tué au siège de Turin, dans la compagnie de Mont-Saint-Jean, le 18 septembre 1641. La fiche garde 1617 pour la naissance, lecture antérieure, et note 1627 comme variante à vérifier sur le registre. En 1641, 1627 donnerait quatorze ans, 1617 en donnerait vingt-quatre.")
    add_source(jfd, cite("189"))

    jj = ix["jean-julien"]
    jj["dateNote"] = "Naissance conservée : 19 novembre 1860, fichier Cultes des Archives nationales. Mort conservée : 1945, tombe et Geneawiki. Le tapuscrit, page 246, note 2, écrit né à Aranc le 15 novembre 1860, ordonné à Brou le 19 juin 1887, curé de Bény, mort le 20 septembre 1943 : variantes à vérifier sur l’état civil d’Aranc et de Bény."
    append_summary(jj, "Pierre-Henri de Pingon, chapitre III, page 246, note 2, le dit né à Aranc le 15 novembre 1860, ordonné prêtre en l’église de Brou à Bourg-en-Bresse le 19 juin 1887, curé de Bény, et mort le 20 septembre 1943 dans la 56e année de son sacerdoce. La fiche garde le 19 novembre 1860 du fichier Cultes et l’année 1945 de la tombe. Les dates du tapuscrit restent des pistes d’état civil.")
    add_source(jj, cite("246"))

    # other enrichments
    la = ix["louis-ange-pingon"]
    append_summary(la, "Pierre-Henri de Pingon, chapitre III, page 175, le dit seigneur de Premeysel et de Saint-Ange, époux en 1593 de Suzanne de Chavanes, fille de feu noble Philippe, seigneur de Reynex, et mort sans enfants. La fiche écrivait Chavannes et 1602 : les deux graphies et la mort sans postérité restent.")
    add_source(la, cite("175"))

    b = ix["berard"]
    append_summary(b, "Pierre-Henri de Pingon, chapitre III, pages 176 à 186, donne les commandements de son père, à Annecy puis pour ses études, Turin, 15 et 16 février 1580, et la réponse de Bérold. Le mariage du 30 avril 1585 avec Charlotte de Vautravers apporte La Cueille, Bonvillaret, Le Crest, Montfort, Verges et Domblans. Il fonde la chapelle des Capucins de Montmélian. En 1593, il reçoit à Cusy saint François de Sales et Antoine Favre. En 1610, il offre la maison « La Galerie », au faubourg de la Perrière à Annecy, pour le premier monastère de la Visitation. En juin 1616, les chapelles du Saint-Suaire et de Sainte-Catherine de Cusy sont unies.")
    add_source(b, cite("176–186"))

    ph = ix["philiberte-pingon-sales"]
    ph.setdefault("aliases", [])
    if "Claudine-Philiberte" not in ph["aliases"]:
        ph["aliases"].append("Claudine-Philiberte")
    append_summary(ph, "Le tapuscrit, pages 184–185 et 198, écrit Claudine-Philiberte, et Claude Philiberte sur le cartouche de 1603 au château de Thorens. Le mariage du 2 avril 1603 est célébré par saint François de Sales au château du Crest. Elle est la mère de Charles-Auguste de Sales, né le 1er janvier 1606.")
    add_source(ph, cite("184–185"))
    add_source(ph, cite("198"))

    ay = ix["ayme"]
    ay["death"] = "1649-05-26"
    append_summary(ay, "Pierre-Henri de Pingon, pages 188 à 190, le dit né au château du Crest. Il eut un moment la vocation de capucin, puis devint enseigne-colonel au régiment du comte de la Valdizère. Le 28 juin 1626, il achète les fiefs rière Cusy et la maison-forte des Clets, de noble Louis de Chevrier. Il a huit enfants et tient un Livre de raison. Il meurt le 26 mai 1649.")
    add_source(ay, cite("188–190"))

    js = ix["jacques-sylvestre-cusy"]
    append_summary(js, "Avec Claude-Eugène, il bâtit une chapelle près du Pont de Bange. Sur les rives du Chéran, on disait que les Charvet avaient trouvé de l’or dans la rivière et qu’ils faisaient passer de la fausse monnaie à Genève. Le 25 juillet 1651, en pleine foire de Cusy, les barons de Cusy, Jacques-Sylvestre et Claude-Eugène, font donner la bastonnade à l’avocat Charvet par leurs hommes d’armes ; le procès va au Sénat de Savoie. (Pierre-Henri de Pingon, tapuscrit, chap. III, p. 190-191, d’après Jean Vincent, L’or du Chéran, 1928, p. 17 et suiv., et l’abbé P. Martin, Revue savoisienne, 1913, p. 309-320.) Le 15 septembre 1689, Jacques-Sylvestre délivre le sauf-conduit pour son frère, visé à Brogny et Cruseilles le 20 septembre ; le 21 septembre, le marquis de Sales ordonne de garder Cusy et le Pont de Bange. Les sépultures de la chapelle sont détruites en 1886, lors de la reconstruction de l’église de Cusy.")
    add_source(js, cite("190–195"))
    add_source(js, cite("197"))

    ce = ix["claude-eugene-cusy"]
    append_summary(ce, "Pierre-Henri de Pingon, page 196, le dit membre de l’Académie d’Arles, chevalier des Abeilles, traducteur d’Hic Vita Mea, membre de l’Académie royale de Turin, ami de l’abbé de Saint-Réal. Testament du 31 mars 1694, codicille du 6 janvier 1699. L’arrêt de 1702 donne Cusy à Marie de Montmayeur, femme de Jacques-Denis de Vidomne de Saint-Ange.")
    add_source(ce, cite("196"))

    chem = ix["charles-emmanuel-pingon"]
    append_summary(chem, "Pierre-Henri de Pingon, page 199, le dit second de Dom Philippin lors du duel contre Créquy, entre Gières et Grenoble, en septembre 1598 (Guichenon, Savoie, p. 768). Il épouse en 1594 Pétronille de Salins, fille de Jean-François de Salins et de Louise de Rivoire, qui apporte Marthod et Cornillon. Outre Antoine-François, le tapuscrit lui donne Philibert, mort à Santhià, et Catherine, visitandine à Annecy.")
    add_source(chem, cite("199"))

    af = ix["antoine-francois-annecy"]
    af["birth"] = "vers 1600"
    append_summary(af, "Pierre-Henri de Pingon, pages 201–202, le dit cohéritier de Charles-Emmanuel, seigneur de Duines et de Marthod, fixé à Annecy avant 1630 (rôle du 14 juillet 1631), rue Saint-François et au domaine « aux vignes de Metz », près d’Annecy, maison à quatre tours d’angle. Il s’associe à l’exploitation des mines de l’apanage de Genevois-Nemours. Trois mariages, six filles, trois fils. Il meurt à Annecy le 16 septembre 1663, âgé de 63 ans, d’où la naissance vers 1600, et il est inhumé au tombeau des Pingon à Saint-Dominique d’Annecy.")
    add_source(af, cite("201–202"))

    lp = ix["louis-prangin"]
    append_summary(lp, "Pierre-Henri de Pingon, pages 203–204, date le contrat dotal au château de Cressieu du 3 janvier 1563 avec Melchionne de Luyrieu. La fiche garde le 15 janvier 1563 d’Ain Bugey Histoire : les deux dates restent côte à côte. Le partage du 20 octobre 1566 donne Pingon à Louis. Il est gentilhomme de la duchesse de Savoie et capitaine des ordonnances d’infanterie. Saint François de Sales lui écrit le 12 février 1598, pour l’affaire de la cloche de Thonon. Outre Antoine-Louis et François-Annet, le tapuscrit lui donne Philibert-Balthazard et Balthazard-Melchior.")
    add_source(lp, cite("203–204"))

    al = ix["antoine-louis-pingon"]
    append_summary(al, "Le 17 mai 1585, il fait un testament mutuel avec son frère Philibert-Balthazard. Des patentes ducales du 15 février 1596 lui donnent 1 050 ducatons. Il teste le 5 septembre 1622.")
    add_source(al, cite("205"))

    va = ix["victor-amedee-pingon"]
    va["birth"] = "1616-10-17"
    va["dateDisplay"] = "né le 17 octobre 1616"
    append_summary(va, "Pierre-Henri de Pingon, page 206, le dit né au château de Chambéry le 17 octobre 1616, filleul du prince Victor-Amédée de Savoie. Le tapuscrit lui donne sept fils et quatre filles. Son testament du 27 décembre 1682 est cassé par l’acte du 19 mai 1695 au profit de Louis de Pingon de Prangin. Le mémoire de Cusy, vers 1660, ne connaissait encore que six enfants.")
    add_source(va, cite("206"))

    fa = ix["francois-annet-prangin"]
    append_summary(fa, "Pierre-Henri de Pingon, page 207, le dit clerc du diocèse de Grenoble en mars 1589, recteur de la chapelle Saint-François en l’église de Lochieu, héritier de Prangin. Il épouse le 22 octobre 1598 Jeanne-Gabrielle de Salins, qui apporte la seigneurie de Salins en Tarentaise et l’hôtel de Salins à Moûtiers. À l’église de Lochieu, à gauche du portail, une pierre porte un blason martelé et la devise « SOLI DEO HONOR ET GLORIA ».")
    add_source(fa, cite("207"))

    ap = ix["antoine-pere-gaspard"]
    append_summary(ap, "Pierre-Henri de Pingon, page 208, le dit admis chanoine de Saint-Chef à six ans, preuves du 6 juin 1680, sur résignation de Pierre de Nevrieu, puis démission. Lieutenant en 1691, capitaine en 1694 au régiment de Thoy. Donataire universel de François de Pingon en 1712, il s’installe à Annecy à la fin de 1714. Le 19 décembre 1715, il adresse une requête aux syndics de la noblesse du Bugey. Il tient la maison-forte de Metz.")
    add_source(ap, cite("208"))

    ca = ix["claude-antoine-1698"]
    append_summary(ca, "Pierre-Henri de Pingon, page 242, le dit né à Étrepigney le 16 octobre 1698, juge châtelain de la prévôté d’Orchamps en 1747, procureur fiscal puis conseiller du roi de la ville et vicomté de Dole, pension viagère de 200 livres le 19 juillet 1766, mort le 1er novembre 1776. Une place de Dole a porté son nom. La fiche garde le baptême de 1698 et la mort « avant le 10 mai 1783 », tirés des actes relus. Le 16 octobre 1698 et le 1er novembre 1776 restent des pistes d’état civil de Dole.")
    add_source(ca, cite("242"))
    ca["dateNote"] = (ca.get("dateNote") or "") + " Le tapuscrit, page 242, donne la naissance le 16 octobre 1698 et la mort le 1er novembre 1776. La fiche conserve 1698 et « avant le 10 mai 1783 », lectures des actes relus. Piste d’état civil de Dole."

    aj = ix["anne-josephe-bietrix"]
    append_summary(aj, "Pierre-Henri de Pingon, page 243, la dit installée à Écully le 10 mars 1782, où elle achète pour 31 000 livres le domaine Péricaud de Gravillon.")
    add_source(aj, cite("243"))

    fm = ix["francoise-magdeleine-dole"]
    append_summary(fm, "Pierre-Henri de Pingon, pages 243 à 245, date le mariage du 11 mai 1783 à Écully ; l’acte relu porte le 10 mai 1783, date que la fiche conserve. Gaspard de Pingon, chanoine-comte de Lyon, négocie l’alliance. Le chanoine de Rully parraine leur deuxième fils le 22 juin 1786. Menacée le 26 juin 1791 à Écully, elle obtient gain de cause du Directoire du département. En 1799, la première communion secrète de Jean-Baptiste Vianney, futur curé d’Ars, a lieu dans la maison de la comtesse de Pingon. Le tapuscrit la dit morte presque subitement à Paris le 29 août 1829 ; la fiche garde 1829 et Le Port-Marly, lecture antérieure, et note Paris comme variante.")
    add_source(fm, cite("243–245"))

    cl = ix["clement"]
    cl["birth"] = "1888-06-13"
    cl["place"] = "Aranc"
    cl["dateDisplay"] = "né le 13 juin 1888"
    cl["dateNote"] = "La fiche n’avait pas de millésime propre. Né le 13 juin 1888 à Aranc, selon le tapuscrit, page 247. Prénoms ajoutés à la main en marge : Clément [Jean-Marie César] de Pingon. Les jugements de rectification mènent de cet acte jusqu’à Jean-Marie, né le 1er prairial an III. Fils de Jean-Aimé, né en 1854, mort en 1893. Père de Pierre-Joseph de Pingon (1922), de Colette Marie (1923) et de Maurice."
    append_summary(cl, "Pierre-Henri de Pingon, chapitre III, page 247, le dit né le 13 juin 1888 à Aranc. Une main a ajouté en marge les prénoms Jean-Marie César. Les jugements d’Annecy, Belley et Lyon rectifient les actes depuis Jean-Marie, né le 1er prairial an III.")
    add_source(cl, cite("247"))

    p = ix["pierre-1952"]
    p["given"] = "Pierre-Henri"
    p["birth"] = "1952-01-07"
    p["place"] = "Annecy"
    p.setdefault("aliases", [])
    if "Pierre" not in p["aliases"]:
        p["aliases"].append("Pierre")
    p["summary"] = p["summary"].replace(
        "Fils de Pierre-Joseph, Pierre de Pingon naît en janvier 1952.",
        "Fils de Pierre-Joseph de Pingon, Pierre-Henri de Pingon, dit Pierre, naît à Annecy le 7 janvier 1952.",
    )
    append_summary(p, "La note manuscrite au bas de la dernière page du tapuscrit, page [248], le nomme Pierre-Henri de Pingon, né le 7 janvier 1952 à Annecy, jumeau de Jean, diplômé de l’Institut d’études politiques d’Aix-en-Provence, major de la promotion 1974, docteur en droit de l’Université Paris I Panthéon-Sorbonne, conseil juridique, conseil fiscal et en droit des sociétés. Il est l’auteur du tapuscrit.")
    add_source(p, cite("[248]"))

    # dateAudit traces
    da = data.setdefault("dateAudit", {})
    refine = da.setdefault("refine", {})
    refine["hiacynthe-sallenoves"] = {
        "birth": "1714",
        "note": "Tapuscrit Pierre-Henri de Pingon, chap. III, p. 209 et 214 : né en 1714. Ancienne fiche : 1720 et Marie-François-Hyacinthe, reportés sur le frère de Malte.",
    }
    refine["marie-hyacinthe-malte"] = {
        "birth": "21 VII 1720",
        "note": "Tapuscrit, p. 218 : né à Annecy le 21 juillet 1720.",
    }
    refine["gaspard-chanoine-lyon"] = {
        "birth": "6 II 1718 conservé (Olivier) ; variante 6 X 1718 (tapuscrit p. 218)",
        "death": "11 I 1796 Marlioz",
        "note": "Mort ajoutée d’après le tapuscrit, p. 230. Naissance d’Olivier conservée ; 6 octobre 1718 à vérifier.",
    }
    refine["aime-vincent"] = {
        "death": "9 IV 1820 Genève, inhumé Marlioz",
        "note": "Tapuscrit, p. 231 et 238. Ancienne lecture 1819 (Mareschal / A.N.D.S.) conservée en note.",
    }
    refine["jean-francois-dominique-cusy"] = {
        "birth": "1617 conservé ; variante 4 VIII 1627 (tapuscrit p. 189)",
        "note": "Mort 18 IX 1641 au siège de Turin selon le tapuscrit. Naissance 1617 conservée en attendant le registre.",
    }
    refine["jean-julien"] = {
        "birth": "19 XI 1860 conservé (Cultes AN) ; variante 15 XI 1860 (tapuscrit p. 246)",
        "death": "1945 conservé ; variante 20 IX 1943 (tapuscrit)",
        "note": "Variantes à vérifier sur l’état civil d’Aranc et de Bény.",
    }
    places = da.setdefault("places", {})
    places["gaspard-chanoine-lyon"] = {
        "death": "château de Marlioz",
        "source": cite("230"),
    }
    places["aime-vincent"] = {
        "birth": "château de la Feuillasse (Gex), lieu dit",
        "death": "Genève, inhumé à Marlioz",
        "source": cite("231") + " ; ancienne notice †1819 Genève",
    }
    places["clement"] = {
        "birth": "Aranc",
        "source": cite("247"),
    }
    places["pierre-1952"] = {
        "birth": "Annecy",
        "source": cite("[248]"),
    }


def apply_en_updates(en, hashes, data):
    """Keep prior English notices and append the new paragraph."""
    ix = by_id(data)
    appendices = {
        "hiacynthe-sallenoves": "Pierre-Henri de Pingon, unpublished typescript, chapter III, pages 209 and 214, says Hyacinthe was born in 1714: he is 47 in April 1761. Through his marriage with Louise-Catherine de Malyvert he acquires Sallenôves, Marlioz, Feuillasse, Mattegnin and Conflans. A physiocrat, he tries the seed drill from 1753; he is counsellor of the nobility of the Pays de Gex on 31 May 1763, and a member of the Société des Bons Amis. The correspondence with Voltaire runs on 22 March, 28 March, 3 April, 5 April and 31 May 1761, then 25 September 1765, with a power to Voltaire signed by the countess of Pingon and M. de Grilli. The card formerly bore 1720 and the compound given name Marie-François-Hyacinthe: the typescript returns that date and that name to the brother, the Knight of Malta.",
        "marie-hyacinthe-malte": "Pierre-Henri de Pingon, chapter III, page 218, says he was born at Annecy on 21 July 1720. He studies at the Jesuit college of Valence, then takes lessons from Jean-Jacques Rousseau at Chambéry in 1738–1739: Antoine’s family book, on 15 March 1739, notes 50 livres paid through the marquis de Challes. Received as a Knight of Malta, he is commander of the Feuillets in 1767, then of Les Échelles. In April 1761 a member of his commandery is at Maconnex, in the Pays de Gex.",
        "gaspard-chanoine-lyon": "Pierre-Henri de Pingon, chapter III, pages 218 to 230, follows his career: letters of naturalization (Archives of the Rhône, E 2332, piece 3), canon-count of Lyon on 12 November 1742, grand-priest on 16 January 1776, chamarier in 1779, almoner of the king of Sardinia, pension on Saint-Bénigne. In August 1786, during the two-sous riot at Lyon, Gaspard and canon de La Magdelaine persuade the silk workers to go peacefully home. According to Pierre-Henri de Pingon, the canon-counts exercised a kind of patronage over the poor and intervened on behalf of the workers in times of crisis. Beyssac cites him in a lodge. He signs the protest of 9 November 1790, plays a part in the royalist conspiracy of Lyon, flees on 16 December 1790 with the count of Rully, is arrested at Belley, and arrives at Marlioz on 25 December 1790. On 20 April 1781, before Me Dugueyt at Lyon, he recognizes the Pingon of Dole and of Aranc. He dies at the castle of Marlioz on 11 January 1796, aged 78. For the birth, Olivier gives 6 February 1718; the typescript gives 6 October 1718. Olivier’s date remains that of the card, and the variant is a register lead.",
        "aime-vincent": "Pierre-Henri de Pingon, chapter III, pages 225 to 231, says he was born at the castle of Feuillasse. He sells Feuillasse and Matignin on 22 June 1786, builds the hôtel de Pingon at 14 rue Saint-Antoine in Chambéry, is arrested on 12 September 1793 and released on 22 Brumaire year III thanks to the testimony of the inhabitants of Marlioz, Chavannoz, Contamine and Savigny. Denounced for having Mass said in his home, Aimé-Vincent is arrested again, then held in Paris, at La Grande Force, from 1798 to March 1800, where Doctor Guillotin treats him; Aimé-Vincent finds his visits too expensive and has little trust in him (letter of 17 August 1799). Marie-Catherine de Montessus dies at Fribourg. He remarries in 1802 with Marie-Suzanne-Henriette de Benoist de la Prunarède, buys back Notre-Dame de l’Aumône at Rumilly in 1805–1808, and dies at Geneva on 9 April 1820, aged 72, buried at Marlioz. Mareschal and the A.N.D.S. gave 1819: that former reading remains in the date note.",
        "jean-francois-dominique-cusy": "Pierre-Henri de Pingon, chapter III, page 189, says he was born at Cusy on 4 August 1627 and killed at the siege of Turin, in the company of Mont-Saint-Jean, on 18 September 1641. The card keeps 1617 for the birth, the former reading, and notes 1627 as a variant to check on the register. In 1641, 1627 would give fourteen years, 1617 would give twenty-four.",
        "jean-julien": "Pierre-Henri de Pingon, chapter III, page 246, note 2, says he was born at Aranc on 15 November 1860, ordained priest in the church of Brou at Bourg-en-Bresse on 19 June 1887, parish priest of Bény, and dead on 20 September 1943 in the 56th year of his priesthood. The card keeps 19 November 1860 from the Cultes file and the year 1945 from the tomb. The dates of the typescript remain civil-status leads.",
        "louis-ange-pingon": "Pierre-Henri de Pingon, chapter III, page 175, calls him lord of Premeysel and of Saint-Ange, husband in 1593 of Suzanne de Chavanes, daughter of the late noble Philippe, lord of Reynex, and dead without children. The card wrote Chavannes and 1602: both spellings and the death without issue remain.",
        "berard": "Pierre-Henri de Pingon, chapter III, pages 176 to 186, gives his father’s commands, at Annecy then for his studies, Turin, 15 and 16 February 1580, and Bérold’s reply. The marriage of 30 April 1585 brings La Cueille, Bonvillaret, Le Crest, Montfort, Verges and Domblans. He founds the chapel of the Capuchins of Montmélian. In 1593 he receives at Cusy Saint Francis de Sales and Antoine Favre. In 1610 he offers the house « La Galerie », in the faubourg of La Perrière at Annecy, for the first monastery of the Visitation. In June 1616 the chapels of the Holy Shroud and of Saint Catherine of Cusy are united.",
        "philiberte-pingon-sales": "The typescript, pages 184–185 and 198, writes Claudine-Philiberte, and Claude Philiberte on the cartouche of 1603 at the castle of Thorens. The marriage of 2 April 1603 is celebrated by Saint Francis de Sales at the castle of Le Crest. She is the mother of Charles-Auguste de Sales, born on 1 January 1606.",
        "ayme": "Pierre-Henri de Pingon, pages 188 to 190, says he was born at the castle of Le Crest. He once had the vocation of a Capuchin, then became ensign-colonel in the regiment of the count of La Valdizère. On 28 June 1626 he buys the fiefs about Cusy and the fortified house of Les Clets, from noble Louis de Chevrier. He has eight children and keeps a family book. He dies on 26 May 1649.",
        "jacques-sylvestre-cusy": "With Claude-Eugène he builds a chapel near the Pont de Bange. On the banks of the Chéran, people said that the Charvets had found gold in the river and were passing counterfeit money at Geneva. On 25 July 1651, in the middle of the fair at Cusy, the barons of Cusy, Jacques-Sylvestre and Claude-Eugène, have the lawyer Charvet beaten with a stick by their men-at-arms; the suit goes to the Senate of Savoy. (Pierre-Henri de Pingon, typescript, chap. III, pp. 190-191, following Jean Vincent, L’or du Chéran, 1928, p. 17 ff., and Abbé P. Martin, Revue savoisienne, 1913, pp. 309-320.) On 15 September 1689 Jacques-Sylvestre issues the safe-conduct for his brother, visaed at Brogny and Cruseilles on 20 September; on 21 September the marquis de Sales orders Cusy and the Pont de Bange to be held. The burials of the chapel are destroyed in 1886, when the church of Cusy is rebuilt.",
        "claude-eugene-cusy": "Pierre-Henri de Pingon, page 196, calls him a member of the Academy of Arles, knight of the Bees, translator of Hic Vita Mea, member of the Royal Academy of Turin, friend of the abbé de Saint-Réal. Will of 31 March 1694, codicil of 6 January 1699. The ruling of 1702 gives Cusy to Marie de Montmayeur, wife of Jacques-Denis de Vidomne de Saint-Ange.",
        "charles-emmanuel-pingon": "Pierre-Henri de Pingon, page 199, calls him second of Dom Philippin in the duel against Créquy, between Gières and Grenoble, in September 1598 (Guichenon, Savoy, p. 768). He marries in 1594 Pétronille de Salins, daughter of Jean-François de Salins and of Louise de Rivoire, who brings Marthod and Cornillon. Besides Antoine-François, the typescript gives him Philibert, dead at Santhià, and Catherine, Visitandine at Annecy.",
        "antoine-francois-annecy": "Pierre-Henri de Pingon, pages 201–202, calls him co-heir of Charles-Emmanuel, lord of Duines and of Marthod, settled at Annecy before 1630 (roll of 14 July 1631), rue Saint-François and at the estate « aux vignes de Metz », near Annecy, a house with four corner towers. He joins the working of the mines of the apanage of Genevois-Nemours. Three marriages, six daughters, three sons. He dies at Annecy on 16 September 1663, aged 63, whence the birth about 1600, and is buried in the Pingon tomb at Saint-Dominique of Annecy.",
        "louis-prangin": "Pierre-Henri de Pingon, pages 203–204, dates the dotal contract at the castle of Cressieu to 3 January 1563 with Melchionne de Luyrieu. The card keeps 15 January 1563 from Ain Bugey Histoire: both dates remain side by side. The partition of 20 October 1566 gives Pingon to Louis. He is a gentleman of the duchess of Savoy and captain of the infantry ordinances. Saint Francis de Sales writes to him on 12 February 1598, for the affair of the bell of Thonon. Besides Antoine-Louis and François-Annet, the typescript gives him Philibert-Balthazard and Balthazard-Melchior.",
        "antoine-louis-pingon": "On 17 May 1585 he makes a mutual will with his brother Philibert-Balthazard. Ducal letters of 15 February 1596 give him 1,050 ducatons. He makes his will on 5 September 1622.",
        "victor-amedee-pingon": "Pierre-Henri de Pingon, page 206, says he was born at the castle of Chambéry on 17 October 1616, godson of prince Victor-Amédée of Savoy. The typescript gives him seven sons and four daughters. His will of 27 December 1682 is cancelled by the act of 19 May 1695 in favour of Louis de Pingon of Prangin. The Cusy memoir, about 1660, still knew only six children.",
        "francois-annet-prangin": "Pierre-Henri de Pingon, page 207, calls him a clerk of the diocese of Grenoble in March 1589, rector of the chapel of Saint-François in the church of Lochieu, heir of Prangin. He marries on 22 October 1598 Jeanne-Gabrielle de Salins, who brings the lordship of Salins in Tarentaise and the hôtel de Salins at Moûtiers. At the church of Lochieu, to the left of the portal, a stone bears a hammered shield and the motto « SOLI DEO HONOR ET GLORIA ».",
        "antoine-pere-gaspard": "Pierre-Henri de Pingon, page 208, says he was admitted canon of Saint-Chef at six, proofs of 6 June 1680, on the resignation of Pierre de Nevrieu, then resignation. Lieutenant in 1691, captain in 1694 in the regiment of Thoy. Universal donee of François de Pingon in 1712, he settles at Annecy at the end of 1714. On 19 December 1715 he addresses a request to the syndics of the nobility of the Bugey. He holds the fortified house of Metz.",
        "claude-antoine-1698": "Pierre-Henri de Pingon, page 242, says he was born at Étrepigney on 16 October 1698, castellan judge of the prévôté of Orchamps in 1747, fiscal prosecutor then counsellor of the king of the town and viscounty of Dole, life pension of 200 livres on 19 July 1766, dead on 1 November 1776. A square of Dole bore his name. The card keeps the baptism of 1698 and the death « before 10 May 1783 », drawn from the reread acts. 16 October 1698 and 1 November 1776 remain civil-status leads for Dole.",
        "anne-josephe-bietrix": "Pierre-Henri de Pingon, page 243, says she settled at Écully on 10 March 1782, where she buys for 31,000 livres the estate Péricaud de Gravillon.",
        "francoise-magdeleine-dole": "Pierre-Henri de Pingon, pages 243 to 245, dates the marriage to 11 May 1783 at Écully; the reread act bears 10 May 1783, the date the card keeps. Gaspard de Pingon, canon-count of Lyon, negotiates the alliance. The canon of Rully godfathers their second son on 22 June 1786. Threatened on 26 June 1791 at Écully, she obtains satisfaction from the Directory of the department. In 1799 the secret first communion of Jean-Baptiste Vianney, future Curé of Ars, takes place in the house of the countess of Pingon. The typescript says she died almost suddenly at Paris on 29 August 1829; the card keeps 1829 and Le Port-Marly, the former reading, and notes Paris as a variant.",
        "clement": "Pierre-Henri de Pingon, chapter III, page 247, says he was born on 13 June 1888 at Aranc. A hand added in the margin the given names Jean-Marie César. The judgments of Annecy, Belley and Lyon rectify the acts from Jean-Marie, born on 1 Prairial year III.",
        "pierre-1952": "The handwritten note at the foot of the last page of the typescript, page [248], names him Pierre-Henri de Pingon, born on 7 January 1952 at Annecy, twin of Jean, graduate of the Institut d’études politiques of Aix-en-Provence, first of the class of 1974, doctor of law of the University Paris I Panthéon-Sorbonne, legal, tax and company-law counsel. He is the author of the typescript.",
        "jean-baptiste-etrepigney": "Pierre-Henri de Pingon, in the unpublished typescript, chapter III, page 242, gives Jean de Pingon and Claudine de Cœur as founders of the stem of Dole and grandparents of Claude-Antoine. If Jean-Baptiste is their son, the cadet line of Franche-Comté goes back one generation more. The acts reread so far name Jean-Baptiste father of Claude-Antoine, a native of the Bugey, without naming his own parents. Both readings remain side by side.",
        "claire-pingon-1637": "The typescript of Pierre-Henri de Pingon, chapter III, page 206, calls her the fourth daughter of Victor-Amédée and wife of François de Clermont, baron of Saint-Cassin, lord of Rubod. Their children are cited in the will of 1682.",
    }
    date_notes = {
        "hiacynthe-sallenoves": "The typescript says born in 1714 (aged 47 in April 1761). The card bore 1720 and the compound given name Marie-François-Hyacinthe: that date and that name belong to his brother, the Knight of Malta, born at Annecy on 21 July 1720. The former reading remains noted here.",
        "marie-hyacinthe-malte": "Born at Annecy on 21 July 1720, according to the typescript, page 218. The card had no birth; the date 1720 had been placed on Hyacinthe, the husband of Malyvert.",
        "gaspard-chanoine-lyon": "Birth kept: 6 February 1718, according to Olivier. The typescript, page 218, writes born at Annecy on 6 October 1718: a variant to check on the register. Died at the castle of Marlioz on 11 January 1796, aged 78, according to the typescript, page 230. The card said after 1790.",
        "aime-vincent": "Died at Geneva on 9 April 1820, aged 72, buried at Marlioz, according to the typescript, pages 231 and 238. The card bore 1819, from Mareschal and the A.N.D.S. Both readings remain noted; the date of the typescript is now that of the death.",
        "jean-francois-dominique-cusy": "Birth kept: 1617, house notice. The typescript, page 189, writes born at Cusy on 4 August 1627, killed at the siege of Turin on 18 September 1641: variant to check. Death in 1641 remains.",
        "jean-julien": "Birth kept: 19 November 1860, Cultes file of the Archives nationales. Death kept: 1945, tomb and Geneawiki. The typescript, page 246, note 2, writes born at Aranc on 15 November 1860, ordained at Brou on 19 June 1887, parish priest of Bény, dead on 20 September 1943: variants to check on the civil registers of Aranc and of Bény.",
        "claude-antoine-1698": None,
        "clement": "The card had no year of its own. Born on 13 June 1888 at Aranc, according to the typescript, page 247. Given names added by hand in the margin: Clément [Jean-Marie César] de Pingon. The rectification judgments run from this act to Jean-Marie, born on 1 Prairial year III.",
    }

    for pid, extra in appendices.items():
        dest = en.setdefault(pid, {})
        old = (dest.get("summary") or "").rstrip()
        if pid == "hiacynthe-sallenoves":
            old = old.replace(
                "born in 1720 and died in 1773",
                "born in 1714 according to the unpublished typescript of Pierre-Henri de Pingon, and died in 1773",
            )
        if pid == "aime-vincent" and "1819" in old and "1820" not in old:
            old = old.replace("1819", "1820, according to the typescript; the former reading was 1819")
        if pid == "pierre-1952":
            old = old.replace(
                "He is the son of Pierre-Joseph, born in January 1952.",
                "He is the son of Pierre-Joseph de Pingon. Pierre-Henri de Pingon, called Pierre, is born at Annecy on 7 January 1952.",
            )
        if extra not in old:
            dest["summary"] = (old + "\n\n" + extra).strip() if old else extra
        else:
            dest["summary"] = old
        person = ix[pid]
        if person.get("dateNote"):
            note = date_notes.get(pid)
            if note:
                dest["dateNote"] = note
            elif not dest.get("dateNote"):
                dest["dateNote"] = person["dateNote"]
        for field in ("summary", "occupation", "dateNote"):
            text = (person.get(field) or "").strip()
            if text:
                hashes[f"{pid}.{field}"] = sha(text)
                if not (dest.get(field) or "").strip() and field != "summary":
                    # occupation unchanged: keep existing English
                    pass

    # claude-antoine dateNote is a French update of an existing note
    ca = ix["claude-antoine-1698"]
    en.setdefault("claude-antoine-1698", {})["dateNote"] = (
        "Baptized in 1698 at Étrepigney. Married at Dole on 19 February 1754 with Anne-Josèphe de Biétrix. "
        "The act of Écully of 10 May 1783 already calls him late. No reread piece here gave the year 1776. "
        "The typescript, page 242, gives the birth on 16 October 1698 and the death on 1 November 1776. "
        "The card keeps 1698 and « before 10 May 1783 », readings of the reread acts. Civil-status lead for Dole."
    )
    hashes["claude-antoine-1698.dateNote"] = sha(ca["dateNote"])

    for pid, row in EN.items():
        en[pid] = row
        person = ix[pid]
        for field in ("summary", "occupation", "dateNote"):
            text = (person.get(field) or "").strip()
            if text:
                hashes[f"{pid}.{field}"] = sha(text)


def main():
    data = json.loads(FAMILY.read_text(encoding="utf-8"))
    existing = {p["id"] for p in data["people"]}
    added = []
    for rec in NEW:
        if rec["id"] in existing:
            raise SystemExit(f"duplicate id {rec['id']}")
        data["people"].append(rec)
        added.append(rec["id"])
        existing.add(rec["id"])

    enrich(data)
    data["meta"]["peopleCount"] = len(data["people"])
    data["meta"]["updated"] = "2026-12-25"
    srcs = data["meta"].setdefault("sources", [])
    cite_meta = "Pierre-Henri de Pingon, tapuscrit inédit, chap. III, pp. 175–[248]"
    if cite_meta not in srcs:
        srcs.append(cite_meta)

    # branch note: continuity now to 1820
    for br in data["branches"]:
        if br["id"] == "savoy":
            old = br["note"]
            if "1819" in old:
                br["note"] = old.replace("jusqu’en 1819", "jusqu’en 1820")
            break

    FAMILY.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    en = json.loads(EN_PEOPLE.read_text(encoding="utf-8"))
    hashes = json.loads(HASHES.read_text(encoding="utf-8"))
    apply_en_updates(en, hashes, data)
    # branch hash
    for br in data["branches"]:
        if br["id"] == "savoy":
            hashes["branch.savoy.note"] = sha(br["note"])
            en.setdefault("_branches", {}).setdefault("savoy", {})
            note_en = en["_branches"]["savoy"].get("note") or ""
            if "1819" in note_en:
                en["_branches"]["savoy"]["note"] = note_en.replace("1819", "1820")
            elif "1820" not in note_en and note_en:
                en["_branches"]["savoy"]["note"] = note_en.replace("1819", "1820")
    EN_PEOPLE.write_text(json.dumps(en, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    HASHES.write_text(json.dumps(hashes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"added {len(added)} people; peopleCount {data['meta']['peopleCount']}")
    print("ids:", ", ".join(added))


if __name__ == "__main__":
    main()

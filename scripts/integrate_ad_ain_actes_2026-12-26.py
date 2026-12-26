#!/usr/bin/env python3
"""Add the AD Ain acts of 1677, 1705, 1725 and 1729 to data/family.json."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FAMILY = ROOT / "data" / "family.json"
EN_PEOPLE = ROOT / "locales" / "en" / "people.json"
HASHES = ROOT / "locales" / "en" / "hashes.json"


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


def add_source(person, src):
    srcs = person.setdefault("sources", [])
    if src not in srcs:
        srcs.append(src)


def add_media(person, item):
    media = person.setdefault("media", [])
    if not any(m.get("src") == item["src"] for m in media):
        media.append(item)


SRC_VIEU = {
    "label": "Archives de l’Ain, Vieu-d’Izenave, LOT114983, vue 36, mariage du 18 juin 1725",
    "url": "https://www.archives.ain.fr/ark:/22231/vta46a03de0ac2b18b4",
}
SRC_1729 = {
    "label": "Archives de l’Ain, Aranc, LOT2496, vue 20, baptême du 1er juin 1729",
    "url": "https://www.archives.ain.fr/ark:/22231/vtae93f69dcef4ee6e9",
}
SRC_1705 = {
    "label": "Archives de l’Ain, Aranc, LOT2489, vue 6, sépulture des 24–25 octobre 1705",
    "url": "https://www.archives.ain.fr/ark:/22231/vta445ffd009add2bcb",
}
SRC_1677 = {
    "label": "Archives de l’Ain, Aranc, LOT2476, vue 35, mariage du 6 août 1677",
    "url": "https://www.archives.ain.fr/ark:/22231/vtac24ca80da0342c94",
}

MEDIA_VIEU = {
    "src": "pieces/vieu-1725-joseph-mollie.png",
    "caption": "Mariage de Joseph Pingon et de Thérèse Mollie, Vieu-d’Izenave, 18 juin 1725",
    "credit": "Archives de l’Ain, LOT114983, vue 36",
    "url": "https://www.archives.ain.fr/ark:/22231/vta46a03de0ac2b18b4",
}
MEDIA_1729 = {
    "src": "pieces/aranc-1729-pingon.png",
    "caption": "Baptême de Claude François, fils de Joseph Pingon, maréchal-ferrant, et d’Anne Roland, Aranc, 1er juin 1729",
    "credit": "Archives de l’Ain, LOT2496, vue 20",
    "url": "https://www.archives.ain.fr/ark:/22231/vtae93f69dcef4ee6e9",
}
MEDIA_1705 = {
    "src": "pieces/aranc-1705-pingon.png",
    "caption": "Sépulture de Philippe Blanc, Aranc, 25 octobre 1705, signée Pingon, prêtre",
    "credit": "Archives de l’Ain, LOT2489, vue 6",
    "url": "https://www.archives.ain.fr/ark:/22231/vta445ffd009add2bcb",
}
MEDIA_1677 = {
    "src": "pieces/aranc-1677-jeanne-pingon.png",
    "caption": "Mariage de Claude Neysellon et de Claude Pouget, Aranc, 6 août 1677 ; la mère du marié est Jeanne Pingon",
    "credit": "Archives de l’Ain, LOT2476, vue 35",
    "url": "https://www.archives.ain.fr/ark:/22231/vtac24ca80da0342c94",
}

NEW = [
    P(
        id="joseph-marechal-aranc-1729",
        given="Joseph",
        family="Pingon",
        particle="de",
        dateDisplay="attesté le 1er juin 1729",
        dateNote="Baptême de son fils Claude François, Aranc, 1er juin 1729. Archives de l’Ain, LOT2496, vue 20. Distinct de Joseph, marchand, époux de Thérèse Mollie.",
        layoutYear=1729,
        place="Aranc",
        sex="M",
        branch="collateral",
        occupation="Maréchal-ferrant d’Aranc",
        summary="Le 1er juin 1729, à Aranc, le registre nomme Joseph Pingon, maréchal-ferrant d’Aranc, époux d’Anne Roland. Leur fils Claude François est baptisé ce jour-là. Ce Joseph n’est pas Joseph, marchand, qui épouse Thérèse Mollie à Vieu-d’Izenave le 18 juin 1725. Les deux ménages vivent alors au même village, et chacun a un fils nommé Claude François.",
        tags=["1729", "Aranc", "maréchal-ferrant", "homonyme"],
        spouses=["anne-roland"],
        children=["claude-francois-marechal-1729"],
        sources=[SRC_1729, "pieces/aranc-1729-pingon.png"],
        media=[MEDIA_1729],
    ),
    P(
        id="anne-roland",
        given="Anne",
        family="Roland",
        dateDisplay="attestée le 1er juin 1729",
        dateNote="Nommée au baptême de son fils Claude François, Aranc, 1er juin 1729.",
        layoutYear=1729,
        place="Aranc",
        sex="F",
        branch="collateral",
        occupation="Épouse de Joseph Pingon, maréchal-ferrant",
        summary="Anne Roland est, le 1er juin 1729, l’épouse de Joseph Pingon, maréchal-ferrant d’Aranc. Le registre les dit mariés. Leur fils Claude François est baptisé ce jour-là. Elle n’est pas Thérèse Mollie.",
        tags=["1729", "Aranc"],
        spouses=["joseph-marechal-aranc-1729"],
        children=["claude-francois-marechal-1729"],
        sources=[SRC_1729],
        arms=[],
    ),
    P(
        id="claude-francois-marechal-1729",
        given="Claude François",
        family="Pingon",
        particle="de",
        birth="1729-06-01",
        dateDisplay="baptisé le 1er juin 1729",
        dateNote="Baptême à Aranc, 1er juin 1729, Archives de l’Ain, LOT2496, vue 20. Homonyme du cultivateur Claude François, 1729–1799.",
        layoutYear=1729,
        place="Aranc",
        sex="M",
        branch="collateral",
        occupation="",
        summary="Claude François de Pingon est baptisé à Aranc le 1er juin 1729. Le registre le dit fils de Joseph Pingon, maréchal-ferrant d’Aranc, et d’Anne Roland, mariés. Le parrain est François Bozon ; la marraine, Claudine Bernard Besson. Il ne se confond pas avec Claude François, 1729–1799, que les arbres colligés font fils de Joseph, marchand, et de Thérèse Mollie.",
        tags=["1729", "Aranc", "homonyme"],
        parents=["joseph-marechal-aranc-1729", "anne-roland"],
        parentLinks=[
            link("joseph-marechal-aranc-1729", "acte", "Baptême d’Aranc, 1er juin 1729 : fils de Joseph Pingon, maréchal-ferrant, et d’Anne Roland."),
            link("anne-roland", "acte", "Baptême d’Aranc, 1er juin 1729 : mère Anne Roland."),
        ],
        sources=[SRC_1729, "pieces/aranc-1729-pingon.png"],
        media=[MEDIA_1729],
    ),
    P(
        id="jeanne-pingon-neysellon",
        given="Jeanne",
        family="Pingon",
        particle="de",
        dateDisplay="attestée avant 1677",
        dateNote="Nommée mère de Claude Neysellon au mariage du 6 août 1677, Aranc, LOT2476, vue 35. Pas de millésime propre.",
        layoutYear=1650,
        place="Aranc",
        sex="F",
        branch="collateral",
        occupation="",
        summary="Jeanne de Pingon est, au mariage du 6 août 1677 à Aranc, la mère de Claude Neysellon, laboureur d’Aranc, veuf, qui épouse Claude Pouget. Le père du marié est Claude Neysellon, laboureur du même lieu. L’acte ne nomme pas les parents de Jeanne, et il ne la rattache à aucune autre branche.",
        tags=["1677", "Aranc"],
        spouses=["claude-neysellon-pere"],
        children=["claude-neysellon-1677"],
        sources=[SRC_1677, "pieces/aranc-1677-jeanne-pingon.png"],
        media=[MEDIA_1677],
    ),
    P(
        id="claude-neysellon-pere",
        given="Claude",
        family="Neysellon",
        dateDisplay="attesté en 1677",
        dateNote="Nommé père de Claude Neysellon au mariage du 6 août 1677, Aranc.",
        layoutYear=1650,
        place="Aranc",
        sex="M",
        branch="collateral",
        occupation="Laboureur d’Aranc",
        summary="Claude Neysellon, laboureur d’Aranc, est le père de Claude Neysellon, veuf, qui épouse Claude Pouget le 6 août 1677. L’acte nomme pour mère Jeanne Pingon.",
        tags=["1677", "Aranc"],
        spouses=["jeanne-pingon-neysellon"],
        children=["claude-neysellon-1677"],
        sources=[SRC_1677],
        arms=[],
    ),
    P(
        id="claude-neysellon-1677",
        given="Claude",
        family="Neysellon",
        dateDisplay="marié le 6 août 1677",
        dateNote="Mariage à Aranc, 6 août 1677, Archives de l’Ain, LOT2476, vue 35.",
        layoutYear=1677,
        place="Aranc",
        sex="M",
        branch="collateral",
        occupation="Laboureur d’Aranc",
        summary="Claude Neysellon, laboureur d’Aranc, veuf, épouse Claude Pouget le 6 août 1677 à Aranc. L’acte le dit fils de Claude Neysellon, laboureur du même lieu, et de Jeanne Pingon.",
        tags=["1677", "Aranc"],
        parents=["claude-neysellon-pere", "jeanne-pingon-neysellon"],
        spouses=["claude-pouget-1677"],
        parentLinks=[
            link("claude-neysellon-pere", "acte", "Mariage d’Aranc, 6 août 1677 : fils de Claude Neysellon, laboureur d’Aranc."),
            link("jeanne-pingon-neysellon", "acte", "Mariage d’Aranc, 6 août 1677 : fils de Jeanne Pingon."),
        ],
        sources=[SRC_1677, "pieces/aranc-1677-jeanne-pingon.png"],
        arms=[],
    ),
    P(
        id="claude-pouget-1677",
        given="Claude",
        family="Pouget",
        dateDisplay="mariée le 6 août 1677",
        dateNote="Mariage à Aranc, 6 août 1677, avec Claude Neysellon.",
        layoutYear=1677,
        place="Aranc",
        sex="F",
        branch="collateral",
        occupation="",
        summary="Claude Pouget épouse, le 6 août 1677 à Aranc, Claude Neysellon, laboureur d’Aranc, veuf, fils de Claude Neysellon et de Jeanne Pingon.",
        tags=["1677", "Aranc"],
        spouses=["claude-neysellon-1677"],
        sources=[SRC_1677],
        arms=[],
    ),
    P(
        id="pingon-pretre-aranc-1705",
        given="N.",
        family="Pingon",
        particle="de",
        dateDisplay="octobre 1705",
        dateNote="Signe Pingon, prêtre, à Aranc, sépulture des 24–25 octobre 1705, LOT2489, vue 6. Prénom non écrit.",
        layoutYear=1705,
        place="Aranc",
        sex="M",
        branch="collateral",
        occupation="Prêtre à Aranc (octobre 1705)",
        summary="En octobre 1705, à Aranc, un Pingon, prêtre, ensevelit Philippe, fils d’Antoine Blanc et de Denise Goyet, de Rougemont, âgé d’un an. L’acte est signé Pingon, prêtre ; le prénom n’est pas écrit. On ne le fond ni avec Antoine, né en 1680, plus tard vicaire de Corlier, ni avec François et Antoine, recteurs de Saint-Michel en 1709, ni avec Benoît, curé en 1661.",
        tags=["1705", "Aranc", "prêtre"],
        sources=[SRC_1705, "pieces/aranc-1705-pingon.png"],
        media=[MEDIA_1705],
    ),
]

EN = {
    "joseph-marechal-aranc-1729": {
        "occupation": "Farrier of Aranc",
        "summary": "On 1 June 1729, at Aranc, the register names Joseph Pingon, farrier of Aranc, husband of Anne Roland. Their son Claude François is baptized that day. This Joseph is not Joseph, merchant, who marries Thérèse Mollie at Vieu-d’Izenave on 18 June 1725. The two households then live in the same village, and each has a son named Claude François.",
        "dateNote": "Baptism of his son Claude François, Aranc, 1 June 1729. Archives of the Ain, LOT2496, view 20. Distinct from Joseph, merchant, husband of Thérèse Mollie.",
    },
    "anne-roland": {
        "occupation": "Wife of Joseph Pingon, farrier",
        "summary": "Anne Roland is, on 1 June 1729, the wife of Joseph Pingon, farrier of Aranc. The register calls them married. Their son Claude François is baptized that day. She is not Thérèse Mollie.",
        "dateNote": "Named at the baptism of her son Claude François, Aranc, 1 June 1729.",
    },
    "claude-francois-marechal-1729": {
        "occupation": "",
        "summary": "Claude François de Pingon is baptized at Aranc on 1 June 1729. The register calls him son of Joseph Pingon, farrier of Aranc, and of Anne Roland, a married couple. The godfather is François Bozon; the godmother, Claudine Bernard Besson. He is not the same man as Claude François, 1729–1799, whom the collated trees make son of Joseph, merchant, and of Thérèse Mollie.",
        "dateNote": "Baptized at Aranc on 1 June 1729, Archives of the Ain, LOT2496, view 20. Namesake of the farmer Claude François, 1729–1799.",
    },
    "jeanne-pingon-neysellon": {
        "occupation": "",
        "summary": "Jeanne de Pingon is, at the marriage of 6 August 1677 at Aranc, the mother of Claude Neysellon, ploughman of Aranc, widower, who marries Claude Pouget. The groom’s father is Claude Neysellon, ploughman of the same place. The act does not name Jeanne’s parents, and it does not attach her to any other branch.",
        "dateNote": "Named as mother of Claude Neysellon at the marriage of 6 August 1677, Aranc, LOT2476, view 35. No year of her own.",
    },
    "claude-neysellon-pere": {
        "occupation": "Ploughman of Aranc",
        "summary": "Claude Neysellon, ploughman of Aranc, is the father of Claude Neysellon, widower, who marries Claude Pouget on 6 August 1677. The act names Jeanne Pingon as mother.",
        "dateNote": "Named as father of Claude Neysellon at the marriage of 6 August 1677, Aranc.",
    },
    "claude-neysellon-1677": {
        "occupation": "Ploughman of Aranc",
        "summary": "Claude Neysellon, ploughman of Aranc, widower, marries Claude Pouget on 6 August 1677 at Aranc. The act calls him son of Claude Neysellon, ploughman of the same place, and of Jeanne Pingon.",
        "dateNote": "Marriage at Aranc, 6 August 1677, Archives of the Ain, LOT2476, view 35.",
    },
    "claude-pouget-1677": {
        "occupation": "",
        "summary": "Claude Pouget marries, on 6 August 1677 at Aranc, Claude Neysellon, ploughman of Aranc, widower, son of Claude Neysellon and of Jeanne Pingon.",
        "dateNote": "Marriage at Aranc, 6 August 1677, with Claude Neysellon.",
    },
    "pingon-pretre-aranc-1705": {
        "occupation": "Priest at Aranc (October 1705)",
        "summary": "In October 1705, at Aranc, a Pingon, priest, buries Philippe, son of Antoine Blanc and of Denise Goyet, of Rougemont, aged one year. The act is signed Pingon, priest; the given name is not written. He is not merged with Antoine, born in 1680, later vicar of Corlier, nor with François and Antoine, rectors of Saint-Michel in 1709, nor with Benoît, parish priest in 1661.",
        "dateNote": "Signs Pingon, priest, at Aranc, burial of 24–25 October 1705, LOT2489, view 6. Given name not written.",
    },
}


def main():
    data = json.loads(FAMILY.read_text(encoding="utf-8"))
    ix = {p["id"]: p for p in data["people"]}
    for rec in NEW:
        if rec["id"] in ix:
            raise SystemExit(f"already present: {rec['id']}")
        data["people"].append(rec)
        ix[rec["id"]] = rec

    joseph = ix["joseph-mollie"]
    joseph["dateDisplay"] = "marié le 18 juin 1725"
    joseph["dateNote"] = "Mariage à Vieu-d’Izenave, 18 juin 1725, Archives de l’Ain, LOT114983, vue 36. Le curé n’écrit pas les parents. Enfants nés de 1729 à 1735 selon les arbres colligés."
    joseph["summary"] = (
        "Joseph de Pingon, marchand, épouse Thérèse Mollie le 18 juin 1725 à Vieu-d’Izenave. "
        "Le registre des Archives de l’Ain, lot 114983, vue 36, porte l’acte : le curé Laguette donne la bénédiction nuptiale à Joseph Pingon d’Aranc et à Thérèse Mollie de Corcellettes, après les trois publications. "
        "Les témoins sont Joseph, François, Benoît et Antoine Moiret, de Vieu, illettrés. Le curé n’écrit ni les parents de Joseph ni ceux de Thérèse.\n\n"
        "Les arbres de Lucile et de Dubreuil lui donnent pour parents Claude, né en 1668, et Anne Galeroz Jasseron, morte en 1706 : il est ainsi le frère d’Alexis, né en 1702. "
        "Ses enfants, dans l’arbre de Dubreuil, sont Claude François, de 1729 à 1799, un autre Claude François en 1732, et André en 1735. "
        "Ain Bugey Histoire lui donne aussi pour fils Augustin, chanoine de Lagnieu, mort le 28 septembre 1781.\n\n"
        "Un autre Joseph Pingon vit alors à Aranc : maréchal-ferrant, époux d’Anne Roland, père d’un Claude François baptisé le 1er juin 1729. Les deux ménages ne se confondent pas."
    )
    add_source(joseph, SRC_VIEU)
    add_source(joseph, "pieces/vieu-1725-joseph-mollie.png")
    add_media(joseph, MEDIA_VIEU)
    tags = joseph.setdefault("tags", [])
    if "acte 1725" not in tags:
        tags.append("acte 1725")

    therese = ix["therese-mollie"]
    therese["dateDisplay"] = "mariée le 18 juin 1725"
    therese["dateNote"] = "Mariage à Vieu-d’Izenave, 18 juin 1725, Archives de l’Ain, LOT114983, vue 36. Le curé n’écrit pas ses parents. Pas de millésime propre."
    therese["summary"] = (
        "Thérèse Mollie, que l’arbre de Dubreuil dit « de Corcelles », vient du même hameau que Félix de Pingon, laboureur. "
        "Elle épouse Joseph de Pingon le 18 juin 1725 à Vieu-d’Izenave. Le registre des Archives de l’Ain, lot 114983, vue 36, la nomme Thérèse Mollie de Corcellettes. Le curé n’écrit pas ses parents.\n\n"
        "Ses enfants, dans l’arbre de Dubreuil, sont Claude François, de 1729 à 1799, un autre Claude François en 1732, et André en 1735. "
        "Ain Bugey Histoire lui donne aussi pour fils Augustin, chanoine de Lagnieu, mort le 28 septembre 1781."
    )
    add_source(therese, SRC_VIEU)
    add_source(therese, "pieces/vieu-1725-joseph-mollie.png")
    add_media(therese, MEDIA_VIEU)

    cf = ix["claude-francois"]
    extra = (
        "Le 1er juin 1729, à Aranc, un autre Claude François est baptisé, fils de Joseph Pingon, maréchal-ferrant, et d’Anne Roland. "
        "Ce baptême ne se confond pas avec la naissance du cultivateur de 1729–1799, que les arbres colligés font fils de Joseph, marchand, et de Thérèse Mollie."
    )
    if extra not in cf["summary"]:
        cf["summary"] = cf["summary"].rstrip() + "\n\n" + extra
    add_source(cf, SRC_1729)
    for pl in cf.get("parentLinks") or []:
        if pl.get("id") == "therese-mollie":
            pl["source"] = (
                "Arbre Dubreuil : fils de Thérèse Mollie. Le mariage du 18 juin 1725 à Vieu-d’Izenave est lu au registre, LOT114983, vue 36 ; l’acte ne nomme pas les enfants."
            )
        if pl.get("id") == "joseph-mollie":
            pl["source"] = (
                "Arbre Dubreuil : Claude François, 1729-1799, fils de Joseph. L’acte de 1789 le nomme comme père d’Augustin, pas comme fils de Joseph. "
                "Le baptême du 1er juin 1729 à Aranc nomme un autre Claude François, fils du maréchal-ferrant et d’Anne Roland."
            )

    # Joseph, curé de Lacour, already on the tree since 25 December 2026.
    lacour = ix["joseph-cure-lacour-1623"]
    add_source(lacour, "Pierre-Henri de Pingon, tapuscrit inédit, chap. III, p. 241")

    data["meta"]["updated"] = "2026-12-26"
    data["meta"]["peopleCount"] = len(data["people"])
    sources = data["meta"].setdefault("sources", [])
    for item in (
        "AD Ain LOT114983, Vieu-d’Izenave, vue 36 — mariage de Joseph Pingon et de Thérèse Mollie, 18 juin 1725",
        "AD Ain LOT2496, Aranc, vue 20 — baptême de Claude François, fils de Joseph, maréchal-ferrant, et d’Anne Roland, 1er juin 1729",
        "AD Ain LOT2489, Aranc, vue 6 — sépulture signée Pingon, prêtre, 25 octobre 1705",
        "AD Ain LOT2476, Aranc, vue 35 — mariage de Claude Neysellon, fils de Jeanne Pingon, 6 août 1677",
        "AD Rhône 1 E 2328 — titres de famille, 1420–1789, consultation en salle",
        "AD Ain 3 E 1774–1775 — minutes Rivat, Boyeux, hors ligne",
        "AD Ain 3 E 42141 — minutes Barbier, 1583–1589, hors ligne",
        "AD Ain 25 B 614–632 — marquisat de Rougemont, 1712–1790, hors ligne",
        "AD Ain LOT62093–LOT62108, Montgriffon — contrôle négatif, 0 Pingon ; trou 1604–1639",
    ):
        if item not in sources:
            sources.append(item)

    for branch in data["branches"]:
        if branch["id"] == "aranc":
            branch["note"] = (
                "La lignée vivante d’Aranc tient sur les actes : le contrat Rivat en 1644 et le testament de 1648, "
                "le mariage de Claude et d’Anne Jasseron en 1691, le mariage de Joseph et de Thérèse Mollie le 18 juin 1725 "
                "dans le registre de Vieu-d’Izenave, le mariage de 1789, l’écuyer en 1790, et la requête de Belley en 1906. "
                "C’est la cadette restée à Aranc, dans la continuité de la maison."
            )
        if branch["id"] == "collateral":
            note = branch["note"]
            extra_b = (
                " En 1677, Jeanne de Pingon est mère de Claude Neysellon. En octobre 1705, un Pingon, prêtre, signe à Aranc. "
                "En 1729, un Joseph, maréchal-ferrant, et Anne Roland font baptiser un Claude François, distinct du ménage de Mollie."
            )
            if extra_b.strip() not in note:
                branch["note"] = note.rstrip() + extra_b

    FAMILY.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    en = json.loads(EN_PEOPLE.read_text(encoding="utf-8"))
    hashes = json.loads(HASHES.read_text(encoding="utf-8"))
    en.update(EN)
    en["joseph-mollie"] = {
        "occupation": "Merchant",
        "summary": (
            "Joseph de Pingon, a merchant, marries Thérèse Mollie on 18 June 1725 at Vieu-d’Izenave. "
            "The register of the Archives of the Ain, lot 114983, view 36, holds the act: the priest Laguette gives the nuptial blessing to Joseph Pingon of Aranc and to Thérèse Mollie of Corcellettes, after the three banns. "
            "The witnesses are Joseph, François, Benoît and Antoine Moiret, of Vieu, unable to write. The priest writes neither Joseph’s parents nor Thérèse’s.\n\n"
            "Lucile’s tree and Dubreuil’s tree give him as parents Claude, born in 1668, and Anne Galeroz Jasseron, who died in 1706: he is thus the brother of Alexis, born in 1702. "
            "His children, in Dubreuil’s tree, are Claude François, from 1729 to 1799, another Claude François in 1732, and André in 1735. "
            "Ain Bugey Histoire also gives him as son Augustin, canon of Lagnieu, who died on 28 September 1781.\n\n"
            "Another Joseph Pingon then lives at Aranc: a farrier, husband of Anne Roland, father of a Claude François baptized on 1 June 1729. The two households are not the same."
        ),
        "dateNote": "Marriage at Vieu-d’Izenave, 18 June 1725, Archives of the Ain, LOT114983, view 36. The priest does not write the parents. Children born from 1729 to 1735 according to the collated trees.",
    }
    en["therese-mollie"] = {
        "occupation": "",
        "summary": (
            "Thérèse Mollie, whom Dubreuil’s tree calls « de Corcelles », comes from the same hamlet as Félix de Pingon, a ploughman. "
            "She marries Joseph de Pingon on 18 June 1725 at Vieu-d’Izenave. The register of the Archives of the Ain, lot 114983, view 36, names her Thérèse Mollie of Corcellettes. The priest does not write her parents.\n\n"
            "Her children, in Dubreuil’s tree, are Claude François, from 1729 to 1799, another Claude François in 1732, and André in 1735. "
            "Ain Bugey Histoire also gives her as son Augustin, canon of Lagnieu, who died on 28 September 1781."
        ),
        "dateNote": "Marriage at Vieu-d’Izenave, 18 June 1725, Archives of the Ain, LOT114983, view 36. The priest does not write her parents. No year of her own.",
    }
    old_cf = en["claude-francois"]["summary"]
    extra_en = (
        "On 1 June 1729, at Aranc, another Claude François is baptized, son of Joseph Pingon, farrier, and of Anne Roland. "
        "This baptism is not the birth of the farmer of 1729–1799, whom the collated trees make son of Joseph, merchant, and of Thérèse Mollie."
    )
    if extra_en not in old_cf:
        en["claude-francois"]["summary"] = old_cf.rstrip() + "\n\n" + extra_en

    en["_branches"]["aranc"]["note"] = (
        "The living line of Aranc rests on the acts: the Rivat contract in 1644 and the testament of 1648, "
        "the marriage of Claude and of Anne Jasseron in 1691, the marriage of Joseph and of Thérèse Mollie on 18 June 1725 "
        "in the register of Vieu-d’Izenave, the marriage of 1789, the esquire in 1790, and the petition of Belley in 1906. "
        "This is the cadet line that remained at Aranc, in the continuity of the house."
    )
    coll = en["_branches"]["collateral"]["note"]
    extra_en_b = (
        " In 1677, Jeanne de Pingon is the mother of Claude Neysellon. In October 1705, a Pingon, priest, signs at Aranc. "
        "In 1729, a Joseph, farrier, and Anne Roland have a Claude François baptized, distinct from the household of Mollie."
    )
    if extra_en_b.strip() not in coll:
        en["_branches"]["collateral"]["note"] = coll.rstrip() + extra_en_b

    ix = {p["id"]: p for p in data["people"]}
    for pid in list(EN) + ["joseph-mollie", "therese-mollie", "claude-francois"]:
        person = ix[pid]
        dest = en.setdefault(pid, {})
        for field in ("summary", "occupation", "dateNote"):
            text = (person.get(field) or "").strip()
            if text:
                hashes[f"{pid}.{field}"] = sha(text)
                if field != "summary" and not (dest.get(field) or "").strip():
                    dest[field] = text
    for bid in ("aranc", "collateral"):
        branch = next(b for b in data["branches"] if b["id"] == bid)
        hashes[f"branch.{bid}.note"] = sha(branch["note"])
        hashes[f"branch.{bid}.label"] = sha(branch["label"])

    EN_PEOPLE.write_text(json.dumps(en, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    HASHES.write_text(json.dumps(hashes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"peopleCount {data['meta']['peopleCount']}")


if __name__ == "__main__":
    main()

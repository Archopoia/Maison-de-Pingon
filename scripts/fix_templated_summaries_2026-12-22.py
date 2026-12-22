#!/usr/bin/env python3
"""Rewrite templated card appendices as flowing FR/EN narrative prose.

Restores original French from commit 9da4724 when possible, then weaves
extra facts into sentences. No field labels, no branch ids, no filler.
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FAMILY = ROOT / "data" / "family.json"
EN_PEOPLE = ROOT / "locales" / "en" / "people.json"
HASHES = ROOT / "locales" / "en" / "hashes.json"
BEFORE_SHA = "9da4724"

KEEP_CURRENT = {
    "grimoardus-de-pigon-1076",
    "johannes-piconis-grenoble-1095",
    "jean-pingon-aix-1418",
    "seigneur-picon-eynesse-1272",
    "r-de-gavaudun-1272",
    "flurimondo-piconis-grenoble-1390",
}

BAD_FR = [
    "Office ou qualité",
    "Les dates retenues",
    "Cette notice appartient",
    "Sources de la notice",
    "appartient à la branche",
    "Fratrie sur l’arbre",
    "Fratrie sur l'arbre",
    "Enfants nommés sur l’arbre",
    "Enfants nommés sur l'arbre",
    "Le lieu associé",
    "Ses parents nommés",
    "Son parent nommé",
    "Piste onomastique de la constellation",
    "Attestation du radical",
    "Branche Pignone / Pignone del Carretto, maison napolitaine",
    "Cette notice densifie la constellation",
    "Alliance avec",
    "La source principale",
    "Le lieu est",
]

BAD_EN = [
    "This notice belongs",
    "Known as",
    "Spouse(s):",
    "Children on the tree:",
    "Siblings on the tree:",
    "Associated place:",
    "Dates on the notice:",
    "Sources on the notice:",
    "Named parent",
    "Onomastic lead",
    "Attestation of the",
    "See the French notice",
    "This notice densifies",
    "Pignone / Pignone del Carretto branch, a Neapolitan house tied",
    "named in the record as",
    "The principal source",
    "The dates kept",
]


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def load_json_at(sha: str, path: str):
    raw = subprocess.check_output(["git", "show", f"{sha}:{path}"], cwd=ROOT)
    return json.loads(raw.decode("utf-8"))


def words(s: str) -> int:
    return len(re.findall(r"\w+", s or "", flags=re.UNICODE))


def has_any(text: str, markers) -> bool:
    return any(m in (text or "") for m in markers)


def natural_name(p: dict) -> str:
    given = str(p.get("given") or "").strip()
    family = str(p.get("family") or "").strip()
    particle = str(p.get("particle") or "").strip()
    if not given and not family:
        return p.get("id", "")
    if family and given.lower().endswith(family.lower()):
        return given
    if particle:
        return f"{given} {particle} {family}".replace("  ", " ").strip()
    return f"{given} {family}".strip()


def source_labels(p: dict) -> list[str]:
    out = []
    for s in p.get("sources") or []:
        if isinstance(s, dict):
            label = (s.get("label") or "").strip()
        else:
            label = str(s).strip()
        if label:
            out.append(label)
    return out


def already_mentions(text: str, name: str) -> bool:
    if not name or not text:
        return False
    t = text.casefold()
    n = name.casefold()
    if n in t:
        return True
    # first token often enough (Danièle, Maurice, Pietro)
    first = name.split()[0].casefold()
    if len(first) >= 3 and first in t:
        return True
    return False


def strip_bad_fr(text: str) -> str:
    if not text:
        return ""
    paras = [p.strip() for p in text.split("\n\n") if p.strip()]
    kept = []
    for para in paras:
        if has_any(para, BAD_FR):
            # drop whole templated paragraph
            continue
        # drop sentences that are pure template leftovers inside a mixed para
        sentences = re.split(r"(?<=[.!?])\s+", para)
        clean = []
        for sent in sentences:
            if has_any(sent, BAD_FR):
                continue
            if re.search(r"appartient à la branche [a-z0-9-]+", sent):
                continue
            clean.append(sent)
        para2 = " ".join(clean).strip()
        if para2:
            kept.append(para2)
    return "\n\n".join(kept).strip()


def strip_bad_en(text: str) -> str:
    if not text:
        return ""
    paras = [p.strip() for p in text.split("\n\n") if p.strip()]
    kept = []
    for para in paras:
        if has_any(para, BAD_EN):
            continue
        sentences = re.split(r"(?<=[.!?])\s+", para)
        clean = [s for s in sentences if not has_any(s, BAD_EN)]
        para2 = " ".join(clean).strip()
        if para2:
            kept.append(para2)
    return "\n\n".join(kept).strip()


def weave_fr(base: str, p: dict, by: dict, branch_label: str) -> str:
    """Keep base; add flowing sentences only for facts not already present."""
    name = natural_name(p)
    text = (base or "").strip()
    sex = p.get("sex") or ""
    he = "Il" if sex == "M" else "Elle" if sex == "F" else "On"
    his = "son" if sex != "F" else "sa"
    extras = []

    # If base is empty or bare name, build a full opening
    bare = not text or words(text) <= 4 or re.fullmatch(rf"{re.escape(name)}\s*\.?", text, flags=re.I)
    if bare:
        bits = [name]
        occ = (p.get("occupation") or "").strip()
        place = (p.get("place") or "").strip()
        dd = (p.get("dateDisplay") or "").strip()
        spouses = [by[i] for i in (p.get("spouses") or []) if i in by]
        parents = [by[i] for i in (p.get("parents") or []) if i in by]
        children = [by[i] for i in (p.get("children") or []) if i in by]

        if occ:
            # occupation often already reads as a role phrase
            bits = [f"{name}, {occ[0].lower() + occ[1:] if occ else occ}"]
        opening = bits[0]
        if place:
            opening += f", à {place}" if not place.lower().startswith(("à ", "au ", "en ", "dans ")) else f", {place}"
        if dd and not already_mentions(opening, dd.split("·")[0].strip()[:20]):
            # only if date adds something short
            if len(dd) < 60 and dd.lower() not in opening.lower():
                opening += f" ({dd})"
        opening = opening.rstrip(".") + "."
        text = opening

        if spouses:
            sn = ", ".join(natural_name(x) for x in spouses)
            if not already_mentions(text, sn.split(",")[0].strip()):
                if sex == "F":
                    extras.append(f"Elle épouse {sn}.")
                elif all(x.get("sex") == "F" for x in spouses):
                    extras.append(f"Il épouse {sn}.")
                else:
                    extras.append(f"Il s’allie à {sn}.")
        if parents:
            pn = " et ".join(natural_name(x) for x in parents)
            if sex == "F":
                extras.append(f"Elle est la fille de {pn}.")
            elif sex == "M":
                extras.append(f"Il est le fils de {pn}.")
            else:
                extras.append(f"L’acte le donne pour enfant de {pn}.")
        if children:
            cn = ", ".join(natural_name(x) for x in children[:8])
            more = f", et {len(children) - 8} autres" if len(children) > 8 else ""
            if sex == "F":
                extras.append(f"Elle est la mère de {cn}{more}.")
            elif sex == "M":
                extras.append(f"Il est le père de {cn}{more}.")
            else:
                extras.append(f"De cette lignée viennent {cn}{more}.")

        # siblings
        sibs = siblings_of(p, by)
        if sibs:
            sb = ", ".join(natural_name(x) for x in sibs[:6])
            extras.append(f"{he} partage la fratrie avec {sb}.")

        # branch label only when it situates a thin collateral card
        branch = p.get("branch") or ""
        bl = "Pignone de Naples" if branch == "pignone-del-carretto" else branch_label
        if branch == "pignone-del-carretto" and "Pignone" not in text:
            extras.append(
                f"Elle figure parmi les {bl}."
                if sex == "F"
                else f"Il figure parmi les {bl}."
                if sex == "M"
                else f"La fiche figure parmi les {bl}."
            )
        elif (
            branch in ("seigneurs-picon", "dauphine-piconis", "aix-picono-witnesses", "picon-savone", "picco-houses")
            and "Picon" not in text
            and "Pigon" not in text
            and bl
        ):
            extras.append(f"On le lit dans {bl}." if sex != "F" else f"On la lit dans {bl}.")
        elif (branch.startswith("begon") or branch in ("binningi-begnins", "forstemann-attestations")) and bl:
            if "Bégon" not in text and "Begon" not in text and "Bingo" not in text:
                extras.append(f"On le lit dans {bl}." if sex != "F" else f"On la lit dans {bl}.")

        labels = source_labels(p)
        if labels:
            lab = labels[0]
            if "Genmarenostrum" in lab:
                extras.append(
                    "Genmarenostrum la range parmi les Pignone."
                    if sex == "F"
                    else "Genmarenostrum le range parmi les Pignone."
                )
            elif "Geneanet" in lab:
                extras.append(f"L’arbre colligé la nomme ainsi ({lab}).")
            else:
                extras.append(f"{lab} en garde la mémoire.")

        extras = [safe_branch_in_fr(x) for x in extras]
        body = " ".join(extras).strip()
        out = (text + (" " + body if body else "")).strip()
        return clean_dashes(out)

    # Non-bare: keep original, weave only missing relatives / place / source
    spouses = [by[i] for i in (p.get("spouses") or []) if i in by]
    for sp in spouses:
        sn = natural_name(sp)
        if already_mentions(text, sn):
            continue
        if sex == "F":
            extras.append(f"Elle épouse {sn}.")
        elif sp.get("sex") == "F":
            extras.append(f"Il épouse {sn}.")
        else:
            extras.append(f"Il s’allie à {sn}.")

    parents = [by[i] for i in (p.get("parents") or []) if i in by]
    missing_parents = [natural_name(x) for x in parents if not already_mentions(text, natural_name(x))]
    if missing_parents and not re.search(r"\b(fils|fille|père|mère|parent)\b", text, re.I):
        pn = " et ".join(missing_parents)
        extras.append(
            f"{he} est {'la fille' if sex == 'F' else 'le fils' if sex == 'M' else 'l’enfant'} de {pn}."
        )

    children = [by[i] for i in (p.get("children") or []) if i in by]
    missing_children = [natural_name(x) for x in children if not already_mentions(text, natural_name(x))]
    if missing_children and not re.search(r"\b(père|mère|enfant|fils|fille|union)\b", text, re.I):
        cn = ", ".join(missing_children[:6])
        extras.append(f"{he} a pour enfant{'s' if len(missing_children) > 1 else ''} {cn}.")

    place = (p.get("place") or "").strip()
    if place and place.lower() not in text.lower() and not re.search(r"\b(à|au|en|dans|d’|d')\b", text):
        extras.append(f"{he} est de {place}.")

    labels = source_labels(p)
    if labels and words(text) < 22 and not re.search(
        r"(Geneanet|cartulaire|mémoire|acte|d’après|selon|Genmarenostrum)", text, re.I
    ):
        lab = labels[0]
        if "Geneanet" in lab:
            extras.append(f"L’arbre colligé la nomme ainsi ({lab}).")
        elif "Genmarenostrum" in lab:
            extras.append(
                "Genmarenostrum la range parmi les Pignone."
                if sex == "F"
                else "Genmarenostrum le range parmi les Pignone."
            )
        else:
            extras.append(f"{lab} en garde la mémoire.")

    if not extras:
        return clean_dashes(text)
    return clean_dashes(text + "\n\n" + " ".join(safe_branch_in_fr(x) for x in extras))


def safe_branch_in_fr(sentence: str) -> str:
    sentence = re.sub(
        r"Pignone del Carretto \(Provence · Naples · Alessandria\)",
        "Pignone de Naples",
        sentence,
    )
    sentence = re.sub(r"Alessandr\w*", "Naples", sentence)
    return sentence


def siblings_of(p: dict, by: dict) -> list:
    seen = set()
    out = []
    for par in p.get("parents") or []:
        for other in by.values():
            if other["id"] == p["id"]:
                continue
            if par in (other.get("parents") or []) and other["id"] not in seen:
                seen.add(other["id"])
                out.append(other)
    return out


def story_en(p: dict, by: dict, branch_label_en: str, fr_text: str, en_base: str) -> str:
    """English narrative; never leave French role words."""
    name = natural_name(p)
    sex = p.get("sex") or ""
    he = "He" if sex == "M" else "She" if sex == "F" else "This person"
    his = "his" if sex == "M" else "her" if sex == "F" else "their"

    base = strip_bad_en(en_base or "").strip()
    # If leftover EN is still French-heavy role paste, drop it
    if base and re.search(r"\b(Épouse|époux|fils de|fille de|d’après|selon)\b", base):
        base = ""
    if base and words(base) >= 20 and not has_any(base, BAD_EN):
        # still weave missing spouses in English if needed
        extras = []
        for sid in p.get("spouses") or []:
            sp = by.get(sid)
            if not sp:
                continue
            sn = natural_name(sp)
            if already_mentions(base, sn):
                continue
            extras.append(f"{he} marries {sn}.")
        if extras:
            return clean_dashes(base + " " + " ".join(extras))
        return clean_dashes(base)

    # Build from data
    occ = (p.get("occupation") or "").strip()
    place = (p.get("place") or "").strip()
    dd = (p.get("dateDisplay") or "").strip()
    spouses = [by[i] for i in (p.get("spouses") or []) if i in by]
    parents = [by[i] for i in (p.get("parents") or []) if i in by]
    children = [by[i] for i in (p.get("children") or []) if i in by]
    sibs = siblings_of(p, by)

    # Translate common French occupation openings lightly when they are role labels
    occ_en = translate_role(occ, sex)

    bits = []
    head = name
    # Only put occupation in the English head when it is cleanly English
    if occ_en and not re.search(
        r"[àâäéèêëïîôùûüç]|(\b(de|des|du|la|le|les|et|fils|fille|épouse|époux|notaire|secrétaire|mémoire|dans|pour)\b)",
        occ_en,
        re.I,
    ):
        head = f"{name}, {occ_en[0].lower() + occ_en[1:]}"
    if place:
        head += f", at {place}" if not re.match(r"^(at |in |of )", place, re.I) else f", {place}"
    head = head.rstrip(".") + "."
    bits.append(head)

    if parents:
        pn = " and ".join(natural_name(x) for x in parents)
        if sex == "F":
            bits.append(f"She is the daughter of {pn}.")
        elif sex == "M":
            bits.append(f"He is the son of {pn}.")
        else:
            bits.append(f"Child of {pn}.")
    if spouses:
        sn = ", ".join(natural_name(x) for x in spouses)
        # Avoid repeating a spouse already named in the occupation/head
        if not already_mentions(head, sn.split(",")[0].strip()):
            bits.append(f"{he} marries {sn}.")
    if children:
        cn = ", ".join(natural_name(x) for x in children[:8])
        more = f", and {len(children) - 8} others" if len(children) > 8 else ""
        bits.append(f"{he} is the {'mother' if sex == 'F' else 'father' if sex == 'M' else 'parent'} of {cn}{more}.")
    if sibs:
        sb = ", ".join(natural_name(x) for x in sibs[:6])
        bits.append(f"{he} has siblings including {sb}.")
    # Skip dateDisplay when it is French role prose or already echoed
    if dd and len(dd) < 50:
        joined0 = " ".join(bits).lower()
        echo = (occ and dd.casefold() in occ.casefold()) or any(
            tok in dd.casefold() for tok in ("épouse", "epouse", "époux", "fils", "fille", "mariée", "fl.")
        )
        has_fr = bool(re.search(r"[àâäéèêëïîôùûüç]", dd))
        if not echo and not has_fr and dd.lower() not in joined0 and re.search(r"\d", dd):
            bits.append(f"{he} is recorded around {dd}.")

    branch = p.get("branch") or ""
    joined = " ".join(bits)
    safe_branch = safe_branch_label(branch, branch_label_en)
    if (
        branch == "pignone-del-carretto"
        and "Pignone" not in joined
        and safe_branch
        and words(joined) < 20
    ):
        bits.append(f"{he} figures among the {safe_branch}.")

    labels = source_labels(p)
    if labels and words(" ".join(bits)) < 28:
        lab = labels[0]
        if "Genmarenostrum" in lab:
            bits.append(f"Genmarenostrum names {him_obj(sex)} among the Pignone.")
        elif "Geneanet" in lab:
            bits.append(f"{he} is named in {lab}.")
        else:
            bits.append(f"{lab} preserves {his} memory.")

    return clean_dashes(" ".join(bits))


def safe_branch_label(branch_id: str, label: str) -> str:
    """Never echo Alessandria / Alexander claims in generated prose."""
    if not label:
        return ""
    if branch_id == "pignone-del-carretto" or re.search(r"Alessandr|Alexandr", label, re.I):
        return "Pignone of Naples"
    return label


def him_obj(sex: str) -> str:
    return "him" if sex == "M" else "her" if sex == "F" else "them"


def translate_role(occ: str, sex: str) -> str:
    if not occ:
        return ""
    # If already looks English-ish, keep
    if re.search(r"\b(wife|husband|son|daughter|lord|bishop|prior|notary|witness|governor|first wife)\b", occ, re.I):
        return occ
    # Normalize French elisions for matching
    norm = occ.replace("d’", "de ").replace("d'", "de ").replace("du ", "de ").replace("des ", "de ")
    repl = [
        (r"(?i)^Première épouse de (.+)$", r"First wife of \1"),
        (r"(?i)^Épouse de (.+)$", r"Wife of \1"),
        (r"(?i)^Epouse de (.+)$", r"Wife of \1"),
        (r"(?i)^Époux de (.+)$", r"Husband of \1"),
        (r"(?i)^Fils de (.+)$", r"Son of \1"),
        (r"(?i)^Fille de (.+)$", r"Daughter of \1"),
        (r"(?i)^Mère de (.+)$", r"Mother of \1"),
        (r"(?i)^Père de (.+)$", r"Father of \1"),
        (r"(?i)^Sœur de (.+)$", r"Sister of \1"),
        (r"(?i)^Frère de (.+)$", r"Brother of \1"),
        (r"(?i)^Témoin(.*)$", r"Witness\1"),
        (r"(?i)^Seigneur(.*)$", r"Lord\1"),
        (r"(?i)^Notaire(.*)$", r"Notary\1"),
        (r"(?i)^Prieur(.*)$", r"Prior\1"),
        (r"(?i)^Évêque(.*)$", r"Bishop\1"),
        (r"(?i)^Vicomte(.*)$", r"Viscount\1"),
        (r"(?i)^Sergent(.*)$", r"Sergeant\1"),
        (r"(?i)^Jurisconsulte(.*)$", r"Jurisconsult\1"),
        (r"(?i)^Codonateur(.*)$", r"Co-donor\1"),
        (r"(?i)^Codonatrice(.*)$", r"Co-donor\1"),
        (r"(?i)^Tenancier(.*)$", r"Tenant\1"),
        (r"(?i)^Valet du roi(.*)$", r"King’s valet\1"),
        (r"(?i)^Chevalier(.*)$", r"Knight\1"),
        (r"(?i)^Noble(.*)$", r"Noble\1"),
    ]
    out = norm
    for pat, rep in repl:
        out2, n = re.subn(pat, rep, out)
        if n:
            return out2.strip()
    # Still French: strip leading role words and keep a short English gloss
    m = re.match(r"(?i)^(épouse|epouse|époux|fils|fille|mère|père)\b(.*)$", occ)
    if m:
        role = m.group(1).lower()
        rest = m.group(2).strip()
        mapping = {
            "épouse": "Wife",
            "epouse": "Wife",
            "époux": "Husband",
            "fils": "Son",
            "fille": "Daughter",
            "mère": "Mother",
            "père": "Father",
        }
        rest = rest.replace("d’", "of ").replace("d'", "of ").replace("de ", "of ").strip()
        if rest.startswith("of "):
            return f"{mapping[role]} {rest}"
        return f"{mapping[role]} {rest}".strip()
    return occ


def clean_dashes(s: str) -> str:
    s = s.replace("—", ",").replace("–", "-")
    s = re.sub(r"(?i)\bstock\b", "branche", s)
    s = re.sub(r" {2,}", " ", s)
    return s.strip()


def branch_en_label(bid: str, fr_label: str, en_branches: dict) -> str:
    row = (en_branches or {}).get(bid) or {}
    return (row.get("label") or fr_label or bid).strip()


def main():
    before_family = load_json_at(BEFORE_SHA, "data/family.json")
    before_en = load_json_at(BEFORE_SHA, "locales/en/people.json")
    data = json.loads(FAMILY.read_text(encoding="utf-8"))
    en = json.loads(EN_PEOPLE.read_text(encoding="utf-8"))
    hashes = json.loads(HASHES.read_text(encoding="utf-8")) if HASHES.exists() else {}

    before_by = {p["id"]: p for p in before_family["people"]}
    by = {p["id"]: p for p in data["people"]}
    branch_labels = {b["id"]: b["label"] for b in data["branches"]}
    en_branches = en.get("_branches") or {}

    fixed_fr = []
    fixed_en = []
    new_ids = [p["id"] for p in data["people"] if p["id"] not in before_by]

    for p in data["people"]:
        pid = p["id"]
        branch = p.get("branch") or ""
        bl_fr = branch_labels.get(branch, branch)
        bl_en = branch_en_label(branch, bl_fr, en_branches)

        if pid in KEEP_CURRENT:
            # still scrub any accidental markers
            p["summary"] = strip_bad_fr(p.get("summary") or "")
            row = en.setdefault(pid, {})
            row["summary"] = strip_bad_en(row.get("summary") or "") or row.get("summary") or ""
            continue

        if pid in new_ids:
            # new cards already written as prose; scrub densify filler if any
            old = p.get("summary") or ""
            cleaned = old.replace(
                " Cette notice densifie la constellation Pigon / Picon lue auprès de la souche de Pingon d’Aix.",
                "",
            ).strip()
            cleaned = strip_bad_fr(cleaned) or cleaned
            if cleaned != old:
                p["summary"] = cleaned
                fixed_fr.append(pid)
            row = en.setdefault(pid, {})
            en_old = row.get("summary") or ""
            en_clean = en_old.replace(
                " This notice densifies the Pigon / Picon constellation read beside the Aix stem of Pingon.",
                "",
            ).strip()
            en_clean = strip_bad_en(en_clean) or en_clean
            if en_clean != en_old:
                row["summary"] = en_clean
                fixed_en.append(pid)
            continue

        old_fr = (before_by[pid].get("summary") or "").strip()
        cur_fr = (p.get("summary") or "").strip()
        needs_fr = has_any(cur_fr, BAD_FR) or ("appartient à la branche" in cur_fr) or cur_fr != old_fr and has_any(
            strip_bad_fr(cur_fr), BAD_FR
        )
        # also if current still has branch id
        if re.search(r"branche [a-z0-9]+(?:-[a-z0-9]+)+", cur_fr):
            needs_fr = True
        if has_any(cur_fr, BAD_FR) or re.search(r"branche [a-z0-9]+(?:-[a-z0-9]+)+", cur_fr):
            # Prefer restored original as base
            base = old_fr
            # If original itself somehow empty, use stripped current without templates
            if words(base) <= 4:
                base = strip_bad_fr(cur_fr) or old_fr
            new_fr = weave_fr(base, p, by, bl_fr)
            if new_fr != cur_fr:
                p["summary"] = new_fr
                fixed_fr.append(pid)
        elif cur_fr != old_fr and cur_fr.startswith(old_fr):
            # appendix-only: restore original then light weave of truly missing facts
            new_fr = weave_fr(old_fr, p, by, bl_fr)
            # If weave added only trivial stuff already in original, keep original alone when original is solid
            if words(old_fr) >= 20 and new_fr.startswith(old_fr):
                # drop extras that merely repeat
                rest = new_fr[len(old_fr) :].strip()
                if rest.startswith("\n\n"):
                    rest = rest[2:].strip()
                # keep weave only if it adds a spouse/child/parent name not in old
                keep = False
                for sid in (p.get("spouses") or []) + (p.get("children") or []) + (p.get("parents") or []):
                    sp = by.get(sid)
                    if sp and not already_mentions(old_fr, natural_name(sp)) and already_mentions(rest, natural_name(sp)):
                        keep = True
                        break
                new_fr = (old_fr + ("\n\n" + rest if keep and rest else "")).strip()
            if new_fr != cur_fr:
                p["summary"] = new_fr
                fixed_fr.append(pid)
        elif has_any(cur_fr, BAD_FR):
            p["summary"] = weave_fr(strip_bad_fr(cur_fr) or old_fr, p, by, bl_fr)
            fixed_fr.append(pid)

        # English
        row = en.setdefault(pid, {})
        old_en = ((before_en.get(pid) or {}).get("summary") or "").strip()
        cur_en = (row.get("summary") or "").strip()
        if has_any(cur_en, BAD_EN) or not cur_en or re.search(
            r"\b(Épouse|époux|Première épouse|d’après|selon|fils de|fille de)\b", cur_en
        ):
            new_en = story_en(p, by, bl_en, p.get("summary") or "", old_en)
            row["summary"] = new_en
            fixed_en.append(pid)
            if p.get("occupation") and not row.get("occupation"):
                row["occupation"] = translate_role(p.get("occupation") or "", p.get("sex") or "")
        elif old_en and not has_any(old_en, BAD_EN) and has_any(cur_en, BAD_EN):
            row["summary"] = story_en(p, by, bl_en, p.get("summary") or "", old_en)
            fixed_en.append(pid)

        # hashes
        if p.get("summary"):
            hashes[f"{pid}.summary"] = sha(p["summary"])
        if p.get("occupation"):
            hashes[f"{pid}.occupation"] = sha(p["occupation"])

    # Final sweep: no bad markers, no branch ids
    branch_ids = {b["id"] for b in data["branches"]}
    remaining_fr = []
    remaining_en = []
    for p in data["people"]:
        s = p.get("summary") or ""
        if has_any(s, BAD_FR) or any(f"branche {bid}" in s for bid in branch_ids):
            # force rebuild from before or fields
            base = (before_by.get(p["id"]) or {}).get("summary") or ""
            p["summary"] = weave_fr(strip_bad_fr(base) or "", p, by, branch_labels.get(p.get("branch") or "", ""))
            remaining_fr.append(p["id"])
            hashes[f"{p['id']}.summary"] = sha(p["summary"])
        row = en.setdefault(p["id"], {})
        es = row.get("summary") or ""
        if has_any(es, BAD_EN) or re.search(r"\b(Épouse|Première épouse|d’après)\b", es):
            row["summary"] = story_en(
                p,
                by,
                branch_en_label(p.get("branch") or "", branch_labels.get(p.get("branch") or "", ""), en_branches),
                p.get("summary") or "",
                ((before_en.get(p["id"]) or {}).get("summary") or ""),
            )
            remaining_en.append(p["id"])
            hashes[f"{p['id']}.summary"] = sha(p["summary"])

    # Ensure EN for all
    for p in data["people"]:
        row = en.setdefault(p["id"], {})
        if not (row.get("summary") or "").strip():
            row["summary"] = story_en(
                p,
                by,
                branch_en_label(p.get("branch") or "", branch_labels.get(p.get("branch") or "", ""), en_branches),
                p.get("summary") or "",
                "",
            )

    FAMILY.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    EN_PEOPLE.write_text(json.dumps(en, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    HASHES.write_text(json.dumps(hashes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Verify
    bad_fr_left = []
    bad_en_left = []
    branch_left = []
    for p in data["people"]:
        s = p.get("summary") or ""
        if has_any(s, BAD_FR):
            bad_fr_left.append(p["id"])
        for bid in branch_ids:
            if f"branche {bid}" in s:
                branch_left.append(p["id"])
                break
        es = (en.get(p["id"]) or {}).get("summary") or ""
        if has_any(es, BAD_EN) or re.search(r"\b(Épouse|Première épouse)\b", es):
            bad_en_left.append(p["id"])

    report = {
        "people": len(data["people"]),
        "fixed_fr": len(set(fixed_fr + remaining_fr)),
        "fixed_en": len(set(fixed_en + remaining_en)),
        "bad_fr_left": bad_fr_left,
        "bad_en_left": bad_en_left,
        "branch_id_left": branch_left,
        "samples": {
            "daniele-bonnemaison": {
                "fr": by["daniele-bonnemaison"]["summary"],
                "en": en["daniele-bonnemaison"]["summary"],
            },
            "pignone-banella": {
                "fr": by["pignone-banella"]["summary"],
                "en": en["pignone-banella"]["summary"],
            },
            "laureline": {
                "fr": by["laureline"]["summary"],
                "en": en["laureline"]["summary"],
            },
        },
    }
    out = ROOT / "pieces" / "sources" / "grimoardus-piconis-2026-12-22" / "summary-prose-fix-report.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in report if k != "samples"}, ensure_ascii=False, indent=2))
    print("SAMPLE daniele FR:", report["samples"]["daniele-bonnemaison"]["fr"])
    print("SAMPLE daniele EN:", report["samples"]["daniele-bonnemaison"]["en"])
    print("SAMPLE banella FR:", report["samples"]["pignone-banella"]["fr"])
    print("SAMPLE banella EN:", report["samples"]["pignone-banella"]["en"])


if __name__ == "__main__":
    main()

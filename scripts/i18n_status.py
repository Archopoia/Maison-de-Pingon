#!/usr/bin/env python3
"""French is the source. This script says which public strings still lack English.

Usage:
  python3 scripts/i18n_status.py
  python3 scripts/i18n_status.py --dump locales/fr-units.json

A new French paragraph, notice or branch note is missing until its English
is added. A French edit that changes the text is reported as stale, because
the English file remembers the French it was translated from.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGES = [
    "index.html",
    "monographie.html",
    "chapitres.html",
    "branches.html",
    "personnes.html",
    "arbre.html",
    "recherche.html",
    "preuves.html",
    "archive.html",
    "guichenon.html",
]
BLOCK = {
    "h1", "h2", "h3", "h4", "p", "li", "figcaption", "button", "label",
    "td", "th", "summary",
}
SKIP_TAGS = {"script", "style", "noscript"}


def norm(s: str) -> str:
    s = s.replace("&amp;", "&").replace("&nbsp;", " ")
    out = []
    buf = []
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
    return text


def sha(s: str) -> str:
    return hashlib.sha256(norm(s).encode("utf-8")).hexdigest()[:16]


class Capture(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.stack = []
        self.out = []
        self.skip = 0
        self.title = []
        self.in_title = False
        self.metas = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in SKIP_TAGS:
            self.skip += 1
            return
        if self.skip:
            return
        if tag == "title":
            self.in_title = True
            self.title = []
        if tag == "meta":
            name = attrs.get("name") or attrs.get("property") or ""
            if name in {
                "description", "og:title", "og:description",
                "twitter:title", "twitter:description",
            }:
                self.metas.append(attrs.get("content") or "")
        self.stack.append([tag, attrs, []])

    def handle_endtag(self, tag):
        if tag in SKIP_TAGS and self.skip:
            self.skip -= 1
            return
        if self.skip:
            return
        if tag == "title":
            self.in_title = False
        if not self.stack:
            return
        # close up to matching tag
        idx = None
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                idx = i
                break
        if idx is None:
            return
        while len(self.stack) - 1 > idx:
            self._close()
        self._close()

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in SKIP_TAGS:
            self.handle_endtag(tag)

    def handle_data(self, data):
        if self.skip:
            return
        if self.in_title:
            self.title.append(data)
        if self.stack:
            self.stack[-1][2].append(data)

    def handle_entityref(self, name):
        self.handle_data(f"&{name};")

    def handle_charref(self, name):
        self.handle_data(f"&#{name};")

    def _close(self):
        tag, attrs, parts = self.stack.pop()
        html = "".join(parts)
        piece = html
        if self.stack:
            self.stack[-1][2].append(piece if tag == "br" else f"<{tag}>{html}</{tag}>" if False else _serialize(tag, attrs, html))
        classes = (attrs.get("class") or "").split()
        keep = tag in BLOCK
        if tag == "a" and "nav" in " ".join(c[1].get("class", "") for c in [] ):
            keep = False
        if tag == "span" and self._inside("legend"):
            keep = True
        if tag == "a" and self._inside_class("nav"):
            keep = True
        if tag == "div" and self._inside("footer"):
            # only the direct footer text container
            if self.stack and self.stack[-1][0] == "footer":
                keep = True
        if keep and norm(html) and not self._has_block_child(html):
            self.out.append((tag, norm(html)))
            for attr in ("placeholder", "title", "aria-label"):
                if attrs.get(attr):
                    self.out.append((attr, norm(attrs[attr])))

    def _inside(self, tag):
        return any(item[0] == tag for item in self.stack)

    def _inside_class(self, cls):
        for item in self.stack:
            if cls in (item[1].get("class") or "").split():
                return True
        return False

    def _has_block_child(self, html):
        for name in BLOCK:
            if f"<{name}" in html or f"<{name} " in html:
                return True
        if "<span" in html and "legend" in html:
            return True
        return False


def _serialize(tag, attrs, html):
    # parent receives inner markup plus this element's tags only when we bubble
    # raw inner is stored in parts; bubbling needs the child markup without
    # re-wrapping text nodes. Text nodes were appended as data. Child elements
    # must be appended as their serialized form.
    attr = ""
    # We only bubble inner HTML of the element, not a re-serialization of the
    # child start tag attributes, except we need child tags in the parent key.
    # Reconstruct a minimal copy: tag name plus href/src if present.
    bits = []
    for key in ("href", "src", "id"):
        if attrs.get(key):
            bits.append(f' {key}="{attrs[key]}"')
    return f"<{tag}{''.join(bits)}>{html}</{tag}>"


def units_for(path: Path):
    parser = Capture()
    parser.feed(path.read_text(encoding="utf-8"))
    parser.close()
    found = []
    if parser.title:
        found.append(("title", norm("".join(parser.title))))
    for content in parser.metas:
        if content:
            found.append(("meta", norm(content)))
    found.extend(parser.out)
    # The bubble serializer double-wraps. Rebuild inner HTML more simply:
    return found


def simple_units(path: Path):
    """Walk with a stack of open block elements and record inner HTML.

    Inner HTML keeps inline tags (a, em, strong, span, br, sup, i) and drops
    the outer tag. A block that contains another block is not itself a unit.
    """
    class P(HTMLParser):
        def __init__(self):
            super().__init__(convert_charrefs=False)
            self.stack = []  # dicts
            self.units = []
            self.skip = 0
            self.title = []
            self.in_title = False
            self.metas = []

        def handle_starttag(self, tag, attrs):
            if tag in SKIP_TAGS:
                self.skip += 1
                return
            if self.skip:
                return
            attr_list = list(attrs)
            attrs = dict(attr_list)
            if tag == "title":
                self.in_title = True
            if tag == "meta":
                name = attrs.get("name") or attrs.get("property") or ""
                if name in {"description", "og:title", "og:description", "twitter:title", "twitter:description"}:
                    self.metas.append(attrs.get("content") or "")
            node = {"tag": tag, "attrs": attrs, "attr_list": attr_list, "parts": [], "blocks": 0}
            self.stack.append(node)

        def handle_endtag(self, tag):
            if tag in SKIP_TAGS and self.skip:
                self.skip -= 1
                return
            if self.skip:
                return
            if tag == "title":
                self.in_title = False
            for i in range(len(self.stack) - 1, -1, -1):
                if self.stack[i]["tag"] == tag:
                    node = self.stack.pop(i)
                    # drop anything wrongly left above? no, only pop this one
                    # if we skipped intermediates, pop them too as unclosed
                    while len(self.stack) > i:
                        self.stack.pop()
                    html = "".join(node["parts"])
                    self._consider(node, html)
                    if self.stack:
                        self.stack[-1]["parts"].append(_inline(node, html))
                        if node["tag"] in BLOCK or node["blocks"]:
                            self.stack[-1]["blocks"] += 1
                    break

        def handle_startendtag(self, tag, attrs):
            self.handle_starttag(tag, attrs)
            if tag not in SKIP_TAGS and self.skip == 0:
                self.handle_endtag(tag)

        def handle_data(self, data):
            if self.skip:
                return
            if self.in_title:
                self.title.append(data)
            if self.stack:
                self.stack[-1]["parts"].append(data)

        def handle_entityref(self, name):
            self.handle_data(f"&{name};")

        def handle_charref(self, name):
            self.handle_data(f"&#{name};")

        def _consider(self, node, html):
            tag = node["tag"]
            attrs = node["attrs"]
            classes = (attrs.get("class") or "").split()
            in_legend = any(
                "legend" in (s["attrs"].get("class") or "").split() for s in self.stack
            )
            in_nav = any(
                "nav" in (s["attrs"].get("class") or "").split() or s["tag"] == "nav"
                for s in self.stack
            )
            in_footer = any(s["tag"] == "footer" for s in self.stack)
            in_switch = "lang-switch" in classes or any(
                "lang-switch" in (s["attrs"].get("class") or "") for s in self.stack
            )
            keep = tag in BLOCK and node["blocks"] == 0 and not in_switch
            if tag == "span" and in_legend and node["blocks"] == 0 and not in_switch:
                keep = True
            if tag == "a" and in_nav and node["blocks"] == 0 and not in_switch:
                keep = True
            if tag == "div" and in_footer and node["blocks"] == 0 and self.stack and self.stack[-1]["tag"] == "footer":
                keep = True
            if keep and norm(html):
                self.units.append(norm(html))
            for attr in ("placeholder", "title", "aria-label"):
                val = attrs.get(attr)
                if val and norm(val):
                    self.units.append(norm(val))

    def _inline(node, html):
        tag = node["tag"]
        bits = []
        for key, value in node.get("attr_list") or []:
            if value is None:
                bits.append(f" {key}")
            else:
                bits.append(f' {key}="{value}"')
        if tag in {"br", "img", "hr", "input", "meta", "link", "source"}:
            return f"<{tag}{''.join(bits)}>"
        return f"<{tag}{''.join(bits)}>{html}</{tag}>"

    parser = P()
    parser.feed(path.read_text(encoding="utf-8"))
    parser.close()
    units = []
    if parser.title:
        units.append(norm("".join(parser.title)))
    units.extend(norm(m) for m in parser.metas if norm(m))
    units.extend(parser.units)
    # unique, stable order
    seen = set()
    out = []
    for unit in units:
        if unit in seen:
            continue
        seen.add(unit)
        out.append(unit)
    return out


# Account handles and ordinals the English page must not show.
# URLs are stripped first, so a Geneanet link may keep faust3.
# Bare tree usernames without a Geneanet citation are leaks; "Geneanet, tree lucile1950" is the desired form.
LEAK = re.compile(
    r"(?<!Geneanet, tree )(?<!Geneanet, arbre )(?<!Geneanet )(?<!tree )"
    r"(?:Lucile1950|\bFaust3\b|\bfaust3\b|\bdb8912\b)|"
    r"Man8rove|aimemarchal|"
    r"\bLOT\d+\b|I<sup>st</sup>|Louis Ist|Fiche complète|The record an ",
    re.I,
)
UI_KEYS = [
    "Fiche complète →",
    "Déplier",
    "Replier",
    "enfant",
    "enfants",
    "Cités dans la notice, sans fiche",
    "né",
    "mort",
    "date absente",
    "aussi",
    "soit",
    "sans millésime",
    "Axe chronologique",
    "Impossible de charger l’arbre",
    "sans date",
    "marchand",
    "L’arbre de Lucile, sur Geneanet",
    "L’arbre de Dubreuil, sur Geneanet",
    "L’arbre de Faust, sur Geneanet",
    "Un arbre en ligne",
    "Année de naissance d'Anne (Galeroz) Jasseron",
    "Naissance de Joseph, frère d'Étienne",
    "Naissance d'Aimé-Vincent-Gaspard",
    "Père d'Agathe : les deux lectures coexistent",
    "Listes d'enfants incomplètes côté épouse",
    "Le dossier écrit « Joseph (1725) »",
]
JS_PHRASES = [
    "Fiche complète →",
    "Cités dans la notice, sans fiche",
    "Déplier",
    "Replier",
    "sans millésime",
    "Axe chronologique",
    "Impossible de charger l’arbre",
    "date absente",
]


def strip_urls(text: str) -> str:
    return re.sub(r"https?://[^\s\"'<>]+", "", text)


def strip_quoted(text: str) -> str:
    """Drop quotations and italic titles so surrounding prose can be checked."""
    text = re.sub(r"«[^»]*»", " ", text)
    text = re.sub(r"“[^”]*”", " ", text)
    text = re.sub(r'"[^"]*"', " ", text)
    text = re.sub(r"<em>[^<]*</em>", " ", text, flags=re.I)
    text = re.sub(r"<i>[^<]*</i>", " ", text, flags=re.I)
    return text


# French (or FR/EN mixture) that must not remain as the English value.
# Deliberate keepers: écuyer, damoiseau, damoiselle; proper names with de;
# place names; Latin/Italian; French publication titles inside quotes / italics;
# street names (place du Chancelier); bibliographic cotes.
FRENCH_IN_EN = re.compile(
    r"(?i)(?<!\w)("
    r"pas de millésime|pas une naissance|aucun millésime|"
    r"baptême|mariage avec|contrat de mariage|testament de|"
    r"inhumé|inhumée|enseveli|décédé|trépassé|"
    r"\bchanoine\b|\bchâtelain\b|patrice napolitain|"
    r"mort-né|mort-née|mort en enfance|mort en bas âge|morte peu|"
    r"mort jeune|mort enfant|\bmeurt\b|"
    r"décédé en jeunesse|trépassé en|"
    r"knight de|lord de|witness de|son aîné of|"
    r"co-seigneur|coseigneur|"
    r"laboureur|cultivateur|"
    r"prévôt|commandeur|protonotaire|"
    r"janvier|février|août|septembre|octobre|novembre|décembre|"
    r"\bpère de\b|\bmère de\b|\bfils de\b|\bfille de\b|"
    r"juge de paix|vice-présidente|tribunal judiciaire|"
    r"† après|aussi listé|"
    r"Il épouse|Elle épouse|Il est le|Elle est la|"
    r"Genmarenostrum le|Genmarenostrum la|"
    r"branche éteinte|monument funèbre|majordome de|"
    r"fils aîné|Noble d’Aranc|Chevalier d’Aix|tête de la|"
    r"Titulaire de lettres|valet du roi|"
    r"consul d’Aix|capitaine de galères|commandeur des|"
    r"Chanoinesse|Fille mort-née|Fils mort-né|"
    r"Patrice napolitain|Mort en enfance|"
    r"de ducs de|des ducs de|Des princes|Des barons|"
    r"anoblissement|Graphies|"
    r"La tradition|Le registre|L’index|La requête|"
    r"n’est pas|pas sa date|pas un acte|"
    r"Visite de|"
    r"apostolique|before la|Souche des|"
    r"\ben\s+1\d{3}\b|\ben\s+2\d{3}\b|"
    r"\bdès\b|\bpuis\b|\bdit\b|"
    r"\bet baron\b|\bet duc\b|\bet comte\b|"
    r"confirmée|confirmé at|"
    r"\bmoniale\b|\breligieuse\b|\bsupérieure\b|\bsœur\b|"
    r"\baumônier\b|\bvicaire\b|\barchidiacre\b|\bbâtisseur\b|"
    r"ès droits|de État|en Genevois|"
    r"\bchambellan\b|\bambassadeur\b|"
    r"chevalier des|chevalier de Jérusalem|campagnes de|"
    r"capitaine de|amiral de|\bétendard\b|\bélu\b|"
    r"\béteinte\b|\bdéfenseur\b|\bauprès\b|"
    r"\bcomte de\b|\bduc de\b|prince d[’']|"
    r"\b\d+e\s+(?:prince|marquis|seigneur)\b|"
    r"\bIer\b|\b13rd\b|\b12nd\b|\b11nd\b|"
    r"\bSeconde\b|seconde wife|\bPremière\b|"
    r"titres reconnus|au service|placitum comtal|"
    r"\bdonateur\b|chapitre non|\bdéfunt\b|"
    r"dame française|noble milite|Noble de Aix|"
    r"around vers|\bjusticier\b|maréchal en|"
    r"\bgentilhomme\b|Nécrologe|registre Menotey|"
    r"co-purchaser en|maison-forte|roi de Bohême|"
    r"ordre de Cluny|Porte l'|non nommé|"
    r", puis|Provence, puis|"
    r"gouvernante|filleul de|régiment de|"
    r"dame palais|dame du palais|duchesse de|"
    r"maître d[’']hôtel|maréchal de camp|\bmaréchal\b|"
    r"Fidélité|\bcomte\s+[A-Z]|"
    r"Wife of comte|Daughter of comte|of comte|"
    r"Wife of président|duc of Savoy|lieutenant régiment|"
    r"meurt sans|"
    r"inventeur|desservant|sans descendance|"
    r"parmi le|Prioré|généalogie maison|"
    r"Titulaire bagliva|archiviste reine|"
    r"Bishop de|Prior de Aspres|castellan de|"
    r"Pierre le secrétaire|diocèse |"
    r"en religion (?!fra )|confesseur duke|théologien|"
    r"selon nobili-napoletani"
    r")(?![\w’'-])"
)


def _deliberate_french(text: str) -> bool:
    """Bibliographic titles, street names, established office words kept as-is."""
    if "Enquêtes de Charles Ier" in text:
        return True
    if "place du Chancelier" in text:
        return True
    # French publication titles cited as titles.
    if re.search(r"(?i)Cartulaire de (?:Saint-|Conques)", text):
        return True
    if re.search(r"(?i)<em>[^<]*Cartulaire[^<]*</em>", text):
        return True
    if re.search(r"(?i)Généalogie de la Mayson de Picon", text):
        return True
    if re.search(r"(?i)Mémoires et documents(?: de Genève)?", text):
        return True
    if re.search(r"(?i)Archives généalogiques et historiques", text):
        return True
    if re.search(r"(?i)Histoire de Bresse et de Bugey", text):
        return True
    if re.search(r"(?i)Dictionnaire historique de la Suisse", text):
        return True
    if re.search(r"(?i)Savoie française, histoire", text):
        return True
    # Source phrase kept with French office title, as on the deed.
    if "abbé de Pingon, comte de Lyon" in text:
        return True
    return False


def walk_english(obj, where, found):
    if isinstance(obj, dict):
        for key, value in obj.items():
            walk_english(value, f"{where} {key}", found)
    elif isinstance(obj, list):
        for value in obj:
            walk_english(value, where, found)
    elif isinstance(obj, str):
        hit = LEAK.search(strip_urls(obj))
        if hit:
            found.append(f"en {where}: {hit.group(0)}")


def french_leftovers(obj, where, found):
    if isinstance(obj, dict):
        for key, value in obj.items():
            french_leftovers(value, f"{where}.{key}" if where else key, found)
    elif isinstance(obj, list):
        for i, value in enumerate(obj):
            french_leftovers(value, f"{where}[{i}]", found)
    elif isinstance(obj, str):
        if _deliberate_french(obj):
            return
        probe = strip_quoted(strip_urls(obj))
        hit = FRENCH_IN_EN.search(probe)
        if hit:
            found.append(f"french {where}: {hit.group(0)!r} :: {obj[:120]}")


def rendered_gaps(strings_en, html_en, people_en):
    gaps = []
    catalog = strings_en | html_en
    for key in UI_KEYS:
        if key not in catalog:
            gaps.append(f"ui {key}")
    for name in ("assets/people.js", "assets/tree.js", "assets/dates.js"):
        text = (ROOT / name).read_text(encoding="utf-8")
        bare = re.sub(r"""tr\(\s*(['"])(?:\\.|(?!\1).)*\1\s*\)""", "", text)
        for phrase in JS_PHRASES:
            if phrase in bare:
                gaps.append(f"js {name}: {phrase}")
    tree = (ROOT / "assets/tree.js").read_text(encoding="utf-8")
    if "tr(flag)" not in tree:
        gaps.append("js assets/tree.js: year flag not passed through tr()")
    walk_english(people_en, "people", gaps)
    walk_english(html_en, "html", gaps)
    walk_english(strings_en, "strings", gaps)
    return gaps


def load_json(path: Path):
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def main():
    dump = None
    if "--dump" in sys.argv:
        dump = Path(sys.argv[sys.argv.index("--dump") + 1])
    html_en = load_json(ROOT / "locales/en/html.json")
    strings_en = load_json(ROOT / "locales/en/strings.json")
    people_en = load_json(ROOT / "locales/en/people.json")
    hashes = load_json(ROOT / "locales/en/hashes.json")
    catalog = html_en | strings_en

    missing = []
    stale = []
    dumped = {}
    for name in PAGES:
        path = ROOT / name
        if not path.exists():
            continue
        units = simple_units(path)
        dumped[name] = units
        for unit in units:
            if unit not in catalog:
                missing.append(f"html {name}: {unit[:160]}")
            elif hashes.get(unit) and hashes.get(unit) != sha(unit):
                stale.append(f"html {name}: {unit[:160]}")

    family = json.loads((ROOT / "data/family.json").read_text(encoding="utf-8"))
    for person in family["people"]:
        for field in ("summary", "occupation", "dateNote"):
            text = (person.get(field) or "").strip()
            if not text:
                continue
            key = f"{person['id']}.{field}"
            got = (people_en.get(person["id"]) or {}).get(field) or ""
            if not got:
                missing.append(f"person {key}")
            elif hashes.get(key) and hashes.get(key) != sha(text):
                stale.append(f"person {key}")
        # Descriptive given labels (stillborn, etc.) need an English given when set.
        given = (person.get("given") or "").strip()
        if re.search(r"(?i)mort-né|mort-née|témoin de |\bdit\b|\bIer\b", given):
            key = f"{person['id']}.given"
            got = (people_en.get(person["id"]) or {}).get("given") or ""
            if not got:
                missing.append(f"person {key}")
            elif hashes.get(key) and hashes.get(key) != sha(given):
                stale.append(f"person {key}")
    for branch in family["branches"]:
        for field in ("label", "note"):
            key = f"branch.{branch['id']}.{field}"
            got = ((people_en.get("_branches") or {}).get(branch["id"]) or {}).get(field) or ""
            if not got:
                missing.append(f"{key}")
            elif hashes.get(key) and hashes.get(key) != sha(branch.get(field) or ""):
                stale.append(key)
    for group in family.get("dateAudit", {}).get("claimedGroups", []):
        for field in ("title", "note"):
            key = f"group.{group['id']}.{field}"
            got = ((people_en.get("_groups") or {}).get(group["id"]) or {}).get(field) or ""
            if not got:
                missing.append(key)
            elif hashes.get(key) and hashes.get(key) != sha(group.get(field) or ""):
                stale.append(key)

    missing.extend(rendered_gaps(strings_en, html_en, people_en))

    french = []
    french_leftovers(people_en, "people", french)
    french_leftovers(html_en, "html", french)
    french_leftovers(strings_en, "strings", french)
    notices = load_json(ROOT / "pieces/name-tree/notices.json")
    for nid, rec in notices.items():
        if not isinstance(rec, dict):
            continue
        for field in ("title", "summary"):
            block = rec.get(field) or {}
            if isinstance(block, dict) and isinstance(block.get("en"), str):
                french_leftovers(block["en"], f"notices.{nid}.{field}", french)

    if dump:
        dump.write_text(json.dumps(dumped, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"wrote {dump}")
    print(f"missing {len(missing)}")
    print(f"stale {len(stale)}")
    print(f"french_in_en {len(french)}")
    for line in missing[:80]:
        print("MISSING", line)
    for line in stale[:40]:
        print("STALE", line)
    for line in french[:80]:
        print("FRENCH", line)
    return 1 if missing or stale or french else 0


if __name__ == "__main__":
    sys.exit(main())

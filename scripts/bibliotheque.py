#!/usr/bin/env python3
"""La bibliothèque de l'Archive : toute source citée sur le site y figure, avec ses copies et les pages qui la citent.

  python3 scripts/bibliotheque.py            écrit la section entre les repères de recherche.html
  python3 scripts/bibliotheque.py --verifier  échoue si une source citée manque, ou si un texte n'a pas de source

Règle du propriétaire, 31 XII 2026 : toute source trouvée ou employée est gardée dans l'Archive et citée là où elle sert.
Textes entiers : pieces/bibliotheque/textes/ID.txt.gz, un par livre d'Internet Archive libre de droits.
Passages : pieces/bibliotheque/passages/ID.txt. Titres à corriger, doubles et livres encore protégés : catalogue.json.
"""
import ast, collections, html, json, os, pathlib, re, sys, urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent.parent
os.chdir(ROOT)
sys.path[:0] = ["scripts", "scripts/films/crayon"]
PAGES = [("monographie.html", "Histoire", "History"), ("chapitres.html", "Chapitres", "Chapters"),
         ("guichenon.html", "Manuscrits", "Manuscripts"), ("arbre.html", "Arbre", "Tree"),
         ("voyage.html", "Voyage", "Journey"), ("recherche.html", "Galerie", "Gallery")]
DEB, FIN = "<!-- bibliotheque -->", "<!-- /bibliotheque -->"
BIB = pathlib.Path("pieces/bibliotheque")
CAT = json.load(open(BIB / "catalogue.json"))
STR = json.load(open("locales/en/strings.json"))
esc = lambda s: html.escape(s, quote=True)
texte = lambda t: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", t))).strip()
bi = lambda f, e: f if f == e else f'<span lang="fr" data-fr>{f}</span><span lang="en" data-en>{e}</span>'
HORS = re.compile(r"archopoia\.github\.io|skills\.sh|fonts\.g|schema\.org|w3\.org|hugues-de-pingon\.com")


def cle(u):
    """Une même source sous plusieurs adresses ne fait qu'une ligne."""
    u = html.unescape(u).split("#")[0]
    u = re.sub(r"^https?://(www\.)?", "", u).rstrip("/")
    m = re.match(r"archive\.org/(?:details|stream|download)/([^/?]+)", u)
    if m:
        return "archive.org/details/" + CAT["doubles"].get(m[1], m[1])
    return urllib.parse.unquote(u).rstrip("=")


def sans_biblio(t):
    return re.sub(re.escape(DEB) + ".*?" + re.escape(FIN), "", t, flags=re.S)


def releve():
    """cle -> url, libellés, lieux de citation ; et les cotes citées sans lien."""
    R = collections.defaultdict(lambda: {"url": "", "lab": collections.Counter(), "ou": collections.OrderedDict()})
    nus, locaux = collections.Counter(), collections.defaultdict(lambda: ["", collections.OrderedDict()])
    def pose(u, lab, ou, poids=1):
        if HORS.search(u):
            return
        r = R[cle(u)]
        if not r["url"] or len(u) < len(r["url"]):
            r["url"] = html.unescape(u)
        if lab:
            r["lab"][lab] += poids
        r["ou"][ou] = 1
    galerie = sans_biblio(open("recherche.html").read())
    for f, fr, en in PAGES:
        t = re.sub(r"<script.*?</script>|<header.*?</header>|<footer.*?</footer>|<!--.*?-->", "", sans_biblio(open(f).read()), flags=re.S)
        ici = ""
        for m in re.finditer(r'<(?:section|h[1-4]|figure)[^>]*?\bid="([^"]+)"|<a\b[^>]*?href="([^"]+)"[^>]*>(.*?)</a>|<p class="src">(.*?)</p>', t, re.S):
            if m[1]:
                if f == "recherche.html" or not m[0].startswith("<figure"):
                    ici = m[1]
                continue
            ou = (f, ici)
            liens = [(m[2], m[3])] if m[2] else re.findall(r'<a\b[^>]*?href="([^"]+)"[^>]*>(.*?)</a>', m[4], re.S)
            for u, l in liens:
                if u.startswith("http"):
                    pose(u, texte(l), ou)
                elif u.startswith("pieces/") and f != "recherche.html" and u.split("#")[0] not in galerie:
                    a = locaux[u.split("#")[0]]; a[0] = a[0] or texte(l); a[1][ou] = 1
            if m[4]:
                for bout in re.split(r"\s·\s", m[4]):
                    if "<a" not in bout and len(texte(bout)) > 12:
                        nus[texte(bout)] += 1
    for p in json.load(open("data/family.json"))["people"]:
        ou = ("arbre.html", p["id"])
        for s in p.get("sources") or []:
            u, l = (s.get("url") or "", s.get("label") or "") if isinstance(s, dict) else ("", s)
            if u.startswith("http"):
                pose(u, l, ou, 2)
            elif u.startswith("pieces/"):
                if u.split("#")[0] not in galerie:
                    a = locaux[u.split("#")[0]]; a[0] = a[0] or l; a[1][ou] = 1
            elif not u:
                nus[l] += 1
        for u in re.findall(r'https?://[^\s"\'<>\\]+', json.dumps({k: v for k, v in p.items() if k != "sources"}, ensure_ascii=False)):
            pose(u.rstrip(").,;"), "", ou)
    for i, n in json.load(open("pieces/name-tree/notices.json")).items():
        for u, l in re.findall(r'href=\\"(https?://[^"\\]+)\\"[^>]*>(.*?)</a>', json.dumps(n, ensure_ascii=False)):
            pose(u, texte(l), ("chapitres.html", "nom-" + i))
    return R, nus, locaux


def notes_seules(R):
    out = set()
    for f in pathlib.Path("pieces/sources").glob("*.md"):
        for u in re.findall(r"https?://(?:www\.)?archive\.org/(?:details|stream|download)/[\w.-]+|https?://gallica\.bnf\.fr/ark:/12148/\w+", f.read_text()):
            k = cle(u.rstrip("."))
            if k not in R and not any(x.startswith(k + "/") for x in R) and k not in CAT["notes_tues"]:
                out.add(k)
    return out


VAGUE = re.compile(r"^(internet archive|texte|source|notice|pdf|gallica|ia|hal|mirador|osm|nominatim|même|manifeste|le |la |lot|vue|t\. |$)", re.I)
def titre(k, r):
    if k in CAT["titres"]:
        return CAT["titres"][k]
    labs = sorted(r["lab"].items(), key=lambda x: (bool(VAGUE.match(x[0])), len(x[0]) < 14, -x[1], len(x[0])))
    t = labs[0][0] if labs else k
    if k.startswith("archives.savoie.fr") and "Archives" not in t:
        t = "Archives de la Savoie, " + t
    if k.startswith("mirador.") and "Montpellier" not in t:
        t = "Montpellier, H 97, " + t[0].lower() + t[1:]
    if "openstreetmap.org" in k:
        t = "OpenStreetMap, " + (urllib.parse.parse_qs(k.split("?")[-1]).get("q") or [t.split(", ")[-1]])[0]
    if k.startswith("ged.scdi"):
        t = "Montpellier, H 97, manifeste " + k.split("/")[-2 if k.endswith("manifest") else -1]
    if k.startswith("blasonariosubalpino.it") and re.search(r"jpg$", k, re.I):
        t = "Blasonario subalpino, planche " + k.split("/")[-1].rsplit(".", 1)[0]
    return t[0].upper() + t[1:]


GENRES = [
 ("livres", "Livres, chartes et recueils imprimés", "Books, charters and printed collections",
  r"archive\.org/|gallica|books\.google|hathitrust|handle\.net|digitale-samm|wikisource|remacle|lacabalesta|actasanctorum|catalogue\.bnf|donbosco|jesusmarie|citedulivre|storiapatria|shsr\.ch|guyenne\.fr|accademiapont|academiesavoie|clariond|gasconrolls|regionalgesch|colenda|voltaireathome|republicofletters|numelyo|coats-of-arms|adeline-livres|columbusrare|sindone\.uni"),
 ("fonds", "Fonds d’archives et manuscrits", "Archives and manuscripts",
  r"^archives|francearchives|calames|ccfr|arca\.irht|archiviodistato|mirador|ged\.scdi|badigit|pop\.culture|patrimoines\.savoie|legifrance|lebugey|officiersgrep"),
 ("travaux", "Travaux d’historiens et thèses", "Historians’ works and theses",
  r"hal\.science|doi\.org|cairn|openedition|peterlang|academia\.edu|cinumed|sabaudia|iris\.unito|vivant\.it|shaarl|treccani|hls-dhs|deutsche-bio|fasg|groups\.google|salzstrasse|henrysuter|genealogie-aveyron|histoires-alsace|maitron|tcd\.ie|centrejean|uppsatser|fenouillet|monnet\.free|jaques\."),
 ("arbres", "Arbres en ligne", "Online family trees", r"geneanet"),
 ("sites", "Notices, images et sites", "Entries, images and websites", r""),
]


def anglais(t):
    if t in STR:
        return STR[t]
    for a, b in CAT["anglais"]:
        t = t.replace(a, b)
    return t


def lien_ou(ou):
    parp = collections.OrderedDict()
    for f, i in ou:
        parp.setdefault(f, []).append(i)
    noms = {f: (fr, en) for f, fr, en in PAGES}
    out = []
    for f, ids in parp.items():
        a = [f'<a href="{f}{"#" + i if i else ""}">{bi(*noms[f]) if n == 0 else n + 1}</a>' for n, i in enumerate(ids[:6])]
        out.append(" ".join(a) + ("…" if len(ids) > 6 else ""))
    return " · ".join(out)


def ligne(k, r):
    t = titre(k, r)
    en = anglais(t)
    copies = ""
    m = re.match(r"archive\.org/details/(.+)", k)
    if m:
        for d, f, e, x in (("textes", "texte entier", "full text", ".txt.gz"), ("passages", "passages relevés", "passages found", ".txt")):
            q = BIB / d / (m[1] + x)
            if q.exists():
                h = f"{BIB}/lire.html?l={m[1]}" if d == "textes" else q
                copies += f' <a class="copie" href="{h}">{bi(f, e)}</a>'
    return (f'<div class="ouvrage"><a href="{esc(r["url"])}" rel="noopener">{bi(esc(t), esc(en))}</a>{copies}'
            f'<span class="cite-dans">{lien_ou(r["ou"])}</span></div>')


JUNK = re.compile(r"^pieces/|\.md\b|^Summary|^chapitres|^monographie|mémoire de la famille|^Geneanet|^Notice de maison|^dig-|^Dossier du|^extraits|\.html", re.I)
def cotes(nus):
    G = collections.Counter()
    for s, n in nus.items():
        if JUNK.search(s) or s in CAT["cotes_tues"]:
            continue
        G[re.split(r"[,.]? (?:chap\. III|p\. ?\[?\d|pp\. |f\. ?\d|feuillets? \d|Transcription du)", s)[0].rstrip(" .,;:")] += n
    vus = {}
    for s in G:
        vus.setdefault(re.sub(r"\W+", "", s.lower()), s)
    return sorted(vus.values(), key=lambda s: re.sub(r"^\W+", "", s).lower())


# --- films et voyage : chaque récit renvoie aux textes et aux fiches qui portent ses sources
def recits():
    from recits_a import A
    from recits_b import B
    from recits_c import D
    F = collections.OrderedDict()
    code = ast.parse(open("scripts/integrate_films.py").read())  # lu, pas exécuté : ce script écrit des pages
    for n in code.body:
        if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "FILMS":
            for f in n.value.elts:
                ch = [c.value for c in ast.walk(ast.Tuple(f.elts[2:5], ast.Load())) if isinstance(c, ast.Constant) and isinstance(c.value, str)]
                ids = [c.args[0].value for c in ast.walk(ast.Tuple(f.elts[2:5], ast.Load())) if isinstance(c, ast.Call)]
                F[f.elts[0].value] = (f.elts[3].value, f.elts[5].value, list(dict.fromkeys(ids + re.findall(r'arbre\.html#([\w-]+)', " ".join(ch)))))
    for r in [*A, *B, *D]:
        F[r[0]] = (texte(r[4]), texte(r[5]), re.findall(r"\[([\w-]+)\|", r[6]))
    for k, v in CAT["films"].items():
        t = F[k]
        F[k] = (t[0], t[1], list(dict.fromkeys(t[2] + v)))
    return F


def voyage(F):
    src = open("scripts/voyage/src/recit.js").read()
    out = []
    for m in json.load(open("scripts/voyage/scenario.json")):
        s = m["source"]
        a = re.search(r'"%s": \{"n": \d+, "a": \["([^"]*)", "([^"]*)"\], "l": \["([^"]*)", "([^"]*)"\]' % re.escape(m["id"]), src)
        sec = [("chapitres.html" if "chapitres" in s and not x[0] else x[0] or "monographie.html", x[1]) for x in re.findall(r"(chapitres\.html|monographie\.html)?#([\w-]+)", s)]
        pers = [x for b in re.findall(r"family\.json : ([^;]+)", s) for x in re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)*", re.sub(r"\(.*", "", b))]
        for b in re.findall(r"(?:recits_[abc]|integrate_films)\.py : ([\w, -]+)", s):
            for x in b.split(","):
                pers += F.get(x.strip().split(" ")[0], ("", "", []))[2]
        notes = re.findall(r"pieces/sources/[\w/.-]+\.(?:md|txt)", s)
        libre = [x.strip() for x in s.split(" ; ") if not re.search(r"scripts/|family\.json|pieces/|\.html|et #", x)]
        out.append((m["id"], a.groups(), list(dict.fromkeys(sec)), list(dict.fromkeys(pers)), notes, libre))
    return out


def construit():
    R, nus, locaux = releve()
    fam = {p["id"]: p for p in json.load(open("data/family.json"))["people"]}
    nom = lambda i: esc(" ".join(x for x in (fam[i].get("given"), fam[i].get("particle"), fam[i].get("family")) if x))
    o = [DEB, '<section id="tab-bibliotheque" class="proof-panel" data-proof="bibliotheque">',
         '<h2 id="bibliotheque">Bibliothèque : toutes les sources du site</h2>',
         '<div class="archive-meta"><span class="archive-cat-label">Pièces</span><a class="archive-anchor" href="#bibliotheque">#bibliotheque</a></div>',
         '<p>Chaque livre, charte, registre ou étude que cite le site est rangé ici, avec les pages où il sert. Quand un livre ancien est libre de droits, le site en garde le texte entier.</p>',
         '<p class="note">Les textes entiers viennent d’Internet Archive. Ils ont été lus par une machine : la page imprimée fait foi. Des œuvres encore protégées, le site ne garde que le lien et de courts passages.</p>']
    plan = len(o)
    reste = dict(R)
    for g, fr, en, rx in GENRES:
        ks = [k for k in reste if re.search(rx, k)]
        if not ks:
            continue
        o.append(f'<h3 id="biblio-{g}">{fr}</h3>')
        if g == "arbres":
            T = collections.defaultdict(list)
            for k in ks:
                T[re.sub(r"^[^/]+/", "", k).split("?")[0]].append(k)
            for t in sorted(T):
                L = []
                for k in sorted(T[t]):
                    q = urllib.parse.parse_qs(k.split("?")[-1])
                    n = " ".join((q.get("p", [""])[0] + " " + q.get("n", [""])[0]).split()).title() or titre(k, R[k])
                    L.append(f'<a href="{esc(R[k]["url"])}" rel="noopener">{esc(n)}</a>')
                o.append(f'<div class="ouvrage">Geneanet, {esc(t)} : {" · ".join(L)}</div>')
        else:
            for k in sorted(ks, key=lambda k: re.sub(r"^\W+", "", titre(k, R[k])).lower()):
                o.append(ligne(k, R[k]))
        for k in ks:
            del reste[k]
    # livres trouvés dans les notes de recherche et que les pages ne citent pas
    lus = sorted((CAT["titres"].get(k, k), k) for k in notes_seules(R))
    if lus:
        o.append('<h3 id="biblio-lus">Autres ouvrages lus pendant les recherches</h3>')
        o.append('<p class="note">Le nom n’y paraît pas toujours : ils sont gardés pour que l’on sache où l’on a déjà cherché.</p>')
        for t, k in lus:
            o.append(ligne(k, {"url": "https://" + k, "lab": collections.Counter({t: 1}), "ou": {}}))
    interdits = set(re.findall(r"Disallow: /(\S+\.md|\S+/)", open("robots.txt").read()))
    locaux = {u: v for u, v in locaux.items() if not (u.endswith(".md") and any(u.startswith(i) for i in interdits))}
    if locaux:
        o.append('<h3 id="biblio-gardees">Pages, extraits et notes gardés par le site</h3>')
        for u, (l, ou) in sorted(locaux.items(), key=lambda x: x[0]):
            nomf = CAT["locaux"].get(u) or u.split("/")[-1].rsplit(".", 1)[0].replace("-", " ").replace("_", " ")
            o.append(f'<div class="ouvrage"><a href="{esc(u)}">{bi(esc(nomf[0].upper() + nomf[1:]), esc(anglais(nomf[0].upper() + nomf[1:])))}</a><span class="cite-dans">{lien_ou(ou)}</span></div>')
    o.append('<h3 id="biblio-cotes">Cotes et ouvrages cités sans lien</h3>')
    o.append('<p class="note">Ces pièces se lisent en salle, ou dans des livres qui ne sont pas en ligne.</p>')
    for s in cotes(nus):
        o.append(f'<div class="ouvrage">{esc(s)}</div>')
    F = recits()
    o.append('<h3 id="sources-films">Les sources des films</h3>')
    o.append('<p class="note">Le récit de chaque film suit les fiches nommées ici, et chaque fiche donne ses sources.</p>')
    for k, (fr, en, ids) in F.items():
        o.append(f'<div class="ouvrage" id="src-film-{k}">{bi(esc(fr), esc(en))}<span class="cite-dans">{" · ".join(cible(x, nom) for x in ids)}</span></div>')
    o.append('<h3 id="sources-voyage">Les sources du voyage</h3>')
    o.append('<p class="note">Chaque moment du voyage renvoie au chapitre ou à la fiche qui porte ses sources.</p>')
    for i, (afr, aen, lfr, len_), sec, pers, notes, libre in voyage(F):
        L = [f'<a href="{f}#{x}">{bi("Chapitre", "Chapter") if f.startswith("chap") else bi("Histoire", "History")}</a>' for f, x in sec]
        L += [cible(x, nom) for x in pers[:8]] + [f'<a href="{n}">{bi("note de lecture", "reading note")}</a>' for n in notes] + [esc(x) for x in libre]
        o.append(f'<div class="ouvrage" id="src-voyage-{i}">{bi(esc(afr + ", " + lfr), esc(aen + ", " + len_))}<span class="cite-dans">{" · ".join(L)}</span></div>')
    o += ["</section>", FIN]
    o.insert(plan, '<nav class="chapitre-plan" aria-label="Dans la bibliothèque">' + " ".join(
        f'<a href="#{i}">{t}</a>' for i, t in re.findall(r'<h3 id="([^"]+)">(.*?)</h3>', "\n".join(o))) + "</nav>")
    return "\n".join(o), R, F


def cible(x, nom):
    if "#" in x:
        return f'<a href="{x}">{bi("Chapitre", "Chapter") if x.startswith("chap") else bi("Histoire", "History")}</a>'
    return f'<a href="arbre.html#{x}">{nom(x)}</a>'


def fautes(R, F):
    e = []
    fam = {p["id"]: p for p in json.load(open("data/family.json"))["people"]}
    e += [f"fiche sans source : {i}" for i, p in fam.items() if not p.get("sources")]
    ids = {f: set(re.findall(r'\bid="([^"]+)"', open(f).read())) for f in ("chapitres.html", "monographie.html")}
    def bon(x):
        if "#" in x:
            f, a = x.split("#"); return a in ids[f]
        return x in fam
    e += [f"film sans source : {k}" for k, v in F.items() if not v[2]]
    e += [f"film {k} : cible absente {x}" for k, v in F.items() for x in v[2] if not bon(x)]
    for i, _, sec, pers, notes, libre in voyage(F):
        if not (sec or pers or notes or libre):
            e.append(f"moment du voyage sans source : {i}")
        e += [f"voyage {i} : cible absente {x}" for x in [*(f + "#" + a for f, a in sec), *pers] if not bon(x)]
    # sections de texte : une ligne de sources dans la section, ou dans la grande section qui la contient
    for f in ("chapitres.html", "monographie.html"):
        t = re.sub(r"<script.*?</script>|<nav.*?</nav>|<figure class=\"film\".*?</figure>|<!--.*?-->", "", open(f).read(), flags=re.S)
        for b in re.split(r"(?=<h[23][ >])", t)[1:]:
            tit = texte(re.match(r"<h[23].*?</h[23]>", b, re.S)[0])
            if len(texte(b).split()) > 60 and 'class="src"' not in b and tit not in CAT["sans_ligne"]:
                e.append(f"{f} : section sans ligne de sources : {tit}")
    for f in re.findall(r'"(pieces/[^"#?]+)', open("recherche.html").read()):
        if not os.path.exists(html.unescape(urllib.parse.unquote(f))):
            e.append(f"fichier absent : {f}")
    for k in [*R, *notes_seules(R)]:
        if k not in R and k not in CAT["titres"]:
            e.append(f"titre à donner dans catalogue.json : {k}")
        m = re.match(r"archive\.org/details/(.+)", k)
        if m and not (BIB / "textes" / (m[1] + ".txt.gz")).exists() and m[1] not in CAT["proteges"]:
            e.append(f"livre sans copie : {m[1]}")
    return e


if __name__ == "__main__":
    bloc, R, F = construit()
    page = open("recherche.html").read()
    if "--verifier" in sys.argv:
        e = fautes(R, F)
        if bloc not in page:
            e.insert(0, "recherche.html n'est pas à jour : relancer python3 scripts/bibliotheque.py")
        print("\n".join(e) or f"bibliothèque complète : {len(R)} sources")
        sys.exit(bool(e))
    if DEB in page:
        page = page[:page.index(DEB)] + bloc + page[page.index(FIN) + len(FIN):]
    else:
        fin = page.index("</section>", page.index('<section id="tab-toponymie"')) + len("</section>")  # en dernier : la liste est longue
        page = page[:fin] + "\n\n" + bloc + page[fin:]
    open("recherche.html", "w").write(page)
    print(len(R), "sources écrites")

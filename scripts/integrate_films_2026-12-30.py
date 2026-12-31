#!/usr/bin/env python3
"""Pose les films au crayon dans l'Histoire et les Chapitres, et leurs légendes dans le catalogue anglais.

Relançable : la figure d'un film déjà posé est refaite à sa place.
Pas de mention « dessin d'imagination » (demande du propriétaire) ; la légende dit ce que porte la source.
"""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from i18n_status import norm, sha

T = lambda i, s: f'<a href="arbre.html#{i}">{s}</a>'
M, C = "monographie.html", "chapitres.html"

# clé, page, repère (la figure se pose après la ligne qui le contient), titre fr, légende fr, titre en, légende en
FILMS = [
 ("artaude", C, 'arbre.html#artaude-fille-henry">Artauda de Pingon',
  "Artaude et le pain changé en fleurs",
  f"{T('artaude-fille-henry','Artaude')} porte aux pauvres le pain de sa table. Son époux la surprend, et le pain de son tablier devient œillets, roses et violettes. C’est la légende que rapporte le mémoire de Cusy, vers 1660.",
  "Artaude and the bread that turned to flowers",
  f"{T('artaude-fille-henry','Artaude')} carries bread from her table to the poor. Her husband catches her, and the bread in her apron turns to carnations, roses and violets. This is the legend told in the Cusy memoir, about 1660."),
 ("philibert", C, '<h3 id="filiberto-historiographe">',
  "Emmanuel-Philibert, l’historiographe",
  f"Le 23 avril 1560, à Labalme, {T('emmanuel-philibert','Emmanuel-Philibert')} épouse {T('philiberte-du-breul','Philiberte du Breul')}. Il écrit ensuite l’histoire de Turin et celle de la maison, qu’il fait commencer à Aix en 1225.",
  "Emmanuel-Philibert, the historiographer",
  f"On 23 April 1560, at Labalme, {T('emmanuel-philibert','Emmanuel-Philibert')} marries {T('philiberte-du-breul','Philiberte du Breul')}. He goes on to write the history of Turin and that of the house, which he begins at Aix in 1225."),
 ("duel", C, 'href="arbre.html#charles-emmanuel-pingon">Charles-Emmanuel</a> est chevalier',
  "Le duel de 1598",
  f"En septembre 1598, entre Gières et Grenoble, Dom Philippin de Savoie se bat contre Créquy. {T('charles-emmanuel-pingon','Charles-Emmanuel de Pingon')} est son second, d’après Guichenon et le tapuscrit de Pierre-Henri de Pingon.",
  "The duel of 1598",
  f"In September 1598, between Gières and Grenoble, Dom Philippin of Savoy fights Créquy. {T('charles-emmanuel-pingon','Charles-Emmanuel de Pingon')} is his second, according to Guichenon and the typescript of Pierre-Henri de Pingon."),
 ("foire", C, 'Aymé, capitaine au régiment de Savoie',
  "La foire de Cusy, 25 juin 1651",
  f"Au temps de {T('jacques-sylvestre-cusy','Jacques-Sylvestre')} et de {T('claude-eugene-cusy','Claude-Eugène')}, l’avocat Charvet est bâtonné en pleine foire de Cusy. L’affaire va jusqu’au Sénat de Savoie. Le texte ne dit pas qui tient le bâton. Le récit est au tapuscrit de Pierre-Henri de Pingon, pages 190 et 191.",
  "The fair at Cusy, 25 June 1651",
  f"In the days of {T('jacques-sylvestre-cusy','Jacques-Sylvestre')} and {T('claude-eugene-cusy','Claude-Eugène')}, the lawyer Charvet is beaten with a stick in the middle of the Cusy fair. The case goes up to the Senate of Savoy. The text does not say who held the stick. The story is in the typescript of Pierre-Henri de Pingon, pages 190 and 191."),
 ("abeilles", C, 'Claude-Eugène, qui se nomme dans ses vers',
  "Le chevalier des Abeilles",
  f"{T('claude-eugene-cusy','Claude-Eugène')}, baron de Cusy, signe ses vers du nom de chevalier des Abeilles. Le mémoire de la maison le dit présent à Saint-Jean-de-Luz pour la paix avec l’Espagne et le contrat de mariage de Louis XIV et de Marie-Thérèse.",
  "The Knight of the Bees",
  f"{T('claude-eugene-cusy','Claude-Eugène')}, baron of Cusy, calls himself in his verses the Knight of the Bees. The family memoir places him at Saint-Jean-de-Luz for the peace with Spain and the marriage contract of Louis XIV and Maria Theresa."),
 ("rousseau", C, 'Moréri, en 1759, appelle le commandeur des Feuillets',
  "L’élève de Jean-Jacques Rousseau",
  f"À Chambéry, en 1738 et 1739, {T('marie-hyacinthe-malte','François-Marie-Hyacinthe')} prend des leçons auprès de Jean-Jacques Rousseau, d’après le tapuscrit de Pierre-Henri de Pingon. Il sert ensuite l’ordre de Malte comme capitaine de galères, puis comme commandeur des Feuillets.",
  "The pupil of Jean-Jacques Rousseau",
  f"At Chambéry, in 1738 and 1739, {T('marie-hyacinthe-malte','François-Marie-Hyacinthe')} takes lessons from Jean-Jacques Rousseau, according to the typescript of Pierre-Henri de Pingon. He then serves the Order of Malta as a galley captain, and later as commander of Les Feuillets."),
 ("voltaire", C, 'Le 7 décembre 1764, Voltaire dit à d’Argental',
  "Une lettre de Voltaire",
  "Le 22 mars 1761, Voltaire écrit de Ferney à Hyacinthe de Pingon, son voisin, pour lui proposer d’acheter à vie la terre de Feuillasse. Le comte répond le 28 mars.",
  "A letter from Voltaire",
  "On 22 March 1761, Voltaire writes from Ferney to Hyacinthe de Pingon, his neighbour, with an offer to buy the estate of Feuillasse for life. The count replies on 28 March."),
 ("pyroscaphe", M, 'Roger de Lurion, en 1890',
  "Le mariage d’Écully et le Pyroscaphe, 1783",
  f"Le 10 mai 1783, à Écully, {T('francoise-magdeleine-dole','Françoise-Magdeleine de Pingon')} épouse {T('jouffroy-abbans','Claude-François de Jouffroy d’Abbans')}. Le 15 juillet, à Lyon, le bateau à vapeur de son mari remonte la Saône devant la foule.",
  "The Écully wedding and the Pyroscaphe, 1783",
  f"On 10 May 1783, at Écully, {T('francoise-magdeleine-dole','Françoise-Magdeleine de Pingon')} marries {T('jouffroy-abbans','Claude-François de Jouffroy d’Abbans')}. On 15 July, at Lyon, her husband’s steamboat travels up the Saône before the crowd."),
 ("communion", M, 'Roger de Lurion, en 1890',
  "La communion secrète, 1799",
  f"En 1799, à Écully, la maison de {T('francoise-magdeleine-dole','Françoise-Magdeleine')} abrite la première communion secrète du jeune Jean-Marie Vianney, futur curé d’Ars. Le récit est au tapuscrit de Pierre-Henri de Pingon, pages 243 à 245.",
  "The secret communion, 1799",
  f"In 1799, at Écully, the house of {T('francoise-magdeleine-dole','Françoise-Magdeleine')} shelters the secret first communion of the young Jean-Marie Vianney, the future Curé d’Ars. The story is in the typescript of Pierre-Henri de Pingon, pages 243 to 245."),
 ("aranc", M, 'Ce jour-là, à la vue 108',
  "Les noces d’Aranc, 22 juin 1789",
  f"À Aranc, le 22 juin 1789, {T('augustin-1761','Augustin')} épouse sa cousine {T('agathe-pingon','Agathe')}. Le curé écrit « de pingon » au registre, et les époux signent.",
  "The wedding at Aranc, 22 June 1789",
  f"At Aranc, on 22 June 1789, {T('augustin-1761','Augustin')} marries his cousin {T('agathe-pingon','Agathe')}. The priest writes “de pingon” in the register, and the couple sign."),
 ("plume", M, 'Le 26 janvier 1635, à Aranc, dans la maison de l’acheteur',
  "La plume d’Aranc, 1635 et 1767",
  f"Le 26 janvier 1635, {T('benoit-aranc','Benoît de Pingon')} reçoit trois terres « par le bail d’une plume ». En 1767, l’abbé de Pingon lègue au village une maison pour son maître d’école. Le film relie les deux actes par le vol de la plume.",
  "The feather of Aranc, 1635 and 1767",
  f"On 26 January 1635, {T('benoit-aranc','Benoît de Pingon')} takes possession of three plots “by the handing over of a feather”. In 1767, the abbé de Pingon leaves the village a house for its schoolmaster. The film links the two deeds by the flight of the feather."),
 ("grues", C, 'En 1949, il ouvre à Annecy son bureau d’études',
  "Pierre-Joseph et les grues Pingon",
  f"À Annecy, {T('pierre-joseph','Pierre-Joseph')} dessine une grue à tour plus légère, au bras triangulé. Les grues Pingon gagnent ensuite le Brésil et, en 1964, la foire de Moscou.",
  "Pierre-Joseph and the Pingon cranes",
  f"At Annecy, {T('pierre-joseph','Pierre-Joseph')} draws a lighter tower crane with a triangulated jib. Pingon cranes then reach Brazil and, in 1964, the Moscow fair."),
 ("siecles", M, '<p class="lede">La maison a porté les titres de comte de Sallenôves',
  "Huit siècles en une demi-minute",
  f"{T('henry-aix-1225','Henry')} à Aix en 1225, {T('francois-1424','François')} à Aranc en 1424, {T('emmanuel-philibert','Emmanuel-Philibert')} à Turin, {T('hiacynthe-sallenoves','Hyacinthe')} et la lettre de Voltaire en 1761, les noces d’Aranc en 1789, puis la génération d’aujourd’hui.",
  "Eight centuries in half a minute",
  f"{T('henry-aix-1225','Henry')} at Aix in 1225, {T('francois-1424','François')} at Aranc in 1424, {T('emmanuel-philibert','Emmanuel-Philibert')} at Turin, {T('hiacynthe-sallenoves','Hyacinthe')} and Voltaire’s letter in 1761, the wedding at Aranc in 1789, then today’s generation."),
 ("henry", M, '<p>La maison naît à Aix. La généalogie conservée',
  "Henry d’Aix et les siens, 1225–1295",
  f"{T('henry-aix-1225','Henry')}, chevalier et citoyen d’Aix en 1225, épouse Catherine d’Oraison par contrat du 23 juillet 1239. Ils ont quatre fils et une fille, {T('artaude-fille-henry','Artaude')}. {T('jacques-pingon-chieri-1275','Jacques')} s’établit à Chieri, en Piémont ; {T('jean-1295','Jean')}, petit-fils d’Henry, tient ses lettres de 1295.",
  "Henry of Aix and his family, 1225–1295",
  f"{T('henry-aix-1225','Henry')}, knight and citizen of Aix in 1225, marries Catherine d’Oraison by contract of 23 July 1239. They have four sons and a daughter, {T('artaude-fille-henry','Artaude')}. {T('jacques-pingon-chieri-1275','Jacques')} settles at Chieri, in Piedmont; {T('jean-1295','Jean')}, Henry’s grandson, holds his letters of 1295."),
 ("chemin", M, '<p><a href="arbre.html#jean-1295">Jean</a> tient des lettres de 1295',
  "D’Aix à la cour de Savoie, au XIV<sup>e</sup> siècle",
  f"{T('bermond-aix-1332','Bermond')} reconnaît Equessery le 23 juillet 1332. Ses fils {T('louis-fils-bermond','Louis')} et {T('peyret-fils-bermond','Peyret')} vendent Germi le 9 janvier 1337. La maison fait de {T('guillaume-pingon','Guillaume')} un chancelier du roi de Bohême. {T('pierre-damoiseau','Pierre')}, dit un arbre de la famille, est « venu de Provence en la Cour de Savoye ».",
  "From Aix to the court of Savoy, in the 14th century",
  f"{T('bermond-aix-1332','Bermond')} acknowledges Equessery on 23 July 1332. His sons {T('louis-fils-bermond','Louis')} and {T('peyret-fils-bermond','Peyret')} sell Germi on 9 January 1337. The family makes {T('guillaume-pingon','Guillaume')} a chancellor to the king of Bohemia. {T('pierre-damoiseau','Pierre')}, says one family tree, “came from Provence to the court of Savoy”."),
 ("testament", M, '<p>En 1424, noble François de Pingon, d’Aranc, fils du damoiseau',
  "D’Aranc à la maison-forte de Pingon, 1424–1480",
  f"En 1424, {T('francois-1424','François')} dicte son testament et fait de son fils {T('antoine-fils-francois','Antoine')} son héritier. Son neveu {T('pierre-secretaire','Pierre')} est secrétaire des ducs de Savoie. Vers 1480, {T('louis-ier','Louis')}, fils de Pierre, bâtit à La Motte la maison-forte de Pingon.",
  "From Aranc to the fortified house of Pingon, 1424–1480",
  f"In 1424, {T('francois-1424','François')} dictates his will and makes his son {T('antoine-fils-francois','Antoine')} his heir. His nephew {T('pierre-secretaire','Pierre')} is secretary to the dukes of Savoy. About 1480, {T('louis-ier','Louis')}, Pierre’s son, builds the fortified house of Pingon at La Motte."),
 ("chevaliers", M, '<p>Antoine, petit-fils de Louis I<sup>er</sup>, entre à Malte',
  "Rhodes, Pavie et Malte",
  f"D’après le mémoire de Cusy, {T('amad-rhodes-1463','Amad')}, chevalier de Rhodes, meurt dans l’île en 1463, et le jeune {T('antoine-pavie','Antoine')} part à la guerre de Pavie. Un autre {T('antoine-malte-1549','Antoine')} est chevalier de Malte en 1549. Au XVIII<sup>e</sup> siècle, {T('marie-hyacinthe-malte','François-Marie-Hyacinthe')} sert l’ordre comme capitaine de galères.",
  "Rhodes, Pavia and Malta",
  f"According to the Cusy memoir, {T('amad-rhodes-1463','Amad')}, knight of Rhodes, dies on the island in 1463, and the young {T('antoine-pavie','Antoine')} goes to the war of Pavia. Another {T('antoine-malte-1549','Antoine')} is a knight of Malta in 1549. In the 18th century, {T('marie-hyacinthe-malte','François-Marie-Hyacinthe')} serves the Order as a galley captain."),
]

# Récits des Chapitres montrés aussi dans l'Histoire, là où elle parle de la même personne.
HISTOIRE = {
 "artaude": '<p>Le feuillet 175 du mémoire présente',
 "philibert": '<p>Il fait son droit à Padoue',
 "duel": '<p>Le 23 avril 1560, à Labalme, dans l’Ain',
 "foire": '<p><a href="arbre.html#ayme">Aymé</a>, fils de Jean-Bérold',
 "abeilles": '<p>Le tapuscrit de Pierre-Henri de Pingon donne à Aymé huit enfants',
 "voltaire": '<p>En 1773, <a href="arbre.html#aime-vincent">',
 "rousseau": '<p>Le même tapuscrit dit Hyacinthe né en 1714',
 "grues": '<p>La lignée entre dans le XX<sup>e</sup> siècle avec',
}

# Chapitres : tous les films à la suite, dans l'ordre du temps. Le lien mène au récit.
ORDRE = {
 "siecles": M, "henry": f"{M}#antiquite", "artaude": "#memorie",
 "chemin": f"{M}#antiquite", "testament": f"{M}#francois-1424-testament", "chevaliers": f"{M}#malte-antoine-recit",
 "philibert": "#filiberto-historiographe", "duel": "#filiberto-historiographe",
 "plume": f"{M}#acquisition-1635", "foire": "#cusy-barons", "abeilles": "#cusy-barons",
 "rousseau": "#malte-offices", "voltaire": "#voltaire-feuillasse", "pyroscaphe": f"{M}#dole",
 "aranc": f"{M}#mariage-1789", "communion": f"{M}#dole", "grues": "#xxe",
}

def figure(k, title, cap, suite):
    f = f"assets/films/{k}"
    return (f' <!-- film:{k} -->\n <figure class="film" id="film-{k}">\n'
            f' <video controls muted loop playsinline preload="none" width="1280" height="720" poster="{f}.jpg" aria-label="{re.sub("<[^>]+>", "", title)}">'
            f'<source src="{f}.mp4?v=2" type="video/mp4" />'
            f'<track kind="subtitles" srclang="fr" label="Français" src="{f}.fr.vtt" />'
            f'<track kind="subtitles" srclang="en" label="English" src="{f}.en.vtt" /></video>\n'
            f' <figcaption><strong>{title}</strong> {cap} {suite}</figcaption>\n </figure>\n')

pages = {p: (ROOT / p).read_text() for p in (M, C)}
ids = set(re.findall(r'"id": "([^"]+)"', (ROOT / "data/family.json").read_text()))
cat_p, hash_p = ROOT / "locales/en/html.json", ROOT / "locales/en/hashes.json"
cat, hashes = json.loads(cat_p.read_text()), json.loads(hash_p.read_text())
def ajoute(fr, en):
    cat[norm(fr)] = en
    hashes[norm(fr)] = sha(fr)

figures, plan = {}, {}
for k, page, mark, tf, cf, te, ce in FILMS:
    if not (ROOT / f"assets/films/{k}.mp4").exists(): continue  # film à refaire : pas encore de fichier
    for i in re.findall(r"arbre\.html#([^\"]+)", cf): assert i in ids, i
    nu = lambda x: re.sub("<[^>]+>", "", x)
    ajoute(tf, te)
    ajoute(nu(tf), nu(te))
    lire = (f'<a href="{ORDRE[k]}">Lire le récit</a>', f'<a href="{ORDRE[k]}">Read the story</a>')
    tous = (f'<a href="{C}#films">Voir les dix-sept films</a>', f'<a href="{C}#films">Watch the seventeen films</a>')
    recit = tuple(x.replace('href="#', f'href="{C}#') for x in lire)  # depuis l'Histoire, vers le chapitre
    suites = (lire, tous) if page == M else (lire, recit)
    for fr, en in suites:
        ajoute(f"<strong>{tf}</strong> {cf} {fr}", f"<strong>{te}</strong> {ce} {en}")
    figures[k] = figure(k, tf, cf, lire[0])
    plan[k] = f' <a href="#film-{k}">{tf}</a>\n'
    if page != M: mark = HISTOIRE[k]
    s = pages[M]
    fig = figure(k, tf, cf, suites[1][0])
    if f'id="film-{k}"' in s:
        b = s.index(f" <!-- film:{k} -->\n"); e = s.index("</figure>\n", b) + len("</figure>\n")
        pages[M] = s[:b] + fig + s[e:]
        continue
    assert s.count(mark) == 1, (k, s.count(mark))
    at = s.index("\n", s.index(mark)) + 1
    if s[at:].lstrip().startswith('<p class="src"'): at = s.index("\n", s.index('<p class="src"', at)) + 1
    pages[M] = s[:at] + fig + s[at:]

def entre(s, nom, contenu):
    a, b = f" <!-- {nom} -->\n", f" <!-- /{nom} -->\n"
    return s[:s.index(a) + len(a)] + contenu + s[s.index(b):]

ordre = [k for k in ORDRE if k in figures]
pages[C] = entre(pages[C], "films", "".join(figures[k] for k in ordre))
pages[C] = entre(pages[C], "plan-films", "".join(plan[k] for k in ordre))
TAG = '<script src="assets/films.js?v=20261231c" defer></script>\n'
for p, s in pages.items():
    s = re.sub(r'<script src="assets/films\.js[^\n]*\n', '', s)
    if TAG not in s:
        at = s.index('<script src="assets/site-ux.js" defer></script>')
        s = s[:at] + TAG + s[at:]
    s = re.sub(r'assets/site\.css(\?v=[\w-]+)?"', 'assets/site.css?v=20261231-films17"', s)
    (ROOT / p).write_text(s)
for path, obj in ((cat_p, cat), (hash_p, hashes)):
    raw = path.read_text()
    out = json.dumps(obj, ensure_ascii=False, indent=2) + ("\n" if raw.endswith("\n") else "")
    path.write_text(out)

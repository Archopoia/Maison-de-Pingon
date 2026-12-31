#!/usr/bin/env python3
"""Pose les films au crayon dans l'Histoire et les Chapitres, et leurs légendes dans le catalogue anglais.

Relançable : la figure d'un film déjà posé est refaite à sa place.
Les films sont des dessins d'imagination ; la légende dit ce que porte la source.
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
  f"Au temps de {T('jacques-sylvestre-cusy','Jacques-Sylvestre')} et de {T('claude-eugene-cusy','Claude-Eugène')}, l’avocat Charvet est bâtonné en pleine foire de Cusy. L’affaire va jusqu’au Sénat de Savoie. L’homme au bâton est imaginé : le texte ne dit pas qui le tient. Le récit est au tapuscrit de Pierre-Henri de Pingon, pages 190 et 191.",
  "The fair at Cusy, 25 June 1651",
  f"In the days of {T('jacques-sylvestre-cusy','Jacques-Sylvestre')} and {T('claude-eugene-cusy','Claude-Eugène')}, the lawyer Charvet is beaten with a stick in the middle of the Cusy fair. The case goes up to the Senate of Savoy. The man with the stick is imagined: the text does not say who held it. The story is in the typescript of Pierre-Henri de Pingon, pages 190 and 191."),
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
]
NOTE_FR, NOTE_EN = "Dessin animé d’imagination, au crayon de couleur.", "An imagined scene, animated in coloured pencil."

# Chapitres : les douze films à la suite, dans l'ordre du temps. Le lien mène au récit.
ORDRE = {
 "artaude": "#memorie", "philibert": "#filiberto-historiographe", "duel": "#filiberto-historiographe",
 "plume": f"{M}#acquisition-1635", "foire": "#cusy-barons", "abeilles": "#cusy-barons",
 "rousseau": "#malte-offices", "voltaire": "#voltaire-feuillasse", "pyroscaphe": f"{M}#dole",
 "aranc": f"{M}#mariage-1789", "communion": f"{M}#dole", "grues": "#xxe",
}

def figure(k, title, cap, suite):
    f = f"assets/films/{k}"
    return (f' <!-- film:{k} -->\n <figure class="film" id="film-{k}">\n'
            f' <video controls muted loop playsinline preload="none" width="1280" height="720" poster="{f}.jpg" aria-label="{title}">'
            f'<source src="{f}.mp4?v=2" type="video/mp4" />'
            f'<track kind="subtitles" srclang="fr" label="Français" src="{f}.fr.vtt" />'
            f'<track kind="subtitles" srclang="en" label="English" src="{f}.en.vtt" /></video>\n'
            f' <figcaption><strong>{title}</strong> {cap} <em>{NOTE_FR}</em> {suite}</figcaption>\n </figure>\n')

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
    ajoute(tf, te)
    lire = (f'<a href="{ORDRE[k]}">Lire le récit</a>', f'<a href="{ORDRE[k]}">Read the story</a>')
    tous = (f'<a href="{C}#films">Voir les douze films</a>', f'<a href="{C}#films">Watch the twelve films</a>')
    for fr, en in (lire, tous) if page == M else (lire,):
        ajoute(f"<strong>{tf}</strong> {cf} <em>{NOTE_FR}</em> {fr}", f"<strong>{te}</strong> {ce} <em>{NOTE_EN}</em> {en}")
    figures[k] = figure(k, tf, cf, lire[0])
    plan[k] = f' <a href="#film-{k}">{tf}</a>\n'
    if page != M: continue
    s = pages[M]  # l'Histoire garde ses quatre films à leur place
    fig = figure(k, tf, cf, tous[0])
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
TAG = '<script src="assets/films.js?v=20261231b" defer></script>\n'
for p, s in pages.items():
    s = re.sub(r'<script src="assets/films\.js[^\n]*\n', '', s)
    if TAG not in s:
        at = s.index('<script src="assets/site-ux.js" defer></script>')
        s = s[:at] + TAG + s[at:]
    s = re.sub(r'assets/site\.css(\?v=[\w-]+)?"', 'assets/site.css?v=20261231-chapitres"', s)
    (ROOT / p).write_text(s)
for path, obj in ((cat_p, cat), (hash_p, hashes)):
    raw = path.read_text()
    out = json.dumps(obj, ensure_ascii=False, indent=2) + ("\n" if raw.endswith("\n") else "")
    path.write_text(out)

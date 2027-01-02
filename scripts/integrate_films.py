#!/usr/bin/env python3
"""Pose les films au crayon dans l'Histoire et les Chapitres, et leurs légendes dans le catalogue anglais.

Relançable : la figure d'un film déjà posé est refaite à sa place.
Pas de mention « dessin d'imagination » (demande du propriétaire) ; la légende dit ce que porte la source.
"""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "scripts/films/crayon")]
from i18n_status import norm, sha
from recits_a import A
from recits_b import B
from recits_c import D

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
  "La foire de Cusy, 25 juillet 1651",
 f"On disait que les Charvet avaient trouvé de l’or dans le Chéran et qu’ils faisaient passer de la fausse monnaie à Genève. Les barons de Cusy, {T('jacques-sylvestre-cusy','Jacques-Sylvestre')} et {T('claude-eugene-cusy','Claude-Eugène')}, font donner la bastonnade à l’avocat Charvet par leurs hommes d’armes, en pleine foire de Cusy. L’affaire va jusqu’au Sénat de Savoie. (Pierre-Henri de Pingon, tapuscrit, chap. III, p. 190-191, d’après Jean Vincent, L’or du Chéran, 1928, p. 17 et suiv., et l’abbé P. Martin, Revue savoisienne, 1913, p. 309-320.)",
  "The fair at Cusy, 25 July 1651",
 f"People said that the Charvets had found gold in the Chéran and were passing counterfeit money at Geneva. The barons of Cusy, {T('jacques-sylvestre-cusy','Jacques-Sylvestre')} and {T('claude-eugene-cusy','Claude-Eugène')}, have the lawyer Charvet beaten with a stick by their men-at-arms, in the middle of the fair at Cusy. The case goes up to the Senate of Savoy. (Pierre-Henri de Pingon, typescript, chap. III, pp. 190-191, following Jean Vincent, L’or du Chéran, 1928, p. 17 ff., and Abbé P. Martin, Revue savoisienne, 1913, pp. 309-320.)"),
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
  "Le 22 mars 1761, Voltaire écrit de Ferney à Hyacinthe de Pingon, son voisin, pour lui proposer d’acheter à vie la terre de Feuillasse. Hyacinthe répond le 28 mars ; la vente n’a pas lieu, et la Feuillasse reste à la famille. Feuillasse se trouve aujourd’hui dans la commune de Meyrin, en bordure de l’aéroport de Genève (Cointrin).",
  "A letter from Voltaire",
  "On 22 March 1761, Voltaire writes from Ferney to Hyacinthe de Pingon, his neighbour, with an offer to buy the estate of Feuillasse for life. Hyacinthe replies on 28 March; the sale does not take place, and La Feuillasse remains with the family. Feuillasse is now in the commune of Meyrin, on the edge of Geneva Airport (Cointrin)."),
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
  f"À Aranc, le 22 juin 1789, {T('augustin-1761','Augustin')} épouse {T('agathe-pingon','Agathe')}. Le curé écrit « de pingon » au registre, et les époux signent.",
  "The wedding at Aranc, 22 June 1789",
  f"At Aranc, on 22 June 1789, {T('augustin-1761','Augustin')} marries {T('agathe-pingon','Agathe')}. The priest writes “de pingon” in the register, and the couple sign."),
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
  f"{T('henry-aix-1225','Henry')}, chevalier et citoyen d’Aix en 1225, épouse Catherine d’Oraison par contrat du 23 juillet 1239. Ils ont quatre fils et une fille, {T('artaude-fille-henry','Artaude')}. Henry fait son testament en octobre 1253. {T('jacques-pingon-chieri-1275','Jacques')} s’établit à Chieri, en Piémont ; {T('jean-1295','Jean')}, petit-fils d’Henry, tient ses lettres de 1295.",
  "Henry of Aix and his family, 1225–1295",
  f"{T('henry-aix-1225','Henry')}, knight and citizen of Aix in 1225, marries Catherine d’Oraison by contract of 23 July 1239. They have four sons and a daughter, {T('artaude-fille-henry','Artaude')}. Henry makes his will in October 1253. {T('jacques-pingon-chieri-1275','Jacques')} settles at Chieri, in Piedmont; {T('jean-1295','Jean')}, Henry’s grandson, holds his letters of 1295."),
 ("chemin", M, '<p><a href="arbre.html#jean-1295">Jean</a> tient des lettres de 1295',
  "D’Aix à la cour de Savoie, au XIV<sup>e</sup> siècle",
  f"{T('bermond-aix-1332','Bermond')} reçoit la reconnaissance d’un fief le 23 juillet 1332. Ses fils {T('louis-fils-bermond','Louis')} et {T('peyret-fils-bermond','Peyret')}, par leur mère Alaface, achètent un bien le 9 janvier 1337. La maison fait de {T('guillaume-pingon','Guillaume')} un chancelier du roi de Bohême. {T('pierre-damoiseau','Pierre')}, dit un arbre de la famille, est « venu de Provence en la Cour de Savoye ».",
  "From Aix to the court of Savoy, in the 14th century",
  f"{T('bermond-aix-1332','Bermond')} receives the acknowledgement of a fief on 23 July 1332. His sons {T('louis-fils-bermond','Louis')} and {T('peyret-fils-bermond','Peyret')}, through their mother Alaface, buy a property on 9 January 1337. The family makes {T('guillaume-pingon','Guillaume')} a chancellor to the king of Bohemia. {T('pierre-damoiseau','Pierre')}, says one family tree, “came from Provence to the court of Savoy”."),
 ("testament", M, '<p>En 1424, noble François de Pingon, d’Aranc, fils du damoiseau',
  "D’Aranc à la maison-forte de Pingon, 1424–1480",
  f"En 1424, {T('francois-1424','François')} dicte son testament et fait de son fils {T('antoine-fils-francois','Antoine')} son héritier. Son neveu {T('pierre-secretaire','Pierre')}, secrétaire des ducs de Savoie, fait une donation à {T('michel-chapelain-1457','Michel')}, chapelain d’Aranc, en 1457. Vers 1480, {T('louis-ier','Louis')}, fils de Pierre, bâtit à La Motte la maison-forte de Pingon.",
  "From Aranc to the fortified house of Pingon, 1424–1480",
  f"In 1424, {T('francois-1424','François')} dictates his will and makes his son {T('antoine-fils-francois','Antoine')} his heir. His nephew {T('pierre-secretaire','Pierre')}, secretary to the dukes of Savoy, makes a gift to {T('michel-chapelain-1457','Michel')}, chaplain of Aranc, in 1457. About 1480, {T('louis-ier','Louis')}, Pierre’s son, builds the fortified house of Pingon at La Motte."),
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

# Le lien « Lire le récit » des premiers films, dans le chapitre des films.
RECIT = {
 "siecles": M, "henry": f"{M}#antiquite", "artaude": "#memorie",
 "chemin": f"{M}#antiquite", "testament": f"{M}#francois-1424-testament", "chevaliers": f"{M}#malte-antoine-recit",
 "philibert": "#filiberto-historiographe", "duel": "#filiberto-historiographe",
 "plume": f"{M}#acquisition-1635", "foire": "#cusy-barons", "abeilles": "#cusy-barons",
 "rousseau": "#malte-offices", "voltaire": "#voltaire-feuillasse", "pyroscaphe": f"{M}#dole",
 "aranc": f"{M}#mariage-1789", "communion": f"{M}#dole", "grues": "#xxe",
 "cloche-thonon": "#cloche-thonon", "branches-reunies": "#reunion-branches", "reconnus": "#reunion-branches", "ferney": "#comedie-ferney",
 "jean-eveque": "#jean-eveque-lausanne", "deux-sous": "#deux-sous-1786", "roi-lyon": "#roi-lyon-1790", "aumone": "#voeu-rumilly", "guillotin": "#aime-vincent-revolution",
}

# Chapitre des films : tous, dans l'ordre du temps, par siècle.
SIECLES = [
 ("ouverture", "D’un siècle à l’autre", "From century to century", "siecles armes lieux-nom"),
 ("xiii", "XIII<sup>e</sup> siècle", "13th century", "henry artaude fils-henry franchises vaud"),
 ("xiv", "XIV<sup>e</sup> siècle", "14th century", "saint-paul chemin blacas chancelier nazaret"),
 ("xv", "XV<sup>e</sup> siècle", "15th century", "fils-damoiseau yolande jardin-rene testament notaires lyobard jean-eveque trois-soeurs sion symond missel neuf-enfants maison-forte chambellan"),
 ("xvi", "XVI<sup>e</sup> siècle", "16th century", "edouard louis-deux chevaliers soeurs antoine-malte monsu philibert achat-cusy luyrieu filles-turin fin-provence nantua lettre-pere quinze-articles bologne lettre-amour quatre-freres cloche-thonon duel"),
 ("xvii", "XVII<sup>e</sup> siècle", "17th century", "sales antoine-louis jumeaux trois-freres plume clouterie moutiers jardin ursulines visitandines jean-antoine foire visite abeilles registres rhin prangin passeport heritage-malte branches-reunies"),
 ("xviii", "XVIII<sup>e</sup> siècle", "18th century", "dole rougemont corlier recteurs mollie alexis marechal metz rousseau semoir voltaire ferney gaspard givors arret reconnus pyroscaphe deux-sous aranc roi-lyon noel revolution guillotin communion aumone"),
 ("xix-xxi", "Du XIX<sup>e</sup> siècle à nos jours", "From the 19th century to today", "jean-louis particule clement ingenieur grues transcable lac"),
]

# Où les récits de recits_*.py se posent : (page, repère, films). Le groupe suit le paragraphe, ses sources et le film déjà là.
GROUPES = [
 (M, '<p>Du vivant d’Henry, les chartes', "fils-henry franchises"),
 (M, '<p>Les écritures de la maison font de', "vaud chancelier blacas nazaret"),
 (M, '<p>En 1614, Nostredame consacre', "yolande jardin-rene fin-provence"),
 (M, '<p>Le 7 décembre 1307, jeudi avant', "saint-paul"),
 (M, '<p>Le même fonds conserve la vente du 26 janvier 1635', "fils-damoiseau lyobard trois-soeurs"),
 (M, '<h4 id="jean-eveque-lausanne">', "jean-eveque"),
 (M, '<p>Deux Antoine vivent ainsi', "notaires sion symond"),
 (M, '<p>Guichenon fait de Louis II le petit-fils', "missel neuf-enfants"),
 (M, '<p>De Pierre le chambellan et', "chambellan edouard"),
 (M, '<p>Louis II naît en juin 1483', "louis-deux monsu"),
 (M, '<p>En 1566, il est baron de Cusy et seigneur', "filles-turin bologne lettre-pere quinze-articles lettre-amour cloche-thonon sales"),
 (M, '<p>Son frère <a href="arbre.html#pierre-marie-pingon">', "nantua soeurs"),
 (M, '<p><a href="arbre.html#louis-ier">Louis I<sup>er</sup></a>, secrétaire', "maison-forte"),
 (M, '<p>Antoine, petit-fils de Louis I<sup>er</sup>, entre à Malte', "antoine-malte"),
 (M, '<p>Le 10 mars 1560, l’année même de la plaque', "achat-cusy luyrieu"),
 (M, '<p>Le tapuscrit de Pierre-Henri de Pingon donne à Aymé huit enfants', "jumeaux trois-freres passeport heritage-malte branches-reunies antoine-louis jardin rhin quatre-freres ursulines visitandines clouterie moutiers"),
 (M, '<p>En 1773, <a href="arbre.html#aime-vincent">', "semoir ferney guillotin aumone"),
 (M, '<p>Le carton 1E2329 fait d’', "prangin gaspard deux-sous roi-lyon"),
 (M, '<p>L’arrêt de 1779 suit François', "arret reconnus"),
 (M, '<p>Un autre fils de Jean-Baptiste et de Françoise', "dole metz"),
 (M, '<p>Au milieu du XVII<sup>e</sup> siècle, <a href="arbre.html#jean-antoine-pingon">', "jean-antoine"),
 (M, '<p>Après Jean-Antoine, les actes paroissiaux', "rougemont mollie alexis marechal"),
 (M, '<p>Pendant la Terreur (1793-1794), la famille abandonne la particule. Jacquet écrit « J.B. Pingon »', "revolution noel"),
 (M, '<p>Le 9 mai 1906, par le ministère', "particule jean-louis"),
 (M, '<p>L’église paroissiale est Saint-Paul', "visite recteurs"),
 (M, '<p>Le service d’église se poursuit au village', "corlier registres"),
 (M, '<p>À Saint-Romain-en-Gier, des maçons', "givors"),
 (M, '<p>Viennent ensuite les remontées mécaniques', "transcable ingenieur"),
 (M, '<p>Il est le père de Claude, de', "clement lac"),
 (M, '<p>Relire la maison d’un seul trait', "armes lieux-nom"),
 (C, '<p>Avant même l’acte de 1332 en faveur de Bermond', "franchises"),
 (C, '<p>À la page 409, sous l’année 1359', "nazaret chancelier"),
 (C, '<p>L’arrêt du 19 janvier 1779 ne donne pas le jour', "fin-provence"),
 (C, '<p><a href="arbre.html#emmanuel-philibert">Emmanuel-Philibert</a> naît le 18 janvier 1525, rue de la Grenaterie', "monsu nantua"),
 (C, '<p><a href="arbre.html#berard">Jean-Bérold</a>, né le 4 janvier 1561', "bologne filles-turin"),
 (C, '<p>Clément de Mareschal de Luciane publie en 1893', "lettre-pere quinze-articles lettre-amour"),
 (C, '<p>Les Archives de la Savoie gardent l’entrée de la maison à Cusy', "achat-cusy luyrieu"),
 (C, '<p>Le même fonds garde les procès portés devant', "jumeaux trois-freres passeport heritage-malte"),
 (C, '<p>Le tapuscrit de Pierre-Henri de Pingon, chapitre III, reprend cette fin', "semoir guillotin"),
 (C, '<p>Le frère d’Emmanuel-Philibert, <a href="arbre.html#pierre-marie-pingon">', "sion notaires"),
 (C, '<p>Le premier chevalier est <a href="arbre.html#antoine-malte-1549">', "antoine-malte"),
 (C, '<p><a href="arbre.html#gaspard-chanoine-lyon">Gaspard</a>, né en 1718, est le fils', "gaspard noel"),
 (C, '<p><a href="arbre.html#antoine-1680">Antoine</a> naît le 28 février 1680', "corlier recteurs"),
 (C, '<p>Le 6 août 1677, à Aranc, Claude Neysellon', "registres mollie"),
 (C, '<p>Salagnat, le hameau du pré acheté', "visite saint-paul"),
 (C, '<p>L’<a href="monographie.html#collateral">histoire</a> mène à <a href="arbre.html#pierre-joseph">', "ingenieur transcable"),
 (C, '<p>Au début de 1598, à Thonon', "cloche-thonon"),
 (C, '<p>À Annecy, <a href="arbre.html#francois-duines">', "branches-reunies"),
 (C, '<p>Deux ans plus tôt, l’arrêt de Turin', "reconnus"),
 (C, '<p>Hyacinthe est homme de son siècle', "ferney"),
 (C, '<h3 id="jean-eveque-lausanne">', "jean-eveque"),
 (C, '<p id="voeu-rumilly">', "aumone"),
 (C, '<p>Le 16 décembre, il part en chaise', "deux-sous roi-lyon"),
 (C, '<p>À Annecy, la maison porte encore le nom. ', "clouterie"),
]

def figure(k, title, cap, suite, ancre=True):
    f = f"assets/films/{k}"
    return (f' <!-- film:{k} -->\n <figure class="film"{ancre and f' id="film-{k}"' or ""}>\n'
            f' <video controls muted loop playsinline preload="none" width="1280" height="720" data-poster="{f}.jpg?v=5" aria-label="{re.sub("<[^>]+>", "", title)}">'
            f'<source src="{f}.mp4?v=5" type="video/mp4" />'
            f'<track kind="subtitles" srclang="fr" label="Français" src="{f}.fr.vtt?v=5" />'
            f'<track kind="subtitles" srclang="en" label="English" src="{f}.en.vtt?v=5" /></video>\n'
            f' <figcaption><strong>{title}</strong> {cap} {suite}</figcaption>\n </figure>\n')

pages = {p: (ROOT / p).read_text() for p in (M, C)}
ids = set(re.findall(r'"id": "([^"]+)"', (ROOT / "data/family.json").read_text()))
cat_p, hash_p = ROOT / "locales/en/html.json", ROOT / "locales/en/hashes.json"
cat, hashes = json.loads(cat_p.read_text()), json.loads(hash_p.read_text())
def ajoute(fr, en):
    cat[norm(fr)] = en
    hashes[norm(fr)] = sha(fr)

figures = {}
for k, page, mark, tf, cf, te, ce in FILMS:
    if not (ROOT / f"assets/films/{k}.mp4").exists(): continue  # film à refaire : pas encore de fichier
    for i in re.findall(r"arbre\.html#([^\"]+)", cf): assert i in ids, i
    nu = lambda x: re.sub("<[^>]+>", "", x)
    ajoute(tf, te)
    ajoute(nu(tf), nu(te))
    lire = (f'<a href="{RECIT[k]}">Lire le récit</a>', f'<a href="{RECIT[k]}">Read the story</a>')
    tous = (f'<a href="{C}#films">Voir tous les films</a>', f'<a href="{C}#films">Watch all the films</a>')
    recit = tuple(x.replace('href="#', f'href="{C}#') for x in lire)  # depuis l'Histoire, vers le chapitre
    suites = (lire, tous) if page == M else (lire, recit)
    for fr, en in suites:
        ajoute(f"<strong>{tf}</strong> {cf} {fr}", f"<strong>{te}</strong> {ce} {en}")
    figures[k] = figure(k, tf, cf, lire[0])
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

lien = lambda t: re.sub(r"\[([\w-]+)\|([^\]]+)\]", lambda m: T(m[1], m[2]), t)
recits = {}
for k, _, _, _, tf, te, cf, ce, _ in A + B + D:
    if not (ROOT / f"assets/films/{k}.mp4").exists(): continue
    cf, ce = lien(cf), lien(ce)
    for i in re.findall(r"arbre\.html#([^\"]+)", cf): assert i in ids, i
    ajoute(tf, te)
    ajoute(re.sub("<[^>]+>", "", tf), re.sub("<[^>]+>", "", te))
    la = RECIT.get(k, f"{M}#film-{k}")
    lire = (f'<a href="{la}">Lire le récit</a>', f'<a href="{la}">Read the story</a>')
    tous = (f'<a href="{C}#films">Voir tous les films</a>', f'<a href="{C}#films">Watch all the films</a>')
    for fr, en in (lire, tous):
        ajoute(f"<strong>{tf}</strong> {cf} {fr}", f"<strong>{te}</strong> {ce} {en}")
    recits[k] = (tf, cf, tous[0])
    figures[k] = figure(k, tf, cf, lire[0])

poses = {M: [], C: []}
for n, (p, mark, ks) in enumerate(GROUPES):
    s, nom = pages[p], f"films-{ks.split()[0]}"
    if f" <!-- {nom} -->\n" not in s:
        assert s.count(mark) == 1, (mark, s.count(mark))
        at = s.index("\n", s.index(mark)) + 1
        while True:  # après les sources et le film qui suivent le paragraphe
            suite = s[at:].lstrip()
            if suite.startswith('<p class="src"'): at = s.index("\n", s.index('<p class="src"', at)) + 1
            elif suite.startswith("<!-- film:"): at = s.index("</figure>\n", at) + len("</figure>\n")
            else: break
        s = s[:at] + f" <!-- {nom} -->\n <!-- /{nom} -->\n" + s[at:]
    ks = [k for k in ks.split() if k in recits]
    poses[p] += ks
    corps = "".join(figure(k, *recits[k], ancre=p == M) for k in ks)
    pages[p] = entre(s, nom, f' <div class="films-rang">\n{corps} </div>\n' if len(ks) > 1 else corps)
assert sorted(poses[M]) == sorted(recits), set(recits) ^ set(poses[M])

corps = plan = ""
for cle, tf, te, ks in SIECLES:
    ks = [k for k in ks.split() if k in figures]
    if not ks: continue
    ajoute(tf, te)
    ajoute(f'<a href="#films-{cle}">{tf}</a>', f'<a href="#films-{cle}">{te}</a>')
    plan += f' <a href="#films-{cle}">{tf}</a>\n'
    corps += f' <h3 id="films-{cle}">{tf}</h3>\n <div class="films-rang">\n' + "".join(figures[k] for k in ks) + " </div>\n"
places = " ".join(x[3] for x in SIECLES).split()
assert sorted(set(figures)) == sorted(k for k in places if k in figures), set(figures) ^ set(places)
pages[C] = entre(pages[C], "films", corps)
pages[C] = entre(pages[C], "plan-films", plan)
# Liste de la mosaïque (assets/mosaique.js, scripts/films/apercus.py).
nus = lambda t: re.sub("<[^>]+>", "", t)
noms = {x[0]: (nus(x[3]), nus(x[5])) for x in FILMS} | {x[0]: (nus(x[4]), nus(x[5])) for x in A + B + D}
suite = [k for k in places if k in figures]
(ROOT / "assets/films/mosaique.json").write_text(json.dumps(
    {"films": [[k, *noms[k]] for k in suite]}, ensure_ascii=False, separators=(",", ":")))
INTRO = ("Les épisodes de la maison, dessinés au crayon de couleur et rangés dans l’ordre du temps, d’Henry d’Aix à nos jours. Chaque film dure une demi-minute et part seul quand il arrive à l’écran. Sous l’image, un lien mène au récit et à ses sources. On peut aussi tous les regarder à la suite, comme un seul grand film.",
 "Episodes in the life of the house, drawn in coloured pencil and set in order of time, from Henry of Aix to our own day. Each film lasts half a minute and starts by itself when it comes on screen. Below the picture, a link leads to the story and its sources. You can also watch them all in a row, as one long film.")
ajoute(*INTRO)
pages[C] = re.sub(r"<p>Dix-sept épisodes de la maison[^\n]*</p>", lambda m: f"<p>{INTRO[0]}</p>", pages[C])
for d in (cat, hashes):  # les anciennes formules ne sont plus dans les pages
    for k in [k for k in d if "Voir les dix-sept films" in k or k.startswith("Dix-sept épisodes")]: del d[k]
TAG = '<script src="assets/films.js?v=20261231f" defer></script>\n'
for p, s in pages.items():
    s = re.sub(r'<script src="assets/films\.js[^\n]*\n', '', s)
    if TAG not in s:
        at = s.index('<script src="assets/site-ux.js" defer></script>')
        s = s[:at] + TAG + s[at:]
    s = re.sub(r'assets/site\.css(\?v=[\w-]+)?"', 'assets/site.css?v=20270101"', s)
    (ROOT / p).write_text(s)
for q in ROOT.glob("*.html"):
    if q.name not in pages:
        t = q.read_text()
        u = re.sub(r'assets/site\.css\?v=[\w-]+"', 'assets/site.css?v=20270101"', t)
        if u != t: q.write_text(u)
MOSA = '<script src="assets/mosaique.js?v=5"></script>\n'  # tout de suite après <body> : l'accueil passe avant la page
for q in ROOT.glob("*.html"):
    t = q.read_text()
    if '<div class="frise"' not in t: continue
    u = re.sub(r'<script src="assets/mosaique\.js[^\n]*\n', "", t)
    u = re.sub(r"<body[^>]*>\n", lambda m: m[0] + MOSA, u, count=1)
    u = re.sub(r'data-frise="\d+"', 'data-frise="7"', u)
    u = re.sub(r"assets/frise\.js\?v=\d+", "assets/frise.js?v=4", u)
    assert MOSA in u, q.name
    q.write_text(u)
for path, obj in ((cat_p, cat), (hash_p, hashes)):
    raw = path.read_text()
    out = json.dumps(obj, ensure_ascii=False, indent=2) + ("\n" if raw.endswith("\n") else "")
    path.write_text(out)

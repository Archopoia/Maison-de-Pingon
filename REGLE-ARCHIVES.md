# Règle d’archives - Maison de Pingon (site)

**Règle permanente (3 déc. 2026, Europe/Paris).**  
Public `recherche.html` (nav **Archive** ; alias `archive.html`) = **galerie des pièces** seulement. Le **journal searchable** (inventaire + log daté) vit dans `pieces/sources/archive-journal.html` (**agent-only**). Digs, salles, OCR, captures, crops, PDF, URL → `pieces/` + journal agent + Pièces si visuel.

## Obligation à chaque trouvaille

1. **Verser dans `pieces/sources/archive-journal.html`** - section thématique + entrée de log datée Europe/Paris (**agent-only**).  
2. **Citer la source** : titre, auteur/éditeur, année, page/folio, cote d’archives, URL stable (Gallica ark, IA identifier, Wikisource, AD ark…).  
3. **Conserver le support** sous `pieces/` :
   - PDF → `pieces/pdfs/` (+ cover si utile)
   - Crop / screenshot de page → `pieces/sources/…` ou `pieces/method/` ou `pieces/geneanet/`
   - Extrait OCR / transcription → `pieces/sources/extraits/` (toujours avec l’en-tête de citation)
   - Note de dig → `pieces/sources/*.md` + ligne dans `pieces/sources/README.md`
4. **Si image / PDF / Folia** : remplir aussi le mode **Pièces** (`?view=pieces`, onglets Mariage / PDF / Guichenon / …).  
5. **Figcaption = source trouvable.** Toute image en galerie Pièces (et figures Journal similaires) porte dans la légende un lien **Source :** vers l’URL d’origine (Commons, Blasonario / planche JPG, badigit, AD ark, Gallica, Google Books, Geneanet tree, FranceArchives, Mirador…). Pas seulement le fichier local.  
6. **Si le texte est manuscrit ou OCR tenu** : garder **image + transcription** (les deux).  
7. **Ne jamais résumer à la place d’archiver** : le plaidoyer / monographie peuvent synthétiser ; l’Archive doit garder le détail et le lien vers le fichier.

## Bibliothèque : rien d'employé sans source, rien de cité sans copie (31 déc. 2026)

Demande du propriétaire : tout ce qui est trouvé ou employé est gardé dans l'Archive du site, et cité là où il sert.

1. **Citer.** Chaque section de l'Histoire et des Chapitres finit par une ligne de sources (`p.src`). Chaque fiche a ses `sources`. Chaque film et chaque moment du voyage renvoie à une fiche ou à une section sourcée.
2. **Garder.** `python3 scripts/garder_livre.py` garde les livres cités qui n’ont pas encore de copie. Un livre libre de droits d'Internet Archive : son texte entier dans `pieces/bibliotheque/textes/ID.txt.gz`, les passages utiles dans `passages/ID.txt`. Une œuvre encore protégée (thèse, livre récent) : le lien, et de courts passages seulement ; son identifiant va dans `proteges`, `catalogue.json`.
3. **Publier.** `python3 scripts/bibliotheque.py` relève toutes les sources citées par les pages, les fiches et l'arbre du nom, et écrit la section **Bibliothèque** de `recherche.html`. Ne pas écrire cette section à la main.
4. **Vérifier.** `python3 scripts/bibliotheque.py --verifier` avant chaque commit : il échoue si une source manque à l'Archive, si une fiche, un film, un moment du voyage ou une section n'a pas de source, ou si un livre cité n'a pas de copie.

## Ce qui ne doit jamais se perdre

- Citations verbatim (même partielles) avec page  
- Crops Google Books / Gallica / Mirador  
- Identifiants IA / Gallica / AD même si le dump shell est ensuite bloqué (Cloudflare)  
- Négatifs utiles (« aucun Pingon dans B 1356–1361 ») - ce sont aussi des archives  
- **Pistes jugées « hors sujet » ou non raccordées** (autre diocèse, autre siècle, homonyme) : les archiver quand même, avec citation, support et extrait, en disant clairement ce que la source dit et ce qu’elle ne dit pas — ne pas les effacer pour « simplifier »  
- **Variantes de nom** relevées dans les actes (Picono, Pigone, Pigono, Pingonis, Pinconius…) : catalogue agent-only (`pieces/sources/`), citations sur les pages publiques seulement où la règle 9 d’AGENTS.md le permet  
- **Histoire des lieux** (Aquae Sextiae, Auraiso, Prangin ≠ Prangins, Pigonnet…) et **parents / collatéraux** attestés ou seulement possibles : même traitement — archive cachée complète ; page publique en voix soft, sans filiation inventée  

Ces points précisent l’obligation du 3 déc. 2026 ; ils ne remplacent aucune règle antérieure. Demande du propriétaire, 22 déc. 2026 : ne plus avoir à re-vérifier qu’une trouvaille a bien été versée.

## UX de `recherche.html` (Archive unifiée)

Inspiré de [research-compendium](https://www.skills.sh/praxstack/skills-and-personas/research-compendium) (archive everything) et [auto-research-repo](https://www.skills.sh/jwd83/skills/auto-research-repo) (TOC public + evidence browser) :

- Public : galerie **Pièces** en **catégories séparées** (scroll + jump chips ; pas de sous-onglets qui cachent). Agent journal : search + chips + `data-cat` (dans `archive-journal.html`)
- **Pas de stubs Personnes** dans le journal agent : fiches vivantes → `personnes.html` / `#dossiers-membres`
- **Recherche** live (noms, cotes, dates) - touche `/` pour focus
- **Filtres** par catégorie (chips) + compteur `role="status"`
- **Sommaire** collapsible + ancres `#…`
- Chaque section journal = bloc `data-cat` + libellé de catégorie
- Deep-link journal : `?cat=pignone` ou `?q=1566`
- Deep-link pièces : `?view=pieces#mariage` (etc.) - `preuves.html` redirige ici

## Pages du site

| Page | Rôle |
|------|------|
| **`recherche.html`** (nav **Archive**) | Galerie pièces (public) |
| **`pieces/sources/archive-journal.html`** | Journal + log (agent-only) |
| `archive.html` | Alias → `recherche.html` |
| `preuves.html` | Redirige vers `recherche.html?view=pieces` (liens anciens) |
| `pieces/sources/` | Notes et extraits cités |
| `monographie.html` | Histoire synthétique (renvoie aux archives) |
| `chapitres.html` | Histoires complémentaires (Aix, lieux, village) - la lecture suivie de l’archive |

Tout agent / tout contributeur qui ajoute une trouvaille **met à jour `recherche.html` dans le même commit** (nouvelle `<section class="archive-block" data-cat="…">` + entrée de log ; onglet Pièces si fichier visuel).

## Journal / Log (agent-only)

The dated dig log and searchable inventory live in `pieces/sources/archive-journal.html` (not linked from public pages). Public `recherche.html` is **Pièces only**.

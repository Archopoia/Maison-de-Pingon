# AGENTS - Maison de Pingon site

This repository is the **Maison de Pingon** family website. Agents and the research apparatus work **for the house**: gather, collate, and present evidence of its nobility, continuity, offices, alliances, and cultural weight - **honestly and fairly** (primary sources first, soft claims soft, no invented acts). Additive, never thin. Public pages carry the family history from those sources. Working digs, cote inventories, and ANF / method notes live under `pieces/sources/` (and `agent-lock/` when useful) - linked from the agent Journal, not from visitor-facing nav.

Published at <https://archopoia.github.io/Maison-de-Pingon/> (for example `monographie.html#aranc`). Site lives at the repository root (dedicated public repo). Static files, no Jekyll (`.nojekyll`). French. **Public** GitHub Pages (indexable: `robots.txt`, `sitemap.xml`, Open Graph).

## Standing rules (do not weaken)

1. **Prove and show the house (honestly).** Digs and notes aim to **document and strengthen** the record of the Maison de Pingon: nobility, stem, titles, feats, alliances, offices, portraits, Malte, historiographie, lettres (Voltaire…). Prefer leads that densify that record; fold finds into `pieces/sources/` and the public Histoire in the same dig. Never delete or thin to “simplify.” Additive only - restore prior detail before any rewrite. Soft claims stay soft; do not invent friendship or filiation. **Emmanuel-Philibert is a primary house source** (*Augustae Taurinorum*, *Sindon*, *Arbor*, *Hic vita mea*, généalogie Aix / 27-23) - treat his corpus as apparatus the history relies on, not as ornamental biography. **Ton (demande du propriétaire, 31 XII 2026) :** le site met en avant ce qui grandit la maison : noblesse, ancienneté, alliances, offices, maisons illustres rapprochées. Une piste favorable se dit d'abord et clairement, avec ce qui l'appuie : « vraisemblable », « un historien l'écrit », jamais « ce n'est sans doute pas le cas ». Pas de réserves en chaîne : une phrase courte dit ce qui reste à trouver, et l'on avance. Chercher partout les liens possibles, même minces, et les montrer en pointillé. Trois bornes : ne pas inventer d'acte ni de filiation ; ne pas dire « prouvé » ce qui ne l'est pas ; les indices contraires vont dans la note de recherche, liée depuis la page.
   - **Pignone de Naples :** maison présentée comme parente vraisemblable (Aldimari 1691, Menochio I, 30 ; même fasce, même Provence, même Malte). Les titres de prince d'Alessandria et de marquis d'Oriolo se disent des Pignone del Carretto, éteints avec Ettore en 1971. Ils ne se disent pas des Pingon : ils passaient de mâle en mâle dans la descendance de leur premier titulaire (1558, 1653), bien après toute souche commune.
2. **The history, and its name.** The site upholds the family's history and legitimacy. No wording, section, heading or legend may suggest that any part of the house stands below another, or sort the pages into a settled part and a remainder. The main page is called **Histoire**. In English it is **History**. A parent link backed by a cited act or by the judgment of 19 January 1779 is a solid line. Every other parent link is a dotted line. The legend stays neutral: solid line, filiation; dotted line, continuité de la lignée; the 1779 seal, reconnu par l’arrêt de 1779; the proof seal, preuves de noblesse. Never fabricate an act, a person, or a date. State what the sources say. Aix stays the origin.
3. **Aix is the stem.** Guichenon 27-23 / Emmanuel-Philibert / arrêt 1779 (Henry, Bermond 1332 (notaire Equessery), Louis & Peyret 1337 (notaire Germi), Guillaume, Aix 1566) is the house’s antiquity as those sources state it - treat it as the retained stem unless an original contradicts it. Malte / La Motte / Aranc are the Bugey–Savoie terrain of the cadettes and the living line. Foras IV / Mareschal: collate in salle for extinctions, branches, and arms dates when the fascicule is under eyes. The origin on the site follows Aix / Emmanuel-Philibert / arrêt 1779.
4. **All branches stay visible.** Antiquité, nobles Aranc, maison savoisienne, Dôle, Aranc vivante, collatéraux - the tree shows **all** by default. Every person has a card. The panel opened from a card carries the whole notice. There is no separate Personnes page: `personnes.html#id` redirects to `arbre.html#id`.
5. **Proofs always filled.** New PDFs, Folia crops, screenshots → `pieces/` + Archive mode **Pièces** (`recherche.html` catégories séparées) + `pieces/sources/` note + README catalog. See `pieces/sources/pingon-preuves-always-fill.md`. (`preuves.html` redirects there.)
6. **Archive everything.** Read **`REGLE-ARCHIVES.md`**: every find goes into `pieces/` + the agent Journal (`pieces/sources/archive-journal.html`) in the same commit; visual proofs also into public `recherche.html` Pièces catégories. That includes leads once judged unrelated, spelling variants, place-name history, kinsmen and negative checks — with citation, support and extracts in the hidden archives; digitised proofs also in public Pièces. Soft claims stay soft on public pages; never invent a filiation to “connect” a lead. Public Archive has **no Journal / Log**. Keep `data-cat` blocks in the agent journal for search. Nav label is **Archive** only. **Every gallery figcaption must include a Source: link to the original URL** (not only the local `pieces/` path). No site-wide “latest changes” toast / change tracker on public pages — git history is enough.
7. **No outgoing email** unless the human explicitly asks.
8. **Primary sources first.** Site voice cites AD / BMS / notaires / arrêts / inventaires. Geneanet captures may appear in Archive as *arbres colligés*; never let Geneanet be the sole spine of a Histoire paragraph. Dig apparatus → `pieces/sources/` / agent-lock. **Do not use « Pigoz » as a lineage name.** Never a separate house, never a second stem.
9. **Name variants.** Name variants (Pingonis, Pingonius, Pingonio, pingoz, pigoz, Pigono, Pigon, Pignone, Pingone, Apingon, Depingon, Pignon, and the like) appear only where relevant, in context: inside a quoted source, or when a document is named by the words it uses. No dedicated section on spellings. No commentary on variants in the Histoire, the branches, or the person panels.
10. **Git:** work on `main` and push directly when the human asks for that (default for this house after Dec 2026). Otherwise feature branch `cursor/<name>-e4c8` (or the agent’s assigned suffix), commit, push. Do **not** open PRs unless the human asks. When the owner asks, replace the git history with one first commit on `main`, message `Initial commit`.
11. **Keep the heraldic identity.** Azure, or, argent, and the type families (Fraunces, Source Serif 4, IBM Plex Sans) stay. Do not rename pages, break links, or remove an `id`. Reading layout is part of the site: see « Présentation de l'histoire » below. Do not put the prose back into a full-bleed, ragged, single paragraph.

## Before cutting anything

If a change would remove text, people, or images from this site, **stop**. Archive into `pieces/sources/` instead of deleting.

## Intent & voice (histoire)

This is a **family website**. Its purpose is to honor the Maison de Pingon and to make its nobility, continuity, and illustriousness visible in the record - by **finding and citing real pieces**, not by inventing them. Agents and apparatus share that aim: dig toward proofs (acts, inventaires, Malte, arrêt, portraits, offices); write so a fair reader sees a sourced house, not a managed claim.

**Default: include.** A letter of Voltaire, a Malte commandeur, a Sindon treatise, a Dupra portrait, an écuyer in 1790 - if it is sourced and concerns the house, it belongs on the site (cited). Soft claims stay soft; do not invent a biological « fils de » the act does not state.

Site-facing prose is French, as a skilled person would write it: intelligent, warm, pleasant, factual. The Histoire is flowing prose with an arc. One thread at a time. Tie people, places, events, titles, alliances, and periods together, and cross-link them. Prefer conclusions over research-process staging on public pages.

## Présentation de l'histoire

The owner asked for a readable, justified family history. Later passes keep this.

- **Paragraphs.** Real paragraphs of a few sentences. A heading or subheading (`h2`, `h3`, `h4`) announces each thread. Do not pack several centuries, several people, and their citations into one block.
- **Measure and justification.** Histoire prose (`.hero .lede`, `main.wrap > p`, `.prose > p`, `.card > p`, person `.summary`) is `text-align: justify` with `hyphens: auto` and `lang="fr"` on `<html>`, so justified lines do not leave rivers. The column is the page width, the same width as the header and the section chips (`.wrap`, up to 1120px). Do not cap it at 66 characters. On a narrow screen the column is the viewport, and justification plus hyphenation stay. Last line of a paragraph stays `text-align-last: start`.
- **Sources leave the sentence.** Do not interrupt a clause with a parenthetical such as « (Perrillat, 2018, p. 55–72 ; Treccani ; WP) ». After the paragraph or the section, a line `p.src` (it prints « Sources — ») lists every URL, cote, image, or page the paragraph used. Name each link by the work, the page, or the cote. Do not leave a bare catalog id, a filename, or the words « crop », « OCR », « dig », « versé au dossier ». `figure.cite` stays for a quoted act. Numbered notes are acceptable if every marker points at a real source. Do not drop a source that is already on the site, and do not invent one. Person `sources` arrays stay intact; the tree panel renders strings and `{label, url}` objects as a list, not as `[object Object]`. A hash `arbre.html#<id>` or `personnes.html#<id>` opens that person’s panel.
- **Archive stays findable, off the Histoire.** Inventories, the research log, and extracts remain. The public Archive is the gallery. The agent Journal stays agent-only. Date variants stay in the data. They are not drawn on the public tree.
- **Lists and link labels are sentences.** A bullet, a table cell, or a gallery caption is ordinary French a family reader can follow. A link says what will open. Roman-numeral dates are written as ordinary dates. Internal lot codes and the abbreviation BMS stay off the prose; the cote may remain on the source line.
- **The line from 1437 to 1644 is drawn dotted.** Antoine, heir in 1424, and Jean-Antoine, married at Boyeux in 1644, share a name and a country. The continuity is shown with a dotted line and affirmative wording. Do not claim that a specific act documents those links. The living line is carried by the registers from Jean-Antoine onward. Aix stays the origin. Foras and Piccone stay in `pieces/sources/debat-foras-piccone-2026-12-14.md`.

Cross-links, wherever the structure allows:

- `arbre.html#<id>` for a person (`personnes.html#<id>` redirects there)
- `monographie.html#<anchor>` for a section of the Histoire
- `recherche.html?view=pieces#<tab>` for a gallery tab (legacy `preuves.html#<tab>` still redirects)

The house line the site follows is Aix → Aranc → bras savoisien → cadette vivante, as held by the arrêt, Guichenon, Malte, and the Aranc / Belley acts. Agent notes list cotes still to open (not digitized, salle only) so the next dig can strengthen that line with primary pieces.

## What stays a list / apparatus

- `recherche.html` (**Archive** publique): **Pièces only** (separator categories (no hiding subtabs)). Journal / Log / inventory / dig chronology → `pieces/sources/archive-journal.html` (agent-only; keep `data-cat`, search, chips there). Never re-surface Journal on public pages.
- `pieces/sources/*.md`: working extracts. Keep quotations and cotes. Say plainly what is online, what is salle-only, what an inventaire names without year.
- `pieces/sources/method-dumps/` (37 guides) and `geneanet-dumps/`: corpus, not the Histoire. Method corpus is **agent-only**: `pieces/sources/method-dumps/`, `pieces/method/`, `methode-pont-agnatique.md` - never linked from public HTML. Village Histoire: `chapitres.html#village`. Do not restyle the dumps into fake family history.
- `pieces/sources/agent-lock/`: dig mirrors and cote maps for agents. Not linked from public pages (public Archive = pièces; Histoire = conclusions). Notes inventory cotes and prioritize digs that can strengthen the house record.
- `data/family.json` → `dateAudit.*`: record date variants for agents; do not collapse two dates into one. Public Personnes / Arbre = **lignée de Pierre-Joseph** + **maison titrée** (Aix, maison savoisienne, Dôle, Aranc médiéval). Porteurs du nom sans raccord → inventaire agent `pieces/sources/personnes-hors-ligne-pj.md`, pas le corpus public. Do not change remaining person ids, dates, parent links, or `sources` arrays. Summaries may be rewritten for prose. Current corpus grows with each dig; do not invent people. As of 22 XII 2026 the public tree holds the titled house plus the living line (see `data/family.json` `meta.peopleCount`). A link of status `acte` or `arret` is drawn solid. Every other parent link is drawn dotted.
- Notes list in Archive · Pièces (`?view=pieces#notes`): curated source notes. Full catalog: `pieces/sources/README.md` (agent; robots Disallow).

## Key entry points

| Path | Role |
|------|------|
| `monographie.html` | Histoire **chronologique** (Aix 1225 → vivants), une seule page sans panneaux qui cachent. Ancres : `#antiquite` (souche), `#medieval`, `#savoy` / `#savoie`, `#dole`, `#aranc`, `#mariage-1789`, `#belley-1906`, `#ecuyer-1790`, `#collateral`, `#connexions`, … Les hash (`#aranc`, `#antiquite`, …) **scrollent** vers la section ; ne pas les casser. Sans hash, la page s’ouvre en haut, sur la frise et le titre. |
| `chapitres.html` | Neuf chapitres sous onglets, un seul ouvert à la fois (demande du propriétaire, 31 XII 2026) : `#films` (tous les films, par siècle, dans l'ordre du temps, avec un bouton pour les regarder à la suite), `#aix`, `#emmanuel-philibert`, `#savoie` (Cusy, Sallenôves, Voltaire), `#lieux` (titres, offices, Malte, Gaspard), `#village` (Aranc, Pierre-Joseph), `#armes-lieux` (armes, demeures, pièces), `#toponymie` (les lieux), `#nom` (l'arbre du nom en tête, puis `#voies-henry`, les sept chemins possibles vers Henry, du plus probable au possible, et une section par chemin ; demande du propriétaire, 31 XII 2026 : ton affirmatif, chaque hypothèse mise en valeur, tracée en pointillé, sans inventer d'acte ; une piste nouvelle va dans la section de son chemin. L'arbre du nom s'écrit par `scripts/build_name_tree_svg.py`, puis `scripts/build_places.py`). Chaque chapitre est une `<section class="chapitre prose">` : titre, paragraphe d'ouverture, sommaire `nav.chapitre-plan`, sections. Une section nouvelle va dans le chapitre de son sujet et s'ajoute au sommaire. `assets/chapitres.js` ouvre le chapitre qui contient l'ancre demandée ; sans script, tout s'affiche. Les films sont écrits par `scripts/integrate_films.py`, entre les repères `<!-- films -->`. |
| `assets/frise.js` | **Frise des ancêtres** (demande du propriétaire, 31 XII 2026), entre l'en-tête et le titre de `monographie`, `arbre`, `chapitres`, `recherche` et `guichenon` : `<div class="frise" data-frise="N">` (augmenter N quand `assets/frise/frise.json` change). Un Pingon ajouté à `data/family.json` s'ajoute aussi à `scripts/frise/scenes.txt` et `tetes.txt`, puis `python3 scripts/frise/construire.py`. Demande du propriétaire : ni flèches, ni bouton pause, ni barre sous la frise, et jamais de mention « dessin d'imagination » sur la frise ou les films. La parenté des époux de 1789 ne se dit que dans leurs notices, jamais dans les films, la frise ou l'Histoire (demande du propriétaire). Notes : `pieces/sources/frise-ancetres-2026-12-31.md`. |
| `assets/mosaique.js` | **Mur de tous les films** (demande du propriétaire, 31 XII 2026). À l'arrivée sur le site, une fois par visite : les films jouent ensemble derrière les armes et le nom de la maison ; un geste, ou trois secondes une fois tout chargé, et il s'efface. D'un clic sur la frise (sans glisser) : le même mur en pleine page, chaque case ouvre son film. Le mur montre de grandes cases, défile sans fin vers le bas, et chaque film qui sort revient plus tard à une autre place (demande du propriétaire). Petits films dans `assets/films/apercus/`. Après un film ajouté : `python3 scripts/films/apercus.py`, puis `python3 scripts/integrate_films.py`, et augmenter `V` dans le fichier et `MOSA` dans `integrate_films.py`. |
| `voyage.html` | **Le voyage** (demande du propriétaire, 31 XII 2026) : un marcheur traverse l'histoire, de 107 à aujourd'hui, en trois dimensions dessinées au crayon sur papier blanc. Sources dans `scripts/voyage/src/` (`recit.js` : dates, lieux et lignes en français et en anglais ; `scenes.js` : une entrée par moment ; `arbre.js` : l'arbre des proches sous l'année, écrit par `python3 scripts/voyage/arbre.py voir` d'après `data/family.json`, à relancer quand une filiation change ; `carte.js` : la petite carte au crayon en haut à droite, avec le lieu de chaque moment dans `LIEUX`, sur le fond écrit par `scripts/voyage/carte.py` ; `allures.js` : la marche du cheval, d'après un projet MIT dont la notice reste ; `monde.js` : la fin, où la caméra recule derrière les vivants, nommés comme tous les autres (demande du propriétaire, 31 XII 2026), rang après rang, jusqu'au lac entouré des lieux, puis blanc et page Histoire ; `plan.js` et `assets/voyage/foule.bin` : les 225 personnes de cette fin, écrits par `python3 scripts/voyage/monde.py` puis `node scripts/voyage/foule.js DOSSIER`, à relancer après `arbre.py`) ; puis `sh scripts/voyage/construire.sh` et augmenter `?v=` dans `voyage.html` et `V` dans `page.js`. Une seule ligne de texte à la fois, l'année en haut à gauche, toujours seule en tête et à la même place, le jour ou le mois à sa droite quand on les a, le son en bas à gauche, l'agrandissement en haut à droite ; ni flèches, ni pause ; au bas de l'écran, un trait à peine visible avance avec le voyage et se tire pour aller plus vite (demande du propriétaire). Le papier reste blanc, même la nuit. Avant Henry, dire que ce sont des hypothèses. Cette page n'est pas dans `i18n_status.py` : ses deux langues sont dans `recit.js` et les attributs `data-en`. Notes : `pieces/sources/voyage-2026-12-31.md`. **Première visite** : `index.html` et `monographie.html` (sans ancre, venue de l'extérieur, hors robots) mènent une fois au voyage, puis toujours à l'histoire (`localStorage` `pingon:visite`). « Voir le site » et la fin sortent par le blanc (`pingon:fondu`). |
| `arbre.html` | Canvas pan/zoom, all lines visible by default ; Focus Aix / Aranc / Savoie ; bare load selects Henry d’Aix |
| `personnes.html` | Redirect to `arbre.html#<id>`. The notice is the tree panel. |
| `recherche.html` | **Archive** publique = **Pièces only** (galleries). Journal / Log → `pieces/sources/archive-journal.html` (**agent-only**) |
| `archive.html` | Alias → `recherche.html` |
| `preuves.html` | Redirect → `recherche.html?view=pieces` |
| `REGLE-ARCHIVES.md` | Permanent archive rule |
| `branches.html` | Redirect → `monographie.html` (page retired; content lives in Histoire / Arbre) |
| `data/family.json` | Source of truth for people |
| `pieces/sources/dossier-anf-pingon.md` | **Agent-only** - chemin ANF / filiation (not linked on public pages) |
| `Monographie-Maison-de-Pingon.md` | Long-form synthesis (keep exhaustive) |
| `pieces/aesthetics/` | Heraldic / aesthetic captures |


## Agent-only research (not public UI)

Keep ANF / pont-agnatique / filiation-bridge materials under `pieces/sources/` only:
- `dossier-anf-pingon.md`
- `methode-pont-agnatique.md`
- `chaine-agnatique-etat-*.md`
- `dig-agnatique-*.md`

Also keep research **méthode** corpus agent-only:
- `pieces/method/` (guide / catalogue captures)
- `pieces/sources/method-dumps/`
- `methode-pont-agnatique.md`

Also keep the **Archive Journal / Log** agent-only:
- `pieces/sources/archive-journal.html` (full former Journal UI + dated log)
- `pieces/sources/archive-journal-README.md`

Also keep dig mirrors agent-only when useful:
- `pieces/sources/agent-lock/`
- Dig markdown listed in `robots.txt` Disallow

Public `recherche.html` = Pièces galleries only (separator categories, not hiding subtabs). Do **not** duplicate Personnes fiches as Journal stubs. Do **not** surface Journal, Log, dig chronology, or inventory blocks on public pages. Robots Disallow covers the key paths; still never link them from pages visitors see.

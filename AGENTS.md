# AGENTS - Maison de Pingon site

This repository is the **Maison de Pingon** family website. Agents and the research apparatus work **for the house**: gather, collate, and present evidence of its nobility, continuity, offices, alliances, and cultural weight - **honestly and fairly** (primary sources first, soft claims soft, no invented acts). Additive, never thin. Public pages carry the family récit from those sources. Working digs, cote inventories, and ANF / method notes live under `pieces/sources/` (and `agent-lock/` when useful) - linked from the agent Journal, not from visitor-facing nav.

Published at <https://archopoia.github.io/Maison-de-Pingon/> (for example `monographie.html#aranc`). Site lives at the repository root (dedicated public repo). Static files, no Jekyll (`.nojekyll`). French. **Public** GitHub Pages (indexable: `robots.txt`, `sitemap.xml`, Open Graph).

## Standing rules (do not weaken)

1. **Prove and show the house (honestly).** Digs and notes aim to **document and strengthen** the record of the Maison de Pingon: nobility, stem, titles, feats, alliances, offices, portraits, Malte, historiographie, lettres (Voltaire…), graphies Pingon/Pignon/Pingone/Depingon when they name the house. Prefer leads that densify that record; fold finds into `pieces/sources/` and the public récit in the same dig. Never delete or thin to “simplify.” Additive only - restore prior detail before any rewrite. Soft claims stay soft; do not invent friendship or filiation. **Emmanuel-Philibert / Filiberto is a primary house source** (*Augustae Taurinorum*, *Sindon*, *Arbor*, *Hic vita mea*, généalogie Aix / 27-23) - treat his corpus as apparatus the récit relies on, not as ornamental biography.
2. **Fair voice = sourced, warm, house-facing.** This is a family site, not a brief against the family and not a marketing paste. Stay truthful about sourced vs tradition vs cote still to open. Cite acts (arrêt, Guichenon, Malte, BMS, inventaires); when parallels exist (other houses, other fascicules), collate them as apparatus without turning the récit into a quarrel. Soft claims stay soft. Public pages: flowing conclusions with citations. Dig checklists and salle inventories: agent notes / Journal.
3. **Aix is the stem.** Guichenon 27-23 / Filiberto / arrêt 1779 (Henry, Bermond Equessery 1332, Louis & Peyret Germi 1337, Guillaume, Aix 1566) is the house’s antiquity as those sources state it - treat it as the retained stem unless an original contradicts it. Malte / La Motte / Aranc are the Bugey–Savoie terrain of the cadettes and the living line. Foras IV / Mareschal: collate in salle for extinctions, branches, and arms dates when the fascicule is under eyes. Origin narrative on the site follows Aix / Filiberto / arrêt 1779.
4. **All branches stay visible.** Antiquité, nobles Aranc, Cusy–Prangin, Dôle, Aranc vivante, collatéraux - tree canvas shows **all** by default; Personnes lists all.
5. **Proofs always filled.** New PDFs, Folia crops, screenshots → `pieces/` + Archive mode **Pièces** (`recherche.html` catégories séparées) + `pieces/sources/` note + README catalog. See `pieces/sources/pingon-preuves-always-fill.md`. (`preuves.html` redirects there.)
6. **Archive everything.** Read **`REGLE-ARCHIVES.md`**: every find goes into `pieces/` + the agent Journal (`pieces/sources/archive-journal.html`) in the same commit; visual proofs also into public `recherche.html` Pièces catégories. Public Archive has **no Journal / Log**. Keep `data-cat` blocks in the agent journal for search. Nav label is **Archive** only. **Every gallery figcaption must include a Source: link to the original URL** (not only the local `pieces/` path).
6b. **Toast « dernières recherches ».** Every dig / smart-merge that lands on `main` **must** rewrite `data/latest-changes.json` in the same commit: new unique `id`, ISO `at` (Europe/Paris offset), short `title`, 1–2 sentence `summary`, and `href` into Archive (or the touched page). The site-wide popup (`assets/site-ux.js`) reads only that file on refresh.
7. **No outgoing email** unless the human explicitly asks.
8. **Primary sources first.** Site voice cites AD / BMS / notaires / arrêts / inventaires. Geneanet captures may appear in Archive as *arbres colligés*; never let Geneanet be the sole spine of a récit paragraph. Dig apparatus → `pieces/sources/` / agent-lock. **Do not use « Pigoz » as a lineage name** in site voice - at most a one-line side note that BMS sometimes show graphie `pigoz`/`pingoz` for **Pingon**.
9. **Git:** work on `main` and push directly when the human asks for that (default for this house after Dec 2026). Otherwise feature branch `cursor/<name>-e4c8` (or the agent’s assigned suffix), commit, push. Do **not** open PRs unless the human asks.
10. **Do not restyle** the heraldic azure / or / argent `assets/site.css` unless asked. Do not rename pages, break links, or remove an `id`.

## Before cutting anything

If a commit would remove text, people, or images from this site, **stop**. Archive into `pieces/sources/` or restore from git history (`git log -p --`) instead.

## Intent & voice (récit)

This is a **family website**. Its purpose is to honor the Maison de Pingon and to make its nobility, continuity, and illustriousness visible in the record - by **finding and citing real pieces**, not by inventing them. Agents and apparatus share that aim: dig toward proofs (acts, inventaires, Malte, arrêt, portraits, offices); write so a fair reader sees a sourced house, not a managed claim.

**Default: include.** A letter of Voltaire, a Malte commandeur, a Sindon treatise, a Dupra portrait, an écuyer in 1790, a graphie *Pignon* for the Annecy house - if it is sourced and concerns the house, it belongs on the site (cited). Soft claims stay soft; do not invent a biological « fils de » the act does not state.

Site-facing prose is French, as a skilled person would write it: intelligent, warm, pleasant, factual. A récit is flowing prose with an arc. Tie people, places, events, titles, alliances, and periods together, and cross-link them. Prefer conclusions with citations over research-process staging on public pages.

After each fact, cite it inline: URL, archive cote, portrait or image, charter, or book with page when known. Keep existing `figure.cite` blocks. Do not drop a source that is already on the site.

Cross-links, wherever the structure allows:

- `personnes.html#<id>` and `arbre.html#<id>` for a person
- `monographie.html#<anchor>` for a section of the récit
- `recherche.html?view=pieces#<tab>` for a gallery tab (legacy `preuves.html#<tab>` still redirects)

The house line the site follows is Aix → Aranc → bras savoisien → cadette vivante, as held by the arrêt, Guichenon, Malte, and the Aranc / Belley acts. Agent notes list cotes still to open (not digitized, salle only) so the next dig can strengthen that line with primary pieces.

## What stays a list / apparatus

- `recherche.html` (**Archive** publique): **Pièces only** (separator categories (no hiding subtabs)). Journal / Log / inventory / dig chronology → `pieces/sources/archive-journal.html` (agent-only; keep `data-cat`, search, chips there). Never re-surface Journal on public pages.
- `pieces/sources/*.md`: working extracts. Keep quotations and cotes. Say plainly what is online, what is salle-only, what an inventaire names without year.
- `pieces/sources/method-dumps/` (37 guides) and `geneanet-dumps/`: corpus, not a récit. Method corpus is **agent-only**: `pieces/sources/method-dumps/`, `pieces/method/`, `methode-pont-agnatique.md` - never linked from public HTML. Village récit: `chapitres.html#village`. Do not restyle the dumps into fake family narrative.
- `pieces/sources/agent-lock/`: dig mirrors and cote maps for agents. Not linked from public pages (public Archive = pièces; récit = conclusions). Notes inventory cotes and prioritize digs that can strengthen the house record.
- `data/family.json` → `dateAudit.*`: record date variants for agents; do not collapse two dates into one. Do not delete people. Do not shorten summaries to “clean up.” Person summaries stay factual, cited, and house-facing. Current corpus is **112+** people (not 86).
- Notes list in Archive · Pièces (`?view=pieces#notes`): curated source notes. Full catalog: `pieces/sources/README.md` (agent; robots Disallow).

## Key entry points

| Path | Role |
|------|------|
| `monographie.html` | Récit **chronologique** (Aix 1225 → vivants), une seule page sans panneaux qui cachent. Ancres : `#antiquite` (souche), `#medieval`, `#savoy` / `#savoie`, `#dole`, `#aranc`, `#mariage-1789`, `#belley-1906`, `#ecuyer-1790`, `#collateral`, `#connexions`, … Les hash (`#aranc`, `#antiquite`, …) **scrollent** vers la section ; ne pas les casser. Ouverture par défaut : `#antiquite`. |
| `chapitres.html` | Récits complémentaires, liés du récit et de la nav : `#aix` (Nostredame, Memorie 1792, 1566, Pigono, Pignone, BnF), `#toponymie` (Pingon La Motte, Pigonnet/Roi René, Mollard Pingon, `#pinget`, `#archives-lieu` AD13/AD73/Gros, Arpingon, Begnins/*Binningos*, Pionneins, parallèles), `#lieux` (châtellenies, offices, Malte/Feuillets, Gaspard, Givors, Jura), `#village` (praticiens, BMS, REGAIN, XXe), `#armes-lieux`. |
| `arbre.html` | Canvas pan/zoom, all lines visible by default ; Focus Aix / Aranc / Savoie ; bare load selects Henry d’Aix |
| `personnes.html` | Annuaire ↔ `arbre.html#id`. Right-hand fiche (`#people-detail`) sticks under the header while the roster scrolls - do not put `overflow: hidden` back on `.people-app` (pins the fiche to the list). |
| `recherche.html` | **Archive** publique = **Pièces only** (galleries). Journal / Log → `pieces/sources/archive-journal.html` (**agent-only**) |
| `archive.html` | Alias → `recherche.html` |
| `preuves.html` | Redirect → `recherche.html?view=pieces` |
| `REGLE-ARCHIVES.md` | Permanent archive rule |
| `branches.html` | Branch map (all ensembles) |
| `data/family.json` | Source of truth for people |
| `data/latest-changes.json` | One-entry payload for the bottom-right refresh toast (update on every dig merge) |
| `pieces/sources/dossier-anf-pingon.md` | **Agent-only** - chemin ANF / filiation (not linked on public pages) |
| `Monographie-Maison-de-Pingon.md` | Long-form synthesis (keep exhaustive) |
| `pieces/aesthetics/` | Heraldic / aesthetic captures |

## Audit note (2026-12-03)

Stripped or thinned in past commits and **restored or flagged**:

- Accueil/Branches fold (`1ae8684`) → Branches page restored; Accueil snapshot archived under `pieces/sources/archive-accueil-pre-fold-2026-12-02.html`
- `Monographie-Maison-de-Pingon.md` halved (`aefd6f6`) then restored exhaustive
- Stem aixoise from arrêt 1779 + Equessery 1332 / Germi 1337 ; Filiberto bio (Grenaterie, Philiberte du Breul, enfants) treated as house source
- Geneanet captures + OCR dumps → `pieces/geneanet/` + `pieces/sources/geneanet-dumps/`
- Method OCR texts → `pieces/sources/method-dumps/`
- BnF Cabinet des titres → `bnf-cabinet-titres-pingon.md` + Ulysse Robert store copy
- Standing preuves rule → `pieces/sources/pingon-preuves-always-fill.md`
- Esthétique dig (#35) closed unmerged → restored `pieces/aesthetics/` + `esthetique-heraldique-2026-12-03.md` + Archive `#esthetique` + Preuves Armoiries gallery
- Récit rewrite (#41) → prose/anchors folded **without** taking its thinned `family.json` (86) or Archive rewrite

Linked but never committed: `Maison-de-Pingon-texte-integral.md` / Folia full transcriptions - use Folia + `README-store.md` until re-imported. **Before any future thin/fold:** `git log -p --` and restore first.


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

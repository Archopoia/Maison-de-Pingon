# Archive proofs — early attestations (23 XII 2026)

Hidden dossier for full-page captures that back the public crops in `pieces/name-links/` and the gallery `#picono-pistes`.

Public crops show the passage with enough surrounding lines. Full pages stay here (`*-full.jpg` / `*-full.png`).

## Captured (public crop + full page)

See `ia-capture-report.json` and `web-capture-report.json`. Main groups:

- Förstemann col. 256 (Bicgo 659, Bicco 731)
- Aldimari p. 689 (Andrea **Pinto**)
- Marion index p. 467 (**Pics** Johannes)
- Saint-Victor II n° 1035 / index Picono vel Pigone / p. 891
- Cluny n° 192 et 300 ; Savigny n° 572
- Conques n° 20, 84, 212, 341
- HPM II Guilielmus Beggo
- Suter (Begnins / *Binningos* / Binningi), DHS Begnins
- Guyenne Bémont : **Grimoardus de Pico** (entrées 261 / 264)
- Guyenne Recognitiones : **Petro Grimoardi** ; **Grimoardo de Galenx**
- Guyenne Saint-Florent : chartes **IX** et **XLII**
- Guyenne BnF t. 77 : f° 29 r° (**963**, Grimoardus / Aladaudis) ; f° 41 v° (**1013**, Grimoardi vicecomitis)
- Gascon Rolls C61/54 n°s **225-226** (Guiraut de Picon) ; C61/70 « For Bernat Picon »
- Regeste dauphinois t. V n° 25530 ; t. IV Luppon, Jean Bégon, Raimond Begonis, Bégon de Châteauneuf / Aspres
- Manno, *Il Patriziato Subalpino*, t. 26 (IA `TO01235276`) : Picco ; PICCONE (Piccon) ; Luigi PICCONE
- Adeline, Nobili / Genmarenostrum / Cancelleria, La Selve (Cozee, Généalogie Aveyron)

## Removed from public gallery (review 23 XII)

- `gallica-bemont-crop.jpg` : Cloudflare block page, not a source. Deleted from `pieces/name-links/` and this dossier. Guyenne Bémont passage stands in.

## Not captured (reason)

| Source | Cards / use | Reason |
|--------|-------------|--------|
| Théophile Perrenot, *La toponymie burgonde* (imprimé) | bino / binningi | No online scan found; printed book only |
| Spreti, *Enciclopedia storico-nobiliare* | Pignone | No URL on the cards; no free scan used |
| Annales de Lorsch 816 (Picco / Elpheid) as a standalone leaf | begon-paris-816, elpheid-alpaide | No usable MGH leaf download in this pass (IA metadata empty / HTML stubs). Förstemann col. 257 already shows Picco from the Lorsch Annals |
| Grégoire de Tours, *Liber de passione et virtutibus S. Juliani*, c. 16 (Becco) | becco-clermont-vie | Standalone treatise leaf not isolated; Depoin page screenshot covers the secondary citation |
| Ferdinand Lot, *Romania* 1897 (Bègues) | begon-paris-816 | No clean IA hit used |
| BnF Collection Périgord t. 77 rubrique (943) | former grimoardus-perigord-943 | The online Guyenne page has f° 29 r° (**963**) with Grimoardus / Aladaudis and f° 41 v° (**1013**); no separate (943) heading found |
| Local pages for seigneur-picon-eynesse-1272 / r-de-gavaudun-1272 beyond name-links findings | those cards | Primary URL on cards points to agent findings; Conques index Eynesse already public |
| Michel Bégon 1710 biographical page | michel-begon-1710 | Card cites name-links findings only; no distinct online scan captured |

## Reading mismatches (verified on image)

1. **Aldimari 1691, p. 689** (not 686): under « Della Famiglia Pinto », prints **Andrea Pinto** di Napoli, Milite, viveva nel 1347. Site cards / chapitres had quoted Andrea **Pinco** and p. 686. Printed form added next to the existing wording in chapitres, `data/family.json`, and `locales/en/people.json`; screenshot in the gallery.
2. **Marion index p. 467**: prints **Pics (Johannes), xxxv B.** Site had quoted « Pico (Johannes) ». Printed form added next to the existing wording; screenshot in the gallery.

## Review follow-up (same PR)

- Dead `arbre.html#` links to cards removed by PR #69 dropped from captions (images kept).
- Web crops retargeted to the named passages (not page tops).
- Nothing deleted from public Histoire prose or tree data except the Gallica block-page image and those dead caption links.

Nothing else was removed from public pages in this pass.

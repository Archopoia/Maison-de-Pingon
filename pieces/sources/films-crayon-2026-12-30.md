# Films au crayon de couleur, 30 XII 2026

Dix-sept films d'une trentaine de secondes, posés le 31 XII 2026. Ils se suivent, dans l'ordre du temps, au chapitre `chapitres.html#films`, et se retrouvent tous dans l'Histoire, là où elle parle de la même personne : le premier vient juste après le premier paragraphe (demande du propriétaire : des films dès le début, puis souvent). La colonne « Page » dit où se lit le récit. Ce sont des dessins d'imagination : ils ne valent pas preuve. Chaque légende dit ce que porte la source.

| Film | Page | Source du récit |
|------|------|-----------------|
| `artaude` | Chapitres `#memorie` | Mémoire de Cusy, H 97, pièce 27-23 ; légende |
| `rousseau` | Chapitres `#malte-offices` | Tapuscrit de Pierre-Henri de Pingon, p. 218 ; livre de raison d'Antoine, 15 mars 1739 |
| `foire` | Chapitres `#cusy-barons` | Tapuscrit, p. 190-191. La victime est l'avocat Charvet ; la source lue ne nomme pas qui tient le bâton |
| `abeilles` | Chapitres `#cusy-barons` | Mémoire de Cusy, f. 191v-192r |
| `voltaire` | Chapitres `#voltaire-feuillasse` | Voltaire, 22 mars 1761 ; réponse du 28 mars (D 9704) |
| `grues` | Chapitres `#xxe` | *B.T.P. Matériels Magazine* ; brevets |
| `philibert` | Chapitres `#filiberto-historiographe` | Perrillat 2018 ; mariage du 23 avril 1560 |
| `duel` | Chapitres `#filiberto-historiographe` | Tapuscrit, p. 199 ; Guichenon, Savoie, p. 768 |
| `plume` | Histoire `#acquisition-1635` | Archives du Rhône, 1E2328, pièce 4 ; Côte-d'Or, B 12140 (1767). Le lien entre les deux actes est une image du film |
| `pyroscaphe` | Histoire `#dole` | Archives du Rhône, 81GG2 ; 15 juillet 1783 |
| `communion` | Histoire `#dole` | Tapuscrit, p. 243-245 |
| `siecles` | Histoire, ouverture | Les actes cités par les autres films : 1225, 1424, 1761, 1789 |
| `henry` | Histoire `#antiquite` | Mémoire de Cusy, H 97, 27-23 : 1225, contrat du 23 juillet 1239 ; Chieri, 1275 ; lettres de 1295 |
| `chemin` | Histoire `#antiquite` | Arrêt de 1779 : 23 juillet 1332, 9 janvier 1337 ; Guillaume chancelier, tradition de la maison ; pièce 16-428, « venu de Provence » |
| `testament` | Histoire `#francois-1424-testament` | 1E2328 (1424) ; arrêt de 1779 ; plaque de 1560 |
| `chevaliers` | Histoire `#malte-antoine-recit` | Mémoire de Cusy, f. 182 et 183v ; preuves de Malte, 1548-1549 ; 1E2394 |
| `aranc` | Histoire `#mariage-1789` | Archives de l'Ain, registre d'Aranc, vue 108 |

## Fabrication

`siecles`, `henry`, `chemin`, `testament` et `chevaliers` reprennent les dessins de la frise (`scripts/films/crayon/vues.py`) et la planche `heA`.

Manière voulue : *L'homme qui plantait des arbres* de Frédéric Back (1987), crayon de couleur sur acétate dépoli. Les dessins sont générés (Figma ; Canva pour `artaude`), puis animés par programme : `scripts/films/crayon/` et, pour `artaude`, `scripts/films/anime/`. Mode d'emploi : `scripts/films/crayon/LISEZMOI.md`. Musique originale et synthétique : `scripts/films/music.py`.

Fichiers : `assets/films/NOM.mp4`, affiche `NOM.jpg`, lignes de texte `NOM.fr.vtt` et `NOM.en.vtt` (écrites par `scripts/films/legendes.py`). Pose dans les pages et légendes : `scripts/integrate_films_2026-12-30.py`. Lecture : `assets/films.js` ; le film joue seul et sans son quand il est à l'écran, sauf si le lecteur a demandé moins de mouvement.

Imaginé dans les dessins : visages, costumes, lieux et gestes. Corrigé à la main : bannières et cachet qui portaient des fleurs de lis.

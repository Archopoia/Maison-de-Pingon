# Films au crayon de couleur, 30 XII 2026

Douze films d'une trentaine de secondes, dans l'Histoire et les Chapitres. Ce sont des dessins d'imagination : ils ne valent pas preuve. Chaque légende dit ce que porte la source.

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
| `aranc` | Histoire `#mariage-1789` | Archives de l'Ain, registre d'Aranc, vue 108 |

## Fabrication

Manière reprise de *L'homme qui plantait des arbres* de Frédéric Back (1987), dessiné au crayon de couleur sur acétate dépoli. Ici, `scripts/films/films.py` dessine les scènes, `crayon.py` pose les hachures, `music.py` compose la musique, originale et synthétique. Les images d'`artaude` viennent d'un générateur vidéo (Canva), passées ensuite au même crayon. La pose dans les pages et les légendes anglaises : `scripts/integrate_films_2026-12-30.py`.

Films : `assets/films/NOM.mp4`, affiche `NOM.jpg`.

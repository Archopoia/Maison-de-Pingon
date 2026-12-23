# Armoiries sur l’arbre (cartes + panneau) - 23 XII 2026

Demande du propriétaire : montrer les écus existants sur les cartes de `arbre.html` (icône minuscule) et dans le panneau de détail (écu plus grand, blasonnement FR/EN).

## Catalogue (`data/family.json` → `armsCatalog`)

| Id | Fichier | Usage |
|----|---------|--------|
| `pingon-aix` | `pieces/aesthetics/pingon-armes-aix.svg` | Souche aixoise / graphies Pigon·Pigono·Picono (sans pointes d’argent) |
| `pingon-pleines` | `pingon-armes-pleines.svg` | Savoie, Cusy/Prangin courants, Aranc, Dôle, collatéraux Pingon, lignée vivante (jusqu’à `hugues`) |
| `pingon-cusy` | `blasonario-pingonc.JPG` | Barons de Cusy (EP, Aymé, Claude-Eugène, Jean-François-Dominique) |
| `pingon-cusy-ecartele` | `blasonario-pingonc1.jpg` | Jacques Sylvestre |
| `pingon-luyrieu` | `lochieu-armes-pingon-luyrieu.jpg` | Louis de Prangin × Melchionne de Luyrieu |
| `pingon-bologna-ce` | `pingon-bologna-1589.jpg` | Charles-Emmanuel |
| `pingon-bologna-beraud` | `archiginnasio-beraud-pingon-688.jpg` | Jean-Bérold (`berard`) |
| `oraison` | `oraison-armes.png` | Maison d’Oraison |
| `grimoard` | `grimoard-armes.png` | Maison Grimoard (cartes `willelmus-grimoardi-1074`, `arnaldus-grimoardi-1074`). Pas sur `grimoardus-de-pigon-1076` ni `grimoardus-de-pico-1274` (nom de Picon / Pigon, pas de blason retenu pour Eynesse). |
| `begon-blois` | `begon-blois-armes.png` | Michel Bégon |
| `picco-*` / `piccone-*` / `pico` | planches Blasonario | Maisons Picco / Piccone / Pico |
| `begnins` | `begnins-armes.png` | Nobles de Begnins |
| `alaman` | `alaman-sceau-sicard.jpg` | Alaman |
| `picon-savone` | `picon-savone-armes.svg` | Picon de Savone (rendu d’après blasonnement ; **pas** la page de titre ms. 1698) |

## Non utilisés ici

- Stemmi **Pignone del Carretto** (dossier parallèle, pas l’écu de la maison sur l’arbre).
- `picon-andrezel-ms-1698-titre.jpg` (page de titre, pas un écu).

## Affichage

- `assets/tree.js` : `person.arms` → icône sur `.person-card`, bloc `.drawer-arms` dans `#tree-drawer`.
- Champ sparse : seules les personnes avec armes connues portent `arms` (193 cartes sur 593 après retrait des fiches Grimoardus latérales du 23 XII 2026).

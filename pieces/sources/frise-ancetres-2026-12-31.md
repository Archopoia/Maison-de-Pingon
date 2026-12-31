# Frise des ancêtres, 31 XII 2026

Demande du propriétaire : sous la navigation de chaque page principale, une frise qui avance seule d'Henry (1225) à Hugues, avec tous les Pingon, branches éteintes comprises, réunis par époque, le nom au-dessus de chaque tête.

38 scènes, 231 personnes. Ce sont des **dessins d'imagination** (générés avec Figma, au crayon de couleur) : ils ne valent pas preuve. Demande du propriétaire, 31 XII 2026 : ni mention de ce genre sur le site, ni boutons ; la frise se prend à la souris ou au doigt. Costumes, métiers, lieux et gestes viennent des notices de `data/family.json`.

- Portraits suivis : Emmanuel-Philibert (médaille gravée), Gaspard (portrait par Dupra), Hugues (photographies publiques de son site).
- Les vivants dont aucun portrait n'est public sont dessinés de dos ; aucun visage n'est inventé pour eux, et la frise ne donne pas leur date de naissance.
- Un membre dont le prénom manque dans l'acte est écrit « N. ».
- Une année seule est celle de la naissance, ou celle où la personne paraît dans un acte ; « † » marque un décès.
- Fleurs de lis effacées sur deux tabards (scènes `chancelier` et `annecy-1637`).

Fichiers : `scripts/frise/scenes.txt` (lieu, date, phrase, personnes de gauche à droite), `scripts/frise/tetes.txt` (place de chaque tête), `scripts/frise/construire.py` (écrit `assets/frise/`), `assets/frise.js`, fin de `assets/site.css`.

Hugues est dans la scène de sa génération, avec ses frères, sa sœur et ses cousins (sa demande : ne pas se mettre à part). Ne pas lui refaire de scène à lui seul.

# Films au crayon : fabrication

- `planches/` : les dessins. Chaque planche porte quatre cases ; à droite, la même scène un instant plus tard.
- `prep.py` : met les cases sur un même papier et cale la seconde pose sur la première (écrit `p/`).
- `corrige.py` : retouche des planches du 1er janvier 2027 (ni fleur de lis, ni bâtiment plus récent que la scène). Les planches du dépôt sont déjà retouchées.
- `vues.py` : les cases de `heA`, et la scène de Chieri reprise de la frise pour `henry`. À lancer après `prep.py`.
- `eng.py` : anime. Le dessin arrive au crayon gris, puis en couleur ; la caméra passe d'une scène à l'autre sans coupe.
- `films.py` : les premiers films, scène par scène. `artaude` est fait à part, dans `../anime/`, à partir de la page filmée image par image.
- `../music.py` : musique originale, attendue dans `../w/NOM.wav`. `../legendes.py` : lignes de texte, français et anglais.

- `recits_a.py`, `recits_b.py`, `recits_c.py` : les récits des autres films, écrits ligne à ligne : titre, légende, plans et sous-titres, en français et en anglais. Pour en ajouter un, y écrire son récit.
- Les cases du 1er janvier 2027 sont décrites une à une dans `N` (`films.py`) ; un récit les appelle par `P:NOM`, par exemple `P:csA0` (première ligne de la planche `csA`).
- `recits.py` : dessine ces récits à partir des scènes de la frise et des cases animées ; `recits.py musique` écrit les musiques, `recits.py textes assets/films` les sous-titres. Il attend les scènes de la frise en 1536 px dans `../fr/SCENE.png`.
- `livrer.py` : porte les films finis dans `assets/films`, avec leur affiche. Puis `scripts/integrate_films.py` les pose dans les pages ; il faut y donner leur siècle (`SIECLES`) et leur place (`GROUPES`).

Le papier est blanc dans le fichier ; la page le teinte (`mix-blend-mode: multiply` dans `assets/site.css`).

Refaire un film : `python3 prep.py`, puis `mkdir -p o` et `python3 films.py NOM` ; le film sort dans `o/NOM.mp4`. Planche contact : `python3 films.py NOM c`. Il faut Python avec OpenCV et NumPy, et ffmpeg.

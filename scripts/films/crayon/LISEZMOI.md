# Films au crayon : fabrication

- `planches/` : les dessins. Chaque planche porte quatre cases ; à droite, la même scène un instant plus tard.
- `prep.py` : met les cases sur un même papier et cale la seconde pose sur la première (écrit `p/`).
- `vues.py` : les cases des cinq films de l'Histoire (`siecles`, `henry`, `chemin`, `testament`, `chevaliers`), tirées des scènes de la frise et de `heA`. À lancer avant eux.
- `eng.py` : anime. Le dessin arrive au crayon gris, puis en couleur ; la caméra passe d'une scène à l'autre sans coupe.
- `films.py` : les seize films, scène par scène. `artaude` est fait à part, dans `../anime/`, à partir de la page filmée image par image.
- `../music.py` : musique originale, attendue dans `../w/NOM.wav`. `../legendes.py` : lignes de texte, français et anglais.

Refaire un film : `python3 prep.py`, puis `mkdir -p o` et `python3 films.py NOM` ; le film sort dans `o/NOM.mp4`. Planche contact : `python3 films.py NOM c`. Il faut Python avec OpenCV et NumPy, et ffmpeg.

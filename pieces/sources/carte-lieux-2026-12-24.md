# Carte des lieux de la maison

La carte de l’arbre (`arbre.html?view=map`, alias `carte.html`) pose une épingle par fiche de `data/family.json` et par notice de `pieces/name-tree/notices.json`.

## Lecture

- Un lieu par fiche : le champ `place` d’abord, sinon l’occupation, le résumé ou les tags. Un siège de branche n’est retenu que si la fiche ne nomme aucun lieu.
- Les coordonnées, la précision (`commune`, `region`, `country`) et la raison sont dans `data/places.json`.
- Le gazetteer et les alias permettent de placer une fiche nouvelle dont le lieu est déjà connu, même avant de relancer la construction.

## Tenue à jour

1. Ajouter la fiche dans `data/family.json` ou la notice dans `pieces/name-tree/notices.json`.
2. Relancer `python3 scripts/build_places.py` pour réécrire `data/places.json`.
3. Vérifier avec `python3 scripts/check_map_coverage.py`. Le script échoue s’il manque une fiche ou une notice.

Si une fiche nouvelle porte un `place` déjà présent dans le gazetteer, la carte la place toute seule. Le script de couverture accepte aussi ce repli.

Les notices de l’arbre du nom suivent le même fichier. Au survol d’une notice, la carte reprend les traits de `pieces/name-tree/arbre-du-nom.svg`.

À l’ouverture, la carte cadre les lieux de la maison. Le bouton « Ajuster la carte » montre ensuite toutes les épingles, y compris les plus lointaines.

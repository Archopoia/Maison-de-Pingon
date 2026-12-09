# Traduire le site

Le français est la page. L’anglais est un catalogue, appliqué quand l’adresse porte `?lang=en`. Les adresses françaises ne changent pas. L’ancre reste (`monographie.html?lang=en#aranc`).

Pas de second jeu de pages, pas de générateur. GitHub Pages sert les fichiers tels quels (`.nojekyll`).

## Ajouter une phrase

1. Écrire le français dans la page, comme d’habitude. Garder l’`id` des ancres.
2. Lancer `python3 scripts/i18n_status.py`.
3. La phrase absente du catalogue est listée. L’ajouter dans `locales/en/html.json` : la clé est le français exact (balises comprises), la valeur est l’anglais.
4. Une notice, une charge, un titre de branche : le français reste dans `data/family.json`. L’anglais va dans `locales/en/people.json`, sous l’`id` de la personne (`summary`, `occupation`), sous `_branches` ou sous `_groups`.
5. Une phrase affichée par le script (arbre, dates) : la clé française va dans `locales/en/strings.json`.
6. Relancer le script. `missing 0` et `stale 0`.

Le script signale aussi ce que la page anglaise montrerait encore en français ou en nom de compte : `Lucile1950`, `Faust3`, `Man8rove`, un `LOT` brut, `I<sup>st</sup>` pour Louis Ier, et une phrase d’interface écrite dans `assets/people.js` ou `assets/tree.js` sans passer par `tr()`. Une ligne de source qui est un titre ou une cote reste en français.

Si le français d’une notice change, le script dit `stale` : la traduction anglaise a été faite sur l’ancien texte. On la réécrit, et on met à jour l’empreinte dans `locales/en/hashes.json` (le script de statut compare le français courant).

Ce qui n’est pas une page publique reste en français : les notes de `pieces/sources/`, le journal d’agent, les extraits OCR. Le site n’en affiche que le lien.

## English

French is the page. English is a catalog, used when the URL has `?lang=en`. French URLs and anchors stay. Write the new French first, run `python3 scripts/i18n_status.py`, and add the missing English string. Do not copy the page.

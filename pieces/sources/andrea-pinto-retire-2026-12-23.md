# Retrait d’Andrea Pinto et des citations d’index Pics (23 XII 2026)

Agent-only. La fiche `andrea-pinco-naples-1347` a été retirée de `data/family.json`, des locales publiques et de la galerie Archive.

## Motif

Biagio Aldimari, *Memorie historiche*, Naples, 1691, liv. III, p. 689, sous le titre « Della Famiglia Pinto », imprime « Andrea Pinto di Napoli, Milite, viveva nel 1347 ». La carte avait été créée sur une lecture « Andrea Pinco ». Pinto de Salerne et de Naples n’appartient pas à la Maison de Pingon ; aucun lien n’est retenu. Les ponts `pont-vuillermus-andrea` et `pont-andrea-pignone` tombaient avec elle.

Pour Johannes Piconis, le cartulaire de Saint-Hugues (B, n° XXXV, p. 111) porte « Chabanaria Johannis Piconis ». L’index de Marion, p. 467, imprime « Pics (Johannes), xxxv B. » — une entrée d’index, pas le texte de l’acte. Les cartes `johannes-piconis-grenoble-1095` et `pico-picon-1055` restent ; seules les citations d’index Pics ont quitté les pages publiques et les notices.

Les crops publics `aldimari-1691-p689-andrea-pinto-crop.jpg` et `marion-1869-p467-pics-johannes-crop.jpg` sont versés dans `pieces/sources/archive-proofs-2026-12-23/` (déjà Disallow), à côté des full pages.

Vérification du 23 XII 2026 : aucun lien trouvé entre les Pinto de Salerne et de Naples et les Pignone de Naples ou la maison de Pingon. Candida Gonzaga (t. IV, 1878, p. 199) enregistre « Andrea e Guglielmo — Militi nel 1347 » parmi les Pinto. Ne pas réintroduire cette fiche. Dossier : [`pinto-verification-2026-12-23/README.md`](pinto-verification-2026-12-23/README.md).

## Carte retirée

```json
{
  "id": "andrea-pinco-naples-1347",
  "given": "Andrea",
  "family": "Pinco",
  "particle": "",
  "birth": "",
  "death": "",
  "dateDisplay": "1347 · chevalier de Naples",
  "layoutYear": 1347,
  "place": "Naples",
  "sex": "M",
  "branch": "aix-picono-witnesses",
  "occupation": "Chevalier (Milite)",
  "summary": "Andrea Pinco, chevalier de Naples, vivait en 1347. Aldimari le place immédiatement après les chapitres Pignone et Pinelli. La forme Pinco répond à Vuillermus de Pinco (1247) et voisine les Pignone venus de Provence avec Charles Ier d’Anjou. Sur l’exemplaire numérisé, à la page 689, sous le titre « Della Famiglia Pinto », l’imprimé porte « Andrea Pinto di Napoli, Milite, viveva nel 1347. »",
  "tags": [
    "Pinco",
    "Naples",
    "1347",
    "piste"
  ],
  "parents": [],
  "spouses": [],
  "children": [],
  "sources": [
    {
      "label": "Aldimari, Memorie historiche, 1691, liv. III, p. 689",
      "url": "https://archive.org/details/bub_gb_VY3PDPSSSFcC/page/n706"
    },
    {
      "label": "Chapitres · de Pinco",
      "url": "chapitres.html#de-pinco"
    },
    {
      "label": "Name-links findings",
      "url": "pieces/sources/name-links-2026-12-22/findings.md"
    }
  ],
  "parentLinks": [],
  "marks": []
}
```

## Ponts retirés

```json
[
  {
    "id": "pont-vuillermus-andrea",
    "kind": "continuite",
    "label": "de Pinco et Andrea Pinco",
    "from": "vuillermus-pinco-1247",
    "to": "andrea-pinco-naples-1347",
    "status": "tradition",
    "layoutYear": 1347,
    "source": "Forme Pinco : Vuillermus de Pinco (1247), Andrea Pinco chevalier de Naples (1347).",
    "insert": false,
    "edge": true,
    "edgeLabel": "Pinco"
  },
  {
    "id": "pont-andrea-pignone",
    "kind": "continuite",
    "label": "Andrea Pinco et la maison Pignone",
    "from": "andrea-pinco-naples-1347",
    "to": "pignone-giacomo-campagnola",
    "status": "tradition",
    "layoutYear": 1347,
    "source": "Aldimari place Andrea Pinco après les Pignone ; même Naples, formes voisines.",
    "insert": false,
    "edge": true,
    "edgeLabel": "Naples",
    "reach": true
  }
]
```

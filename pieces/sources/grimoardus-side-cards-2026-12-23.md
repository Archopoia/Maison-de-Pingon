# Cartes Grimoardus latérales retirées de l’arbre (23 XII 2026)

Agent-only. Ces seize fiches ont été retirées de `data/family.json` et des locales publiques.
Elles ne portent pas une forme du nom Pingon (Pigon, Pigo, Pico, Picon, Picono, Pigone, Pignone, Pinco, Piconis, Bégon, Bego et variantes),
ni n’en sont conjoints ou enfants : elles partagent surtout le prénom Grimoardus, ou paraissent dans les mêmes actes.
On les conserve ici pour d’éventuels raccordements futurs. Ne pas les remettre sur l’arbre sans décision du propriétaire.

Cartes conservées sur l’arbre (hors sujet de ce retrait) :
`grimoardus-de-pigon-1076`, `grimoardus-de-pico-1274`, `guiraut-de-picon-1342`, `bernat-picon-1351`,
`willelmus-grimoardi-1074`, `arnaldus-grimoardi-1074`, `n-montravel-epouse-grimoardus`, `r-de-gavaudun-1272`,
`seigneur-picon-eynesse-1272`, et les trois cartes encore en suspens `boson-montravel-1080`, `isarn-montravel`, `bego-vicarius-perigord`.

## Ponts retirés avec les cartes

```json
[
  {
    "id": "pont-grimoardus-aimoynus-willelmus",
    "kind": "continuite",
    "label": "Grimoardus Aimoynus et les Grimoardi",
    "from": "grimoardus-aimoynus-1080",
    "to": "willelmus-grimoardi-1074",
    "status": "collige",
    "layoutYear": 1090,
    "source": "Saint-Florent IX : codonateurs de Sainte-Marie de Bretenord.",
    "insert": false,
    "edge": true,
    "edgeLabel": "Bretenord"
  },
  {
    "id": "pont-aimericus-grimoardus-pigon",
    "kind": "continuite",
    "label": "Aimericus de Montravel et Grimoardus de Pigon",
    "from": "aimericus-montravel",
    "to": "grimoardus-de-pigon-1076",
    "status": "collige",
    "layoutYear": 1082,
    "source": "Témoin de Conques n° 54 auprès des Grimoardi.",
    "insert": false,
    "edge": true,
    "edgeLabel": "Montravel"
  },
  {
    "id": "pont-grimoardus-montravel-boson",
    "kind": "continuite",
    "label": "Grimoardus de Montravel et Boson",
    "from": "grimoardus-montravel",
    "to": "boson-montravel-1080",
    "status": "collige",
    "layoutYear": 1092,
    "source": "Même cartulaire Saint-Florent XLII.",
    "insert": false,
    "edge": true,
    "edgeLabel": "Montravel"
  },
  {
    "id": "pont-grimoardus-943-pigon",
    "kind": "continuite",
    "label": "Grimoardus du Périgord et Grimoardus de Pigon",
    "from": "grimoardus-perigord-943",
    "to": "grimoardus-de-pigon-1076",
    "status": "collige",
    "layoutYear": 1076,
    "source": "Même prénom seigneurial en Périgord, un siècle avant Pigon / Picon.",
    "insert": false,
    "edge": true,
    "edgeLabel": "Grimoardus"
  },
  {
    "id": "pont-grimoardus-arvernico-pigon",
    "kind": "continuite",
    "label": "Grimoardus d’Auvergne et Grimoardus de Pigon",
    "from": "grimoardus-arvernico-955",
    "to": "grimoardus-de-pigon-1076",
    "status": "collige",
    "layoutYear": 1076,
    "source": "Conques n° 341 puis n°s 52-53 : même abbaye, même prénom.",
    "insert": false,
    "edge": true,
    "edgeLabel": "Conques"
  },
  {
    "id": "pont-grimoardus-vicecomes-pigon",
    "kind": "continuite",
    "label": "Vicomte Grimoardus et Grimoardus de Pigon",
    "from": "grimoardus-vicecomes-1013",
    "to": "grimoardus-de-pigon-1076",
    "status": "collige",
    "layoutYear": 1076,
    "source": "Prénom vicomtal en 1013, puis de Pigon / de Picon en 1076.",
    "insert": false,
    "edge": true,
    "edgeLabel": "Grimoardus"
  },
  {
    "id": "pont-grimoardus-vicecomes-raimundus",
    "kind": "continuite",
    "label": "Grimoardus vicecomes et Raimundus",
    "from": "grimoardus-vicecomes-1013",
    "to": "raimundus-fronsac-1013",
    "status": "acte",
    "layoutYear": 1013,
    "source": "Charte de 1013 pour Saint-Astier : frères.",
    "insert": false,
    "edge": true,
    "edgeLabel": "frères"
  },
  {
    "id": "pont-grimoardus-episcopus-vicecomes",
    "kind": "continuite",
    "label": "Évêque Grimoardus et le vicomte",
    "from": "grimoardus-episcopus-angouleme",
    "to": "grimoardus-vicecomes-1013",
    "status": "collige",
    "layoutYear": 1013,
    "source": "Même prénom, même génération (991-1018 / 1013).",
    "insert": false,
    "edge": true,
    "edgeLabel": "Grimoardus"
  },
  {
    "id": "pont-petrus-grimoardi-pico",
    "kind": "continuite",
    "label": "Petrus Grimoardi et Grimoardus de Pico",
    "from": "petrus-grimoardi-1274",
    "to": "grimoardus-de-pico-1274",
    "status": "collige",
    "layoutYear": 1275,
    "source": "Rouleau de 1274 : Grimoardi / de Pico.",
    "insert": false,
    "edge": true,
    "edgeLabel": "1274"
  },
  {
    "id": "pont-galenx-pico",
    "kind": "continuite",
    "label": "Grimoardus de Galenx et Grimoardus de Pico",
    "from": "grimoardus-de-galenx-1274",
    "to": "grimoardus-de-pico-1274",
    "status": "collige",
    "layoutYear": 1276,
    "source": "Même honneur de Puyguilhem (Podii-Willelmi) en 1274.",
    "insert": false,
    "edge": true,
    "edgeLabel": "Puyguilhem"
  }
]
```

## `grimoardus-montravel`

### Notice française (family.json)

```json
{
  "id": "grimoardus-montravel",
  "given": "Grimoardus",
  "family": "Montravel",
  "particle": "de",
  "birth": "",
  "death": "",
  "dateDisplay": "v. 1080-1100 · Montravel",
  "layoutYear": 1092,
  "place": "Montravel (Dordogne)",
  "sex": "M",
  "branch": "seigneurs-picon",
  "occupation": "Seigneur de Montravel ; père de Garnerius",
  "summary": "Grimoardus de Montravel paraît à Saint-Florent XLII avec son fils Garnerius, dans le même dossier que Boson, Arman et Aimericus. Le prénom Grimoardus circule ainsi dans la parentèle de Montravel comme chez les Grimoardi de Pigon / Picon.",
  "tags": [
    "Montravel",
    "Grimoard",
    "collige"
  ],
  "parents": [],
  "spouses": [],
  "children": [
    "garnerius-montravel"
  ],
  "sources": [
    {
      "label": "Cartulaire de Saint-Florent XLII",
      "url": "https://guyenne.fr/ArchivesPerigord/Cartulaires/cartulaire_saint-florent.htm"
    }
  ],
  "parentLinks": [],
  "marks": []
}
```

### Locale anglaise (locales/en/people.json)

```json
{
  "occupation": "Lord de Montravel; Father of Garnerius",
  "summary": "Grimoardus de Montravel appears in Saint-Florent XLII with his son Garnerius, in the same dossier as Boson, Arman and Aimericus. The forename Grimoardus thus runs in the Montravel kin as among the Grimoardi de Pigon / Picon."
}
```

## `garnerius-montravel`

### Notice française (family.json)

```json
{
  "id": "garnerius-montravel",
  "given": "Garnerius",
  "family": "Montravel",
  "particle": "de",
  "birth": "",
  "death": "",
  "dateDisplay": "fils de Grimoardus de Montravel (Saint-Florent XLII)",
  "layoutYear": 1100,
  "place": "Montravel (Dordogne)",
  "sex": "M",
  "branch": "seigneurs-picon",
  "occupation": "Fils de Grimoardus de Montravel",
  "summary": "Garnerius est le fils de Grimoardus de Montravel nommé à Saint-Florent XLII. Il prolonge d’une génération le groupe montravelien voisin des Grimoardi et de Grimoardus de Pigon.",
  "tags": [
    "Montravel",
    "Garnerius"
  ],
  "parents": [
    "grimoardus-montravel"
  ],
  "spouses": [],
  "children": [],
  "sources": [
    {
      "label": "Cartulaire de Saint-Florent XLII",
      "url": "https://guyenne.fr/ArchivesPerigord/Cartulaires/cartulaire_saint-florent.htm"
    }
  ],
  "parentLinks": [
    {
      "id": "grimoardus-montravel",
      "status": "acte",
      "source": "Saint-Florent XLII : Grimoardus de Montravel et son fils Garnerius."
    }
  ],
  "marks": []
}
```

### Locale anglaise (locales/en/people.json)

```json
{
  "occupation": "Son of Grimoardus de Montravel",
  "summary": "Garnerius is the son of Grimoardus de Montravel named in Saint-Florent XLII. He extends by one generation the Montravel group neighbouring the Grimoardi and Grimoardus de Pigon."
}
```

## `arman-montravel`

### Notice française (family.json)

```json
{
  "id": "arman-montravel",
  "given": "Arman",
  "family": "Montravel",
  "particle": "de",
  "birth": "",
  "death": "",
  "dateDisplay": "v. 1080-1100 · moine (Saint-Florent XLII)",
  "layoutYear": 1088,
  "place": "Montravel (Dordogne)",
  "sex": "M",
  "branch": "seigneurs-picon",
  "occupation": "Frère de Boson ; fait moine par son frère",
  "summary": "Arman de Montravel est le frère de Boson. Saint-Florent XLII dit que Boson, fils d’Isarn, « fratrem suum Armannum fecit monacum ». Moine de la génération qui voit aussi Aimericus et Grimoardus de Montravel dans le même cartulaire, il appartient à la parentèle alliée des Grimoard de Pigon. Sa sœur, non nommée, est l’épouse de Grimoardus de Pigon et la mère de Willelmus et d’Arnaldus Grimoardi.",
  "tags": [
    "Montravel",
    "moine",
    "Saint-Florent"
  ],
  "parents": [
    "isarn-montravel"
  ],
  "spouses": [],
  "children": [],
  "sources": [
    {
      "label": "Cartulaire de Saint-Florent XLII",
      "url": "https://guyenne.fr/ArchivesPerigord/Cartulaires/cartulaire_saint-florent.htm"
    }
  ],
  "parentLinks": [
    {
      "id": "isarn-montravel",
      "status": "acte",
      "source": "Saint-Florent XLII : Boson fait moine son frère Arman ; tous deux fils d’Isarn."
    }
  ],
  "marks": []
}
```

### Locale anglaise (locales/en/people.json)

```json
{
  "occupation": "Brother of Boson; fait moine par son frère",
  "summary": "Arman de Montravel is Boson’s brother. Saint-Florent XLII says that Boson, son of Isarn, “fratrem suum Armannum fecit monacum.” A monk of the generation that also sees Aimericus and Grimoardus de Montravel in the same cartulary, he belongs to the kin allied with the Grimoards de Pigon. His unnamed sister is the wife of Grimoardus de Pigon and the mother of Willelmus and Arnaldus Grimoardi."
}
```

## `aimericus-montravel`

### Notice française (family.json)

```json
{
  "id": "aimericus-montravel",
  "given": "Aimericus",
  "family": "Montravel",
  "particle": "de",
  "birth": "",
  "death": "",
  "dateDisplay": "témoin · Conques n° 54 ; Saint-Florent XLII",
  "layoutYear": 1082,
  "place": "Montravel (Dordogne)",
  "sex": "M",
  "branch": "seigneurs-picon",
  "occupation": "Témoin seigneurial (Montravel)",
  "summary": "Aimericus de Montravel assiste à Conques n° 54 (donation Willelmus et Arnaldus Grimoardi) et paraît encore à Saint-Florent XLII. Collatéral du réseau montravelien lié aux Grimoard et à Grimoardus de Pigon.",
  "tags": [
    "Montravel",
    "témoin",
    "collige"
  ],
  "parents": [],
  "spouses": [],
  "children": [],
  "sources": [
    {
      "label": "Conques n° 54",
      "url": "https://www.lacabalesta.it/biblioteca/SantaFede/Desjardins/CartulairedeConques/Cartes/Cart054.html"
    },
    {
      "label": "Cartulaire de Saint-Florent XLII",
      "url": "https://guyenne.fr/ArchivesPerigord/Cartulaires/cartulaire_saint-florent.htm"
    }
  ],
  "parentLinks": [],
  "marks": []
}
```

### Locale anglaise (locales/en/people.json)

```json
{
  "occupation": "Witness seigneurial (Montravel)",
  "summary": "Aimericus de Montravel witnesses Conques no. 54 (gift of Willelmus and Arnaldus Grimoardi) and appears again in Saint-Florent XLII. A collateral of the Montravel network tied to the Grimoards and to Grimoardus de Pigon."
}
```

## `grimoardus-aimoynus-1080`

### Notice française (family.json)

```json
{
  "id": "grimoardus-aimoynus-1080",
  "given": "Grimoardus",
  "family": "Aimoynus",
  "particle": "",
  "birth": "",
  "death": "",
  "dateDisplay": "v. 1080-1100 · Bretenord",
  "layoutYear": 1090,
  "place": "Bretenord (Dordogne)",
  "sex": "M",
  "branch": "seigneurs-picon",
  "occupation": "Codonateur de Sainte-Marie de Bretenord",
  "summary": "Grimoardus Aimoynus paraît au cartulaire de Saint-Florent n° IX comme codonateur de Sainte-Marie de Bretenord, aux côtés de Willelmus et Arnaldus Grimoardi et de Boson de Montravel. Il a pour épouse Aurigunda et pour sœur Aalauda. Collatéral du groupe Grimoard sur la Dordogne, il montre que le prénom Grimoardus et le réseau de Bretenord débordent la seule lignée de Pigon / Picon.",
  "tags": [
    "Grimoard",
    "Aimoynus",
    "Bretenord",
    "collige"
  ],
  "parents": [],
  "spouses": [
    "aurigunda-aimoynus"
  ],
  "children": [],
  "sources": [
    {
      "label": "Cartulaire de Saint-Florent IX",
      "url": "https://guyenne.fr/ArchivesPerigord/Cartulaires/cartulaire_saint-florent.htm"
    }
  ],
  "parentLinks": [],
  "marks": []
}
```

### Locale anglaise (locales/en/people.json)

```json
{
  "occupation": "Co-donor de Sainte-Marie de Bretenord",
  "summary": "Grimoardus Aimoynus appears in Saint-Florent no. IX as co-donor of Sainte-Marie de Bretenord, beside Willelmus and Arnaldus Grimoardi and Boson de Montravel. His wife is Aurigunda and his sister Aalauda. A collateral of the Grimoard group on the Dordogne, he shows that the forename Grimoardus and the Bretenord network reach beyond the sole Pigon / Picon line."
}
```

## `aurigunda-aimoynus`

### Notice française (family.json)

```json
{
  "id": "aurigunda-aimoynus",
  "given": "Aurigunda",
  "family": "",
  "particle": "",
  "birth": "",
  "death": "",
  "dateDisplay": "v. 1080-1100 · épouse de Grimoardus Aimoynus",
  "layoutYear": 1090,
  "place": "Bretenord (Dordogne)",
  "sex": "F",
  "branch": "seigneurs-picon",
  "occupation": "Épouse de Grimoardus Aimoynus ; codonatrice",
  "summary": "Aurigunda est l’épouse de Grimoardus Aimoynus. Saint-Florent IX la place dans le don de Sainte-Marie de Bretenord, avec son mari, Aalauda, les frères Grimoardi et Boson de Montravel. Elle donne un visage féminin au réseau seigneurial qui entoure Grimoardus de Pigon.",
  "tags": [
    "Aurigunda",
    "Bretenord"
  ],
  "parents": [],
  "spouses": [
    "grimoardus-aimoynus-1080"
  ],
  "children": [],
  "sources": [
    {
      "label": "Cartulaire de Saint-Florent IX",
      "url": "https://guyenne.fr/ArchivesPerigord/Cartulaires/cartulaire_saint-florent.htm"
    }
  ],
  "parentLinks": [],
  "marks": []
}
```

### Locale anglaise (locales/en/people.json)

```json
{
  "occupation": "Wife of Grimoardus Aimoynus; Co-donor",
  "summary": "Aurigunda is the wife of Grimoardus Aimoynus. Saint-Florent IX places her in the gift of Sainte-Marie de Bretenord with her husband, Aalauda, the Grimoardi brothers and Boson de Montravel. She gives a woman’s name to the lordly network around Grimoardus de Pigon."
}
```

## `aalauda-aimoynus`

### Notice française (family.json)

```json
{
  "id": "aalauda-aimoynus",
  "given": "Aalauda",
  "family": "Aimoynus",
  "particle": "",
  "birth": "",
  "death": "",
  "dateDisplay": "v. 1080-1100 · sœur de Grimoardus Aimoynus",
  "layoutYear": 1091,
  "place": "Bretenord (Dordogne)",
  "sex": "F",
  "branch": "seigneurs-picon",
  "occupation": "Sœur de Grimoardus Aimoynus ; codonatrice",
  "summary": "Aalauda, sœur de Grimoardus Aimoynus, codonatrice de Sainte-Marie de Bretenord au cartulaire de Saint-Florent n° IX. Elle partage l’acte avec Aurigunda, épouse de son frère, avec Willelmus et Arnaldus Grimoardi, et avec Boson de Montravel, oncle maternel des Grimoardi. Elle ancre ainsi la présence féminine du réseau Bretenord / Montravel auprès de Grimoardus de Pigon et de la constellation Pigon / Picon qui rejoint plus tard Aix.",
  "tags": [
    "Aalauda",
    "Bretenord"
  ],
  "parents": [],
  "spouses": [],
  "children": [],
  "sources": [
    {
      "label": "Cartulaire de Saint-Florent IX",
      "url": "https://guyenne.fr/ArchivesPerigord/Cartulaires/cartulaire_saint-florent.htm"
    }
  ],
  "parentLinks": [],
  "marks": []
}
```

### Locale anglaise (locales/en/people.json)

```json
{
  "occupation": "Sister of Grimoardus Aimoynus; Co-donor",
  "summary": "Aalauda, sister of Grimoardus Aimoynus, co-donor of Sainte-Marie de Bretenord in the Saint-Florent cartulary no. IX. She shares the act with Aurigunda, her brother’s wife, with Willelmus and Arnaldus Grimoardi, and with Boson de Montravel, maternal uncle of the Grimoardi. She thus anchors the women’s presence of the Bretenord / Montravel network beside Grimoardus de Pigon and the Pigon / Picon constellation that later meets Aix."
}
```

## `grimoardus-perigord-943`

### Notice française (family.json)

```json
{
  "id": "grimoardus-perigord-943",
  "given": "Grimoardus",
  "family": "",
  "particle": "",
  "birth": "",
  "death": "",
  "dateDisplay": "1er juillet 943 et août 963/964 · Périgord",
  "layoutYear": 943,
  "place": "pago Petragorico, centena Albugense (Périgord)",
  "sex": "M",
  "branch": "seigneurs-picon",
  "occupation": "Seigneur en Périgord ; allodiaire",
  "summary": "Grimoardus, seigneur en Périgord, paraît le 1er juillet 943 et en août 963/964 dans la Collection Périgord de la BnF (t. 77) et le cartulaire de Saint-Cybar d’Angoulême. Il a pour épouse Aladaudis (Alaas) et pour fils Hebrardus. Le vicarius Bego assiste. Depoin, dans ses Études sur les familles palatines, remarque que Grimoard, Hebrard et Bégon paraissent ensemble, écho intéressant du comte Bégon de Paris (816). Piste ancienne du prénom Grimoardus en Périgord, en amont de Grimoardus de Pigon.",
  "tags": [
    "Grimoard",
    "Périgord",
    "943",
    "collige"
  ],
  "parents": [],
  "spouses": [
    "aladaudis-perigord"
  ],
  "children": [
    "hebrardus-grimoardi"
  ],
  "sources": [
    {
      "label": "BnF Collection Périgord t. 77",
      "url": "https://guyenne.fr/ArchivesPerigord/BNF/Tome77/BnF_Tome77_Chartes.htm"
    },
    {
      "label": "Depoin, Études sur les familles palatines",
      "url": "https://www.guyenne.fr/Publications/Chronique_Guitres/etudes_familles_palatines_JDepoin.htm"
    }
  ],
  "parentLinks": [],
  "marks": [],
  "dateNote": "Chartes de 943 et 963/964 ; Depoin."
}
```

### Locale anglaise (locales/en/people.json)

```json
{
  "occupation": "Lord en Périgord; allodiaire",
  "summary": "Grimoardus, a lord in Périgord, appears on 1 July 943 and in August 963/964 in the BnF Collection Périgord (vol. 77) and the cartulary of Saint-Cybar of Angoulême. His wife is Aladaudis (Alaas) and his son Hebrardus. The vicarius Bego attends. Depoin, in his Études sur les familles palatines, notes that Grimoard, Hebrard and Bégon appear together, an interesting echo of Count Bégon of Paris (816). An early lead for the forename Grimoardus in Périgord, upstream of Grimoardus de Pigon.",
  "dateNote": "Chartes de 943 et 963/964 ; Depoin."
}
```

## `aladaudis-perigord`

### Notice française (family.json)

```json
{
  "id": "aladaudis-perigord",
  "given": "Aladaudis",
  "family": "",
  "particle": "",
  "birth": "",
  "death": "",
  "dateDisplay": "XIe s. · épouse de Grimoardus (Périgord)",
  "layoutYear": 943,
  "place": "pago Petragorico",
  "sex": "F",
  "branch": "seigneurs-picon",
  "occupation": "Épouse de Grimoardus ; mère d’Hebrardus",
  "summary": "Aladaudis, aussi écrite Alaas, est l’épouse de Grimoardus, seigneur en Périgord au milieu du Xe siècle, et la mère d’Hebrardus. Les chartes de 943 et 963/964 la placent dans l’allodium du pago Petragorico. Elle donne un nom à la génération qui précède, d’un siècle, Grimoardus de Pigon.",
  "tags": [
    "Aladaudis",
    "Périgord"
  ],
  "parents": [],
  "spouses": [
    "grimoardus-perigord-943"
  ],
  "children": [
    "hebrardus-grimoardi"
  ],
  "sources": [
    {
      "label": "BnF Collection Périgord t. 77",
      "url": "https://guyenne.fr/ArchivesPerigord/BNF/Tome77/BnF_Tome77_Chartes.htm"
    }
  ],
  "parentLinks": [],
  "marks": [],
  "aliases": [
    "Alaas"
  ]
}
```

### Locale anglaise (locales/en/people.json)

```json
{
  "occupation": "Wife of Grimoardus; Mother of Hebrardus",
  "summary": "Aladaudis, also written Alaas, is the wife of Grimoardus, lord in Périgord in the mid-tenth century, and the mother of Hebrardus. The charters of 943 and 963/964 place her in the allodium of the pago Petragorico. She names the generation that precedes Grimoardus de Pigon by a century."
}
```

## `hebrardus-grimoardi`

### Notice française (family.json)

```json
{
  "id": "hebrardus-grimoardi",
  "given": "Hebrardus",
  "family": "",
  "particle": "",
  "birth": "",
  "death": "",
  "dateDisplay": "fils de Grimoardus et d’Aladaudis (Xe s.)",
  "layoutYear": 964,
  "place": "pago Petragorico",
  "sex": "M",
  "branch": "seigneurs-picon",
  "occupation": "Fils de Grimoardus et d’Aladaudis",
  "summary": "Hebrardus est le fils de Grimoardus et d’Aladaudis dans les chartes périgourdines de 943 et 963/964. Depoin le lit aux côtés de Grimoard et du vicarius Bego, trio qui rappelle le comte Bégon de Paris. Piste de continuité onomastique vers le groupe Grimoardus de Pigon.",
  "tags": [
    "Hebrardus",
    "Périgord"
  ],
  "parents": [
    "grimoardus-perigord-943",
    "aladaudis-perigord"
  ],
  "spouses": [],
  "children": [],
  "sources": [
    {
      "label": "BnF Collection Périgord t. 77",
      "url": "https://guyenne.fr/ArchivesPerigord/BNF/Tome77/BnF_Tome77_Chartes.htm"
    },
    {
      "label": "Depoin, Études sur les familles palatines",
      "url": "https://www.guyenne.fr/Publications/Chronique_Guitres/etudes_familles_palatines_JDepoin.htm"
    }
  ],
  "parentLinks": [
    {
      "id": "grimoardus-perigord-943",
      "status": "acte",
      "source": "Chartes périgourdines : Hebrardus, fils de Grimoardus et d’Aladaudis."
    },
    {
      "id": "aladaudis-perigord",
      "status": "acte",
      "source": "Même dossier : mère Aladaudis / Alaas."
    }
  ],
  "marks": []
}
```

### Locale anglaise (locales/en/people.json)

```json
{
  "occupation": "Son of Grimoardus and Aladaudis",
  "summary": "Hebrardus is the son of Grimoardus and Aladaudis in the Périgord charters of 943 and 963/964. Depoin reads him beside Grimoard and the vicarius Bego, a trio that recalls Count Bégon of Paris. An onomastic continuity lead toward the Grimoardus de Pigon group."
}
```

## `grimoardus-arvernico-955`

### Notice française (family.json)

```json
{
  "id": "grimoardus-arvernico-955",
  "given": "Grimoardus",
  "family": "",
  "particle": "",
  "birth": "",
  "death": "",
  "dateDisplay": "témoin 955-986 · Conques n° 341",
  "layoutYear": 970,
  "place": "pago Arvernico, vicaria Cartlatense",
  "sex": "M",
  "branch": "seigneurs-picon",
  "occupation": "Témoin (Auvergne / Conques)",
  "summary": "Un Grimoardus témoigne entre 955 et 986 au cartulaire de Conques n° 341, dans le pago Arvernico, vicaria Cartlatense. Même prénom et même abbaye que Grimoardus de Pigon un siècle plus tard : piste colligée vers la constellation Pigon / Picon.",
  "tags": [
    "Grimoardus",
    "Auvergne",
    "Conques",
    "collige"
  ],
  "parents": [],
  "spouses": [],
  "children": [],
  "sources": [
    {
      "label": "Cartulaire de Conques, Desjardins 1879, n° 341",
      "url": "https://archive.org/details/cartulairedelabb01sain"
    }
  ],
  "parentLinks": [],
  "marks": []
}
```

### Locale anglaise (locales/en/people.json)

```json
{
  "occupation": "Witness (Auvergne / Conques)",
  "summary": "A Grimoardus witnesses between 955 and 986 in the Conques cartulary no. 341, in the pago Arvernico, vicaria Cartlatense. Same forename and same abbey as Grimoardus de Pigon a century later: a collated lead toward the Pigon / Picon constellation."
}
```

## `grimoardus-vicecomes-1013`

### Notice française (family.json)

```json
{
  "id": "grimoardus-vicecomes-1013",
  "given": "Grimoardus",
  "family": "",
  "particle": "",
  "birth": "",
  "death": "",
  "dateDisplay": "1013 · vicomte (Fronsac / Mussidan)",
  "layoutYear": 1013,
  "place": "Fronsac / Mussidan",
  "sex": "M",
  "branch": "seigneurs-picon",
  "occupation": "Vicomte ; frère de Raimundus",
  "summary": "Grimoardus vicecomes paraît en 1013 dans une charte pour Saint-Astier (BnF Périgord t. 77), avec son frère Raimundus, dans l’orbite de Fronsac et Mussidan. Même génération que Grimoardus évêque d’Angoulême (991-1018). Piste colligée du prénom seigneurial en amont de Pigon / Picon.",
  "tags": [
    "Grimoardus",
    "vicomte",
    "1013",
    "collige"
  ],
  "parents": [],
  "spouses": [],
  "children": [],
  "sources": [
    {
      "label": "BnF Collection Périgord t. 77, charte 1013",
      "url": "https://guyenne.fr/ArchivesPerigord/BNF/Tome77/BnF_Tome77_Chartes.htm"
    }
  ],
  "parentLinks": [],
  "marks": []
}
```

### Locale anglaise (locales/en/people.json)

```json
{
  "occupation": "Viscount; Brother of Raimundus",
  "summary": "Grimoardus vicecomes appears in 1013 in a charter for Saint-Astier (BnF Périgord vol. 77), with his brother Raimundus, in the orbit of Fronsac and Mussidan. Same generation as Grimoardus bishop of Angoulême (991-1018). A collated lead for the lordly forename upstream of Pigon / Picon."
}
```

## `raimundus-fronsac-1013`

### Notice française (family.json)

```json
{
  "id": "raimundus-fronsac-1013",
  "given": "Raimundus",
  "family": "",
  "particle": "",
  "birth": "",
  "death": "",
  "dateDisplay": "1013 · frère de Grimoardus vicecomes",
  "layoutYear": 1013,
  "place": "Fronsac / Mussidan",
  "sex": "M",
  "branch": "seigneurs-picon",
  "occupation": "Frère de Grimoardus vicecomes",
  "summary": "Raimundus est le frère de Grimoardus vicecomes dans la charte de 1013 pour Saint-Astier. Il fixe la fratrie vicomtale de Fronsac / Mussidan dans le même bassin que les Grimoard ultérieurs.",
  "tags": [
    "Raimundus",
    "1013",
    "collige"
  ],
  "parents": [],
  "spouses": [],
  "children": [],
  "sources": [
    {
      "label": "BnF Collection Périgord t. 77, charte 1013",
      "url": "https://guyenne.fr/ArchivesPerigord/BNF/Tome77/BnF_Tome77_Chartes.htm"
    }
  ],
  "parentLinks": [],
  "marks": []
}
```

### Locale anglaise (locales/en/people.json)

```json
{
  "occupation": "Brother of Grimoardus vicecomes",
  "summary": "Raimundus is the brother of Grimoardus vicecomes in the 1013 charter for Saint-Astier. He fixes the viscomital fraternity of Fronsac / Mussidan in the same basin as the later Grimoards."
}
```

## `grimoardus-episcopus-angouleme`

### Notice française (family.json)

```json
{
  "id": "grimoardus-episcopus-angouleme",
  "given": "Grimoardus",
  "family": "",
  "particle": "",
  "birth": "",
  "death": "",
  "dateDisplay": "évêque d’Angoulême · 991-1018",
  "layoutYear": 1005,
  "place": "Angoulême",
  "sex": "M",
  "branch": "seigneurs-picon",
  "occupation": "Évêque d’Angoulême (991-1018)",
  "summary": "Grimoardus episcopus occupe le siège d’Angoulême de 991 à 1018. Contemporain du vicomte Grimoardus de 1013, il porte le même prénom illustre dans le Sud-Ouest, une génération avant Grimoardus de Pigon au cartulaire de Conques.",
  "tags": [
    "Grimoardus",
    "évêque",
    "Angoulême",
    "collige"
  ],
  "parents": [],
  "spouses": [],
  "children": [],
  "sources": [
    {
      "label": "BnF Collection Périgord t. 77",
      "url": "https://guyenne.fr/ArchivesPerigord/BNF/Tome77/BnF_Tome77_Chartes.htm"
    }
  ],
  "parentLinks": [],
  "marks": []
}
```

### Locale anglaise (locales/en/people.json)

```json
{
  "occupation": "Bishop de Angoulême (991-1018)",
  "summary": "Grimoardus episcopus holds the see of Angoulême from 991 to 1018. A contemporary of the viscount Grimoardus of 1013, he carries the same illustrious forename in the South-West, a generation before Grimoardus de Pigon in the Conques cartulary."
}
```

## `petrus-grimoardi-1274`

### Notice française (family.json)

```json
{
  "id": "petrus-grimoardi-1274",
  "given": "Petrus",
  "family": "Grimoardi",
  "particle": "",
  "birth": "",
  "death": "",
  "dateDisplay": "1274 · Bouglon / Marmande (rouleau de Wolfenbüttel)",
  "layoutYear": 1275,
  "place": "Bouglon / Marmande",
  "sex": "M",
  "branch": "seigneurs-picon",
  "occupation": "Tenancier nommé au rouleau de 1274",
  "summary": "Petrus Grimoardi paraît au rouleau de Wolfenbüttel de 1274 dans le secteur de Bouglon et Marmande. Collatéral onomastique du groupe Grimoard, contemporain de Grimoardus de Pico et du seigneur de Picon d’Eynesse.",
  "tags": [
    "Grimoardi",
    "1274",
    "collige"
  ],
  "parents": [],
  "spouses": [],
  "children": [],
  "sources": [
    {
      "label": "Recognitiones, Wolfenbüttel (Guyenne)",
      "url": "https://www.guyenne.fr/ArchivesPerigord/Wolfenbuttel/Recognitiones.htm"
    }
  ],
  "parentLinks": [],
  "marks": []
}
```

### Locale anglaise (locales/en/people.json)

```json
{
  "occupation": "Tenant nommé au rouleau de 1274",
  "summary": "Petrus Grimoardi appears in the Wolfenbüttel roll of 1274 in the Bouglon and Marmande sector. An onomastic collateral of the Grimoard group, contemporary with Grimoardus de Pico and the seigneur de Picon of Eynesse."
}
```

## `grimoardus-de-galenx-1274`

### Notice française (family.json)

```json
{
  "id": "grimoardus-de-galenx-1274",
  "given": "Grimoardus",
  "family": "Galenx",
  "particle": "de",
  "birth": "",
  "death": "",
  "dateDisplay": "1274 · terre in honore Podii-Willelmi",
  "layoutYear": 1276,
  "place": "honneur de Puyguilhem (Podii-Willelmi)",
  "sex": "M",
  "branch": "seigneurs-picon",
  "occupation": "Tenancier in honore Podii-Willelmi",
  "summary": "Grimoardus de Galenx tient terre in honore Podii-Willelmi au rouleau de 1274. Même honneur de Puyguilhem que Grimoardus de Pico dans l’hommage à Édouard Ier : collatéral du réseau Grimoard / Picon en Agenais.\n\nBémont imprime « Grimoardus de Pico » (1274) et traduit « Grimoard du Pic », tandis que le Bulletin de la SHAP, t. 47 (1920), lit le même manuscrit de Wolfenbüttel « Grimoart de Picon » : un trait nasal sur le o final vaut n, et Pico se lit Picon.",
  "tags": [
    "Grimoardus",
    "Galenx",
    "1274",
    "collige"
  ],
  "parents": [],
  "spouses": [],
  "children": [],
  "sources": [
    {
      "label": "Recognitiones, Wolfenbüttel (Guyenne)",
      "url": "https://www.guyenne.fr/ArchivesPerigord/Wolfenbuttel/Recognitiones.htm"
    }
  ],
  "parentLinks": [],
  "marks": [],
  "aliases": [
    "Grimoardus de Pico",
    "Grimoart de Picon",
    "de Pico",
    "de Picon",
    "Grimoard du Pic"
  ]
}
```

### Locale anglaise (locales/en/people.json)

```json
{
  "occupation": "Tenant in honore Podii-Willelmi",
  "summary": "Grimoardus de Galenx holds land in honore Podii-Willelmi in the 1274 roll. The same honour of Puyguilhem as Grimoardus de Pico in the homage to Edward I: a collateral of the Grimoard / Picon network in the Agenais. Bémont prints “Grimoardus de Pico” (1274) and translates “Grimoard du Pic,” while the Bulletin of the SHAP, vol. 47 (1920), reads the same Wolfenbüttel manuscript “Grimoart de Picon”: a nasal stroke over the final o stands for n, so Pico reads Picon."
}
```

# Inventaire personnes (name-links) → `family.json`

Dig 22 XII 2026. Extraction depuis `findings.md`, `site-draft-fr.md`, `dig-plus-loin-quaix`, `dig-bingo-binningi`, `pieces/name-tree/notices.json`, `chapitres.html` (§ Bégon / Picon / Pignone / Begnins). Aucune filiation inventée. Exclus : Alexandre le Grand ; Pingon du Rasht (Tadjikistan).

Corpus public actuel : 543 personnes. Branche `pignone-del-carretto` déjà dense. Les **10 cartes isolées** (pas de `parents` / `children` / `parentLinks`) sont listées en A.

---

## A. Déjà dans `data/family.json` — les 10 cartes isolées

Toutes sous `branch: savoy-tradition` aujourd’hui ; à reclasser vers les branch ids proposés ci-dessous.

| id | Nom | layoutYear / dateDisplay | Lieu | Rôle | Branch suggérée | Connexion suggérée |
|---|---|---|---|---|---|---|
| `begone-asti-899` | Begone Begoni | 899 · Casasco, janv. 899 | Casasco (Asti) | Propriétaire franc | `begon-asti` | Spouse → `ellirada-casasco-899` (à créer) ; bridge `tradition` vers Henry d’Aix (piste onomastique, pas filiation) |
| `grimoardus-de-pigon-1076` | Grimoardus de Pigon / Picon | 1076 · témoin 1074–1087 | Conques / Eynesse | Témoin seigneurial | `seigneurs-picon` | Bridge `tradition` → `bertrand-picono-1244` / Henry (même graphie, sans acte de parenté) |
| `johannes-piconis-grenoble-1095` | Johannes Piconis | 1095 · v. 1090–1095 | Saint-Martin-le-Vinoux | Tenancier (chabanaria) | `dauphine-piconis` | Bridge `tradition` → `flurimondo-piconis-grenoble-1390` (continuité de forme, pas filiation) |
| `guilielmus-beggo-biella-1230` | Guilielmus Beggo | 1230 · 27 IV 1230 | Biella | Témoin épiscopal | `begon-asti` | Bridge `tradition` → Henry 1225 (contemporain piémontais) |
| `nicolas-piconis-savone-1259` | Nicolas Piconis | 1259 · gouverneur | Savone | Gouverneur | `picon-savone` | Parent de la maison Picon d’Andrezel ; bridge `collige` → descendants (JB-Louis à créer) |
| `flurimondo-piconis-grenoble-1390` | Flurimondo Piconis | 1390 · 16 VI 1390 | Grenoble | Sacristain dominicain | `dauphine-piconis` | Bridge `tradition` ← Johannes 1095 |
| `guy-de-picons-rochefort` | Guy de Picons | 1450 · liasse 1369–1542 | Rochefort-sur-le-Doubs | Capitaine-châtelain | `aix-picono-witnesses` (ou branche Bourgogne) | Bridge `tradition` → Aix *Picono* (forme voisine) |
| `vuillermus-pinco-1247` | Vuillermus de Pinco | 1247 · mai 1247 | Saint-Hugon | Témoin | `aix-picono-witnesses` | Bridge `tradition` → `bertrand-picono-1244` |
| `guillelmus-picono-1256` | Guillelmus Picono | 1256 · 25 III 1256 | Castellane | Témoin Lérins | `aix-picono-witnesses` | Bridge `tradition` → `pignone-rostaino` (même ville, 1290) et Bertrand Aix |
| `bertrand-picono-1244` | Bertrand de Picono | 1244 · 1244 / chanoine 1246 | Aix | Chanoine, témoin | `aix-picono-witnesses` | Bridge `tradition` → `henry-aix-1225` / `pierre-consul-aix-1255` (même ville, pas fils) |

### Déjà présents (hors isolés), utiles comme ancres

- `henry-aix-1225` — Henry de Pingon (souche)
- `pierre-consul-aix-1255` — Pierre de Pigon, syndic 1256 (déjà `parentLinks` tradition → Henry)
- `pignone-giacomo-campagnola` — Giacomo di Campagnola dit Pignone (branche `pignone-del-carretto`, enfants)
- `pignone-rostaino` — Rostaino Pignone, baillie Castellane 1290 (`parentLinks` tradition → Giacomo)
- Maison Pignone del Carretto : Marcello, Lelio/Aurelio × Costanza del Carretto, etc. (déjà densifiés)

---

## B. Personnes à ajouter (sources nomment ; pas encore dans `family.json`)

### begon-paris

- **id:** `begon-paris-816`
  - **Nom:** Bégon (Bego / Picco / Bigo)
  - **layoutYear / dateDisplay:** 816 · comte, † 28 X 816
  - **Lieu:** Paris / Toulouse / Septimanie
  - **Rôle:** Comte de Paris et de Toulouse, marquis de Septimanie ; gendre de Louis le Pieux
  - **Résumé:** Le comte Bégon, *comes nomine Bego*, meurt le 28 octobre 816. Les diplômes et l’obituaire écrivent Bego et Begonis ; Ermold le Noir écrit Bigo et Bigonem ; les annales de Lorsch le nomment Picco, *primus de amicis Regis*. Un même homme illustre porte ainsi le radical en B et en P, un siècle avant les lieux *ad Pigo* du Lyonnais.
  - **Sources:** Annales de Lorsch 816 ; Depoin, Comtes de Paris ; Ermold ; Lot, *Romania* 1897 ; Förstemann 1856 col. 257 ; [WP Bégon de Paris](https://fr.wikipedia.org/wiki/B%C3%A9gon_de_Paris)
  - **Connexions:** Spouse filiation → `elpheid-alpaide` (source : Lorsch / tradition carolingienne). Bridges `tradition` vers Becco Clermont, abbés de Conques, Henry d’Aix (piste onomastique).
  - **Déjà?** Non (seulement nœuds name-tree `bego` / `picco` / `begue`)

- **id:** `elpheid-alpaide`
  - **Nom:** Elpheid / Alpaïde
  - **layoutYear / dateDisplay:** v. 800 · épouse du comte Bégon
  - **Lieu:** Cour carolingienne
  - **Rôle:** Fille de l’empereur Louis le Pieux (selon Lorsch / Depoin)
  - **Résumé:** Les annales de Lorsch, sous l’année 816, disent que Picco avait épousé *Elpheid*, fille de l’empereur. Les compilations françaises la nomment Alpaïde. La filiation impériale est celle que portent les annales et Depoin ; elle honore le comte sans inventer de lien vers Aix.
  - **Sources:** Annales de Lorsch 816 (verbatim *Elpheid*) ; Depoin ; chapitres `#bego-bigon`
  - **Connexions:** Parent filiation → Louis le Pieux (hors corpus ; ne pas inventer carte empereur sauf besoin). Spouse → `begon-paris-816`.
  - **Déjà?** Non

### forstemann-attestations (personnes datées ; identité mince)

Ne pas fusionner en une seule carte. Soft : attestations du radical BIG.

| id | Nom | Year | Lieu | Rôle | Note |
|---|---|---|---|---|---|
| `bicgo-659` | Bicgo | 659 | Francie mérovingienne | Nommé (Pardessus) | Förstemann col. 256 |
| `beccus-713` | Beccus | 713 | Weissenburg / Alsace | Traditiones Wizenburgenses | col. 257 |
| `bicco-731` | Bicco | 731 | Francie | Pardessus | col. 256 |
| `picho-760` | Picho | 760 (aussi 816, 824, 853) | Alamannie / Souabe | Neugart / Kausler | col. 257 ; une carte suffit pour la série |
| `piccho-810` | Piccho | 810 / 818 | Alamannie | Neugart / Kausler | col. 257 ; optionnel si fusionné avec Picho |
| `pigo-866` | Pigo | 866 | Rhénanie (charte) | Nommé | col. 257 |
| `bega-clermont-938` | Bega / Bego | 938 / 1000 | Clermont | Évêque d’Auvergne | Mabillon 938 ; concile d’Anicium 1000 |

- **Sources communes:** Förstemann, *Altdeutsches Namenbuch* I (1856), col. 256–258, [IA](https://archive.org/details/bub_gb_rw4JAAAAQAAJ)
- **Connexions:** Bridges `tradition` entre elles et vers `begon-paris-816` / `becco-clermont-vie` (stemme BIG, pas filiation)
- **Déjà?** Non (name-tree seulement)

### begon-asti (compléter Begone)

- **id:** `ellirada-casasco-899`
  - **Nom:** Ellirada
  - **layoutYear / dateDisplay:** 899 · janvier 899
  - **Lieu:** Casasco (diocèse d’Asti)
  - **Rôle:** *coniux Begoni*, *ex genere Francorum*
  - **Résumé:** En janvier 899, Ellirada, femme de Begone, vend à l’évêque Staurasius d’Asti des biens à Casasco et ailleurs, avec le consentement de son époux. La charte la dit *ex genere Francorum*. Couple franc sur l’axe piémontais, un siècle après le comte Picco.
  - **Sources:** HPM Chartarum I, 1836, n° LV, col. 91–92, [IA](https://archive.org/details/HistoriaePatriaeMonumenta1)
  - **Connexions:** Spouse / filiation d’alliance → `begone-asti-899` (charte : *coniux Begoni*)
  - **Déjà?** Non (nommée seulement dans le résumé de Begone)

### begon witnesses Cluny / Savigny

- **id:** `begonis-cluny-912`
  - **Nom:** Begonis
  - **layoutYear / dateDisplay:** 912/913 · 30 X
  - **Lieu:** Anzy-le-Duc (Bourgogne)
  - **Rôle:** Témoin d’un *placitum* comtal (avec le comte Roger)
  - **Résumé:** Le 30 octobre 912 ou 913, Begonis signe parmi les témoins qui restaurent la villa d’Aiona à Cluny, aux côtés de Roger, Guigon, Guichard, Onfroi et Francon. Attestation bourguignonne du prénom, entre le comte carolingien et les abbés de Conques.
  - **Sources:** Chartes de Cluny t. I, n° 192, p. 180
  - **Connexions:** Bridge `tradition` → `begon-paris-816` / Conques
  - **Déjà?** Non

- **id:** `begonis-maconnais-930`
  - **Nom:** Begonis
  - **layoutYear / dateDisplay:** 927–942
  - **Lieu:** Mâconnais (*Vetus Curte*)
  - **Rôle:** Témoin ; frère d’Arlebaldus
  - **Résumé:** Dans le Mâconnais, entre 927 et 942, Begonis signe une charte de Cluny. L’acte le dit frère d’Arlebaldus. Deux frères porteurs du même horizon onomastique, sans lien d’acte vers Aix.
  - **Sources:** Chartes de Cluny t. I, n° 300, p. 301
  - **Connexions:** Parent filiation / frère → `arlebaldus-maconnais-930` (source : *fratris ejus*). Bridge `tradition` vers Cluny 912.
  - **Déjà?** Non

- **id:** `arlebaldus-maconnais-930`
  - **Nom:** Arlebaldus
  - **layoutYear / dateDisplay:** 927–942
  - **Lieu:** Mâconnais
  - **Rôle:** Témoin ; frère de Begonis
  - **Résumé:** Arlebaldus paraît avec son frère Begonis dans la charte de Cluny pour *Vetus Curte*. Il ancre la fratrie mâconnaise du prénom Bego au Xe siècle.
  - **Sources:** Idem n° 300
  - **Connexions:** Frère → `begonis-maconnais-930`
  - **Déjà?** Non

- **id:** `begonis-savigny-1000`
  - **Nom:** Begonis
  - **layoutYear / dateDisplay:** v. 1000
  - **Lieu:** Lyonnais (*pago Lugdunensi*)
  - **Rôle:** Témoin (abbaye de Savigny)
  - **Résumé:** Vers l’an mil, sous l’abbé Hugo, Begonis signe au cartulaire de Savigny, dans le même livre qui conserve *Adpigo* en 832. Le Lyonnais relie ainsi le lieu *Pigo* et le prénom Bego.
  - **Sources:** Cartulaire de Savigny t. I, n° 572
  - **Connexions:** Bridge `tradition` → Adpigo (lieu) / `begonis-cluny-912`
  - **Déjà?** Non

### Conques (abbés et témoins Bego)

- **id:** `bego-conques-852`
  - **Nom:** Bego
  - **layoutYear / dateDisplay:** 852 · mars 852
  - **Lieu:** Conques (Rouergue)
  - **Rôle:** Abbé de Conques
  - **Résumé:** En mars 852, le cartulaire de Conques nomme le vénérable Bego abbé. Le prénom ouvre ainsi la branche rouergate, un siècle avant Begonis de Conchas et Grimoardus de Pigon.
  - **Sources:** Cartulaire de Conques (Desjardins 1879), n° 212, [IA](https://archive.org/details/cartulairedelabb00desjuoft)
  - **Connexions:** Bridge `tradition` → `begonis-de-conchas-1078` / `begon-iii-conques`
  - **Déjà?** Non (name-tree `conques-bego`)

- **id:** `begonis-de-conchas-1078`
  - **Nom:** Begonis de Conchas
  - **layoutYear / dateDisplay:** 1078 · 27 VI 1078
  - **Lieu:** Conques
  - **Rôle:** Témoin
  - **Résumé:** Le 27 juin 1078, Begonis de Conchas signe au cartulaire de Conques. Dans les mêmes décennies, Grimoardus s’écrit de Pigon et de Picon, et l’abbé Begonem tient le siège.
  - **Sources:** Conques n° 20
  - **Connexions:** Bridge `tradition` → `grimoardus-de-pigon-1076` / `begon-iii-conques`
  - **Déjà?** Non

- **id:** `begon-iii-conques`
  - **Nom:** Bégon III (abbatem Begonem)
  - **layoutYear / dateDisplay:** 1087–1108
  - **Lieu:** Conques
  - **Rôle:** Abbé de Conques
  - **Résumé:** Entre 1087 et 1108, l’abbé Begonem tient Conques. Son tombeau porte *De nomine Bego vocatus*. La même charte n° 84 nomme la vigne *de Pinconesca*, voisinage du radical Picon dans le dossier abbatial.
  - **Sources:** Conques n° 84
  - **Connexions:** Bridge `tradition` → `bego-conques-852` / Grimoardus
  - **Déjà?** Non

### seigneurs-picon (Guyenne) + La Selve

- **id:** `guillaume-alaman-begon-1150`
  - **Nom:** Guillaume Alaman
  - **layoutYear / dateDisplay:** v. 1150
  - **Lieu:** Bégon (La Selve, Aveyron)
  - **Rôle:** Seigneur de Bégon ; donateur aux Templiers
  - **Résumé:** Vers 1150, Guillaume Alaman, seigneur de Bégon, donne l’église et le village aux Templiers. De ce don naît la commanderie de La Selve. Guérard rend le lieu par *Piconum, Pigo, Bégon*.
  - **Sources:** chapitres `#begon-piconum` ; Guérard Saint-Victor t. II p. 891 ; [La Selve WP](https://fr.wikipedia.org/wiki/La_Selve_(Aveyron))
  - **Connexions:** Bridge `tradition` → village Bégon / Grimoardus (Rouergue)
  - **Déjà?** Non

- **id:** `bego-las-salas-1150` — Bego de Las Salas, témoin 1150, La Selve. Bridge `tradition` → Guillaume Alaman.
- **id:** `bego-vereiras-1150` — Bego de Vereiras, témoin 1150. Idem.
- **id:** `deusde-de-begoin-1150` — Deusde de Begoin, prêtre. Idem.
  - **Sources:** chapitres `#begon-piconum` (cartulaire La Selve)

- **id:** `r-de-gavaudun-1272`
  - **Nom:** R. de Gavaudun
  - **layoutYear / dateDisplay:** 1272
  - **Lieu:** Eynesse (Gironde)
  - **Rôle:** Épouse du seigneur de Picon
  - **Résumé:** En 1272, le testament de R. de Gavaudun, femme du seigneur de Picon, prolonge le fief d’Eynesse déjà lié à Grimoardus de Pigon au XIe siècle. Le prénom de l’époux n’est pas donné dans les notices colligées.
  - **Sources:** findings.md ; études Pays Foyen / château de Picon
  - **Connexions:** Spouse → `seigneur-picon-eynesse-1272` (anonyme). Bridge `tradition` → `grimoardus-de-pigon-1076`
  - **Déjà?** Non

- **id:** `seigneur-picon-eynesse-1272`
  - **Nom:** (N.) seigneur de Picon
  - **layoutYear / dateDisplay:** 1272
  - **Lieu:** Château de Picon, Eynesse
  - **Rôle:** Seigneur de Picon
  - **Résumé:** Le seigneur de Picon apparaît par le testament de son épouse en 1272. Les sources colligées ne livrent pas son prénom. Il tient le château d’Eynesse sur la Dordogne, dans la continuité du fief que l’éditeur de Conques rattache à Grimoardus.
  - **Sources:** Idem
  - **Connexions:** Spouse → `r-de-gavaudun-1272` ; bridge `tradition` → Grimoardus
  - **Déjà?** Non

### becco / VIᵉ s.

- **id:** `becco-clermont-vie`
  - **Nom:** Becco / Becgo
  - **layoutYear / dateDisplay:** 511–533 (milieu VIe s.)
  - **Lieu:** Clermont (Auvergne)
  - **Rôle:** Comte de Clermont
  - **Résumé:** Grégoire de Tours nomme le comte Becco de Clermont. Depoin retient la forme *Becgo comes*. Le prénom ouvre, dans l’arbre du nom, la série germanique en Bego dont le comte Bégon de 816 et Pingon peuvent se lire comme une continuation illustre, sans filiation d’acte.
  - **Sources:** Grégoire de Tours, *Liber de passione S. Juliani*, c. 16 ; Depoin ; chapitres `#bego-bigon`
  - **Connexions:** Bridge `tradition` → `begon-paris-816` / Förstemann
  - **Déjà?** Non (name-tree `becco`)

### picon-savone (descendants)

- **id:** `jean-baptiste-louis-picon-1727`
  - **Nom:** Jean-Baptiste-Louis Picon
  - **layoutYear / dateDisplay:** 1663–1727
  - **Lieu:** Andrezel (Brie) / Constantinople
  - **Rôle:** Ambassadeur ; maison Picon d’Andrezel
  - **Résumé:** Jean-Baptiste-Louis Picon (1663–1727), ambassadeur à Constantinople, illustre la maison de Picon passée de Savone à Andrezel en Brie. Les titres de la maison remontent à Nicolas Piconis, gouverneur de Savone en 1259. Les armes diffèrent de celles d’Aix.
  - **Sources:** *Généalogie de la Maison de Picon* (ms. 1698–1700) ; [Adeline](https://www.adeline-livresanciens.fr/items/genealogie-de-la-maison-de-picon/)
  - **Connexions:** Bridge `collige` / `tradition` → `nicolas-piconis-savone-1259` (souche de maison, pas acte de filiation produit ici)
  - **Déjà?** Non

### pignone-naples / Pinco parallèle

- **id:** `andrea-pinco-naples-1347`
  - **Nom:** Andrea Pinco
  - **layoutYear / dateDisplay:** 1347
  - **Lieu:** Naples
  - **Rôle:** Chevalier (*Milite*)
  - **Résumé:** Andrea Pinco, chevalier de Naples, vivait en 1347. Aldimari le place immédiatement après les chapitres Pignone et Pinelli. Forme *Pinco* parallèle à Vuillermus de Pinco (1247) et aux Pignone, sans filiation prouvée.
  - **Sources:** Aldimari, *Memorie historiche*, 1691, liv. III, p. 686, [IA](https://archive.org/details/bub_gb_VY3PDPSSSFcC)
  - **Connexions:** Bridge `tradition` → `vuillermus-pinco-1247` / `pignone-giacomo-campagnola`
  - **Déjà?** Non

### begon-blois

- **id:** `michel-begon-1710`
  - **Nom:** Michel Bégon
  - **layoutYear / dateDisplay:** 1638–1710 · anobli 1652
  - **Lieu:** Blois / Rochefort / Saintonge
  - **Rôle:** Intendant de Rochefort (*Begonia*)
  - **Résumé:** Michel Bégon (1638–1710), intendant de Rochefort, appartient à la famille Bégon du comté de Blois, anoblie en 1652. Même stock de surnom que le prénom carolingien, maison distincte, anoblissement moderne. Soft parallèle, jamais souche d’Aix.
  - **Sources:** findings.md table §2 ; armes *d’azur au chevron…*
  - **Connexions:** Bridge `tradition` (parallèle onomastique seulement) → `begon-paris-816`
  - **Déjà?** Non

### binningi-begnins

**Pas de personne individuelle nommée** dans les sources lues (Suter, Perrenot, DHS Hausmann : « nobles de Begnins » vassaux des Prangins dès 1145, sans prénoms).  
**Ne pas inventer** de cartes pour Bino / Bingo / Benno : ce sont des eponymes reconstruits (name-tree `bino`, `bingo`, `pingo` = appareils onomastiques, pas des actes).  
**Maison / groupe** seulement : voir § C.

### picco-houses

Manno (*Il Patriziato Subalpino* t. 26) recense Picco / Piccon / Piccone (Avigliana, Cuneo, Albissola Marina). **Aucun individu nommé avec date** dans findings / site-draft / chapitres. Branche maison sans cartes personnes pour l’instant.

### aix-picono-witnesses

Déjà couverts par les 10 isolés + Pierre. Pas d’autre témoin *Picono* nommé à ajouter.

---

## C. Nouvelles branches (`branches[]`)

| id | Label FR | Note |
|---|---|---|
| `begon-paris` | Comtes et prénom Bégon (Paris · carolingien) | Comte Bégon †816 (*Bego / Picco / Bigo*), épouse Elpheid/Alpaïde ; stemme Förstemann BIG en amont. Piste onomastique vers Pingon, sans filiation d’acte. |
| `forstemann-attestations` | Attestations Förstemann (radical BIG) | Bicgo 659, Beccus 713, Bicco 731, Picho, Piccho, Pigo 866, évêque Bega de Clermont 938. Identités minces ; bridges `tradition` seulement. |
| `begon-asti` | Begoni d’Asti et Beggo de Biella | Begone et Ellirada (Casasco 899) ; Guilielmus Beggo (Biella 1230). Axe franc / piémontais. |
| `dauphine-piconis` | Piconis du Dauphiné | Johannes Piconis v. 1095 (Saint-Martin-le-Vinoux) ; Flurimondo Piconis, sacristain, 1390 (Grenoble). Continuité de forme sur trois siècles. |
| `seigneurs-picon` | Seigneurs de Picon (Eynesse · Conques) | Grimoardus de Pigon/Picon 1074–1087 ; seigneur de Picon et R. de Gavaudun 1272 ; voisinage La Selve (Guillaume Alaman, témoins Bego). |
| `picon-savone` | Maison de Picon (Savone · Andrezel) | Nicolas Piconis 1259 ; Jean-Baptiste-Louis Picon 1663–1727. Armes distinctes d’Aix. |
| `aix-picono-witnesses` | Témoins Picono / Pinco / Picons | Bertrand de Picono 1244–1246 ; Vuillermus de Pinco 1247 ; Guillelmus Picono Castellane 1256 ; Guy de Picons Rochefort. À côté de Pierre syndic et d’Henry. |
| `binningi-begnins` | Binningi et nobles de Begnins | Gens *Binningi* / *Binningos* (reconstruction Perrenot–Suter) ; nobles de Begnins vassaux des Prangins dès 1145 (DHS). Pas de personne individuelle à dater ; groupe / lieu. |
| `picco-houses` | Picco / Piccon / Piccone (Piémont · Ligurie) | Maisons recensées par Manno (Avigliana, Cuneo, Albissola). Parallèle héraldique (*picca*) ; individus non encore sortis des sources. |
| `begon-blois` | Famille Bégon (Blois · Saintonge) | Michel Bégon 1638–1710, intendant de Rochefort. Anoblissement 1652. Parallèle de surnom moderne. |
| `pignone-naples` | *(déjà)* `pignone-del-carretto` | Ne pas dupliquer. Ajouter seulement `andrea-pinco-naples-1347` en bridge `tradition` vers cette branche ou `aix-picono-witnesses`. |

Reclasser les 10 isolés hors de `savoy-tradition` vers ces ids (sauf si l’UI exige encore `savoy-tradition` pour les pistes : alors garder `branch` + `tags`).

---

## D. Ne pas ajouter comme personnes

| Élément | Raison |
|---|---|
| Bino, Bingo, Pingo, Pingon (α/β) | Eponymes / reconstructions (name-tree) |
| Adpigo / ad Pigo, Piconum, Binningos | Lieux |
| Alexandre le Grand ; Alexandria / Rasht | Exclus par consigne |
| Louis le Pieux (sauf si carte impériale voulue) | Hors maison ; filiation d’Elpheid peut rester textuelle |
| Picco/Piccon/Piccone sans prénom daté | Maison seulement jusqu’à dig Manno nominatif |
| « Nobles de Begnins » sans nom | Groupe DHS, pas d’individus dans les sources lues |
| Doublons name-tree `begonis`, `bigo`, `bicgo`, `bico`, `picco` pour le **même** comte 816 | Une seule carte `begon-paris-816` ; le name-tree garde les graphies |

---

## E. Ordre d’implémentation suggéré

1. Déclarer les `branches[]` nouvelles.
2. Ajouter couples à filiation source : Begone↔Ellirada ; Bégon↔Elpheid ; Begonis↔Arlebaldus (frère) ; R. de Gavaudun↔seigneur Picon.
3. Ajouter abbés / témoins Conques–Cluny–Savigny ; Becco ; Förstemann (batch soft).
4. Ajouter Andrea Pinco, JB-Louis Picon, Michel Bégon, Guillaume Alaman (+ 3 témoins La Selve).
5. Rebrancher les 10 isolés + bridges `tradition`/`collige` vers Henry / Pierre / Giacomo / Rostaino / Nicolas.
6. Ne toucher ni ids existants Pignone, ni parent links `acte`/`arret` de la lignée Pingon.

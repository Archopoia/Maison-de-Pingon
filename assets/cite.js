/* Liens des sources affichées. Aucune adresse n’est inventée :
   chaque URL est déjà citée sur le site, ou c’est un fichier du dépôt. */
(function (root, factory) {
  const api = factory();
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  root.PingonCite = api;
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  const MIRADOR = "https://mirador.scdi-montpellier.fr/?idmanifest=";
  const WIKI_1759 =
    "https://fr.wikisource.org/wiki/Le_grand_dictionnaire_historique/%C3%A9d._de_1759/Pingon";
  const ARRET = "https://archive.org/details/VEAE082423";
  const RULES = [
    [/pieces\/[^\s,;)]+\.(?:md|html|jpg|jpeg|png|pdf|txt)/i, null],
    [/Fiche familiale|fils de Clément-César/i, "monographie.html#xxe-vivants"],
    [/Inventaire Cusy \/ monographie familiale/i, "monographie.html#savoy"],
    [/27-18bis|preuves? de Malte|Preuve Malte 1560/i, MIRADOR + "7058"],
    [/27-21/i, MIRADOR + "7062"],
    [/27-22/i, MIRADOR + "7063"],
    [/16-428/i, MIRADOR + "6206"],
    [/27-23|mémoire de (?:la maison de )?Cusy|Mémoire 27-23|tradition 27-23|Guichenon H 97|^Guichenon :/i, MIRADOR + "7064"],
    [/Wikisource|Dict\.?\s*hist\.?\s*1759|Moréri/i, WIKI_1759],
    [/Arrêt|Turin/i, ARRET],
    [/1E2328/i, "https://archives.rhone.fr/media/3ec9b370-b9ff-4f06-9492-a74ccb89db1e.pdf"],
    [/1E2329|1E2331|1E2333|1E2377|1E2394/i, "pieces/sources/gaspard-1e2329-2331-2377-note.md"],
    [/48H96/i, "https://archives.rhone.fr/ark:/28729/lgc4jb7s3fmx"],
    [/48H\b|Guigue/i, "https://archive.org/details/inventairesomma00rhgoog"],
    [/25 B|reprise de fief|Baux/i, "https://archive.org/details/bub_gb_NDQ1AAAAQAAJ"],
    [/3 E 1774|3 E 1775|3E 1774|Rivat/i, "pieces/sources/lignee-aranc-2026-12-14.md"],
    [/LOT2520|Mariage Aranc 22/i, "pieces/sources/aranc-bms-ark-note.md"],
    [/\bH 62\b/i, "chapitres.html#lieux"],
    [/AD Ain \(acte Neyron/i, "chapitres.html#village"],
    [/Ain Bugey Histoire - Saint-Michel|ain-bugey-histoire \(vicaire/i, "https://ain-bugey-histoire.com/ain-01/decouverte-villages-ain/histoire-village-ain/24-1-histoire-aranc"],
    [/ABIS Belley/i, "http://abisbelley.blogspot.com/2014/08/a-propos-de-la-tuilerie-de-la-paliere.html"],
    [/Archiv für schweizerische Geschichte/i, "chapitres.html#poncin-notaires"],
    [/Artefeuil/i, "https://archive.org/details/bub_gb_qaJYAAAAMAAJ"],
    [/Missale Praedicatorum|Heid-Guillaume/i, "pieces/sources/devos-mareschal-calames-note.md"],
    [/Blasonario/i, "http://www.blasonariosubalpino.it/Appendices6.html"],
    [/^Les actes$/i, "monographie.html#filiberto-naissance"],
    [/arbres? de la famille/i, "pieces/sources/geneanet-cusy-geneve-2026-12-14.md"],
    [/IA74002481/i, "https://fr.wikipedia.org/wiki/Ch%C3%A2teau_de_Cusy"],
    [/Devos/i, "pieces/sources/devos-mareschal-calames-note.md"],
    [/Faure David-Nillet|\bTFDN\b/i, "chapitres.html#praticiens"],
    [/\bForas\b/i, "pieces/sources/foras-iv-pingon-cote-note.md"],
    [/Geneanet lucile1950|\blucile1950\b/i, "https://gw.geneanet.org/lucile1950"],
    [/Geneanet faust3|\bfaust3\b|l’arbre de Faust|arbre Faust|arbres Faust|Mêmes arbres/i, "https://gw.geneanet.org/faust3"],
    [/Geneanet dubreuil|\bdubreuil\b/i, "https://gw.geneanet.org/dubreuil"],
    [/db8912/i, "pieces/sources/geneanet-aranc-2026-12-03.md"],
    [/patjack01/i, "https://gw.geneanet.org/patjack01?lang=fr&n=de+pingon&p=aime+vincent+gaspard"],
    [/rsylvie74/i, "https://gw.geneanet.org/rsylvie74?lang=fr&n=de+pingon&p=emmanuel+philibert"],
    [/patrickscellie/i, "https://gw.geneanet.org/patrickscellie?lang=fr&n=de+pingon&p=emmanuel+philibert"],
    [/\bGeneanet\b|\bMan8rove\b/i, "https://www.geneanet.org/nom-de-famille/PINGON"],
    [/Jacquet/i, "pieces/sources/aranc-revolution-jacquet-note.md"],
    [/Lainé/i, "https://archive.org/details/archivesgnalogi03laingoog/page/n14/mode/1up"],
    [/Lombard Déaux|USHR/i, "pieces/sources/givors-baronie-1e2333-note.md"],
    [/Goussancourt|Martyrologe/i, "https://archive.org/details/bub_gb_-IwL8ntNeU8C"],
    [/e-rara|e‑rara/i, "chapitres.html#malte-offices"],
    [/Monographie maison/i, "monographie.html"],
    [/Mugnier/i, "chapitres.html#poncin-notaires"],
    [/Noticia/i, "chapitres.html#malte-offices"],
    [/Olivier/i, "https://archive.org/details/manueldelamateur05oliv?q=Pingon"],
    [/Requête de Belley|Requête (?:de |Belley )?1906|Requête Belley|Même requête/i, "monographie.html#belley-1906"],
    [/Treccani/i, "https://www.treccani.it/enciclopedia/filiberto-pingone_(Dizionario-Biografico)/"],
    [/WP Mécalac|M[ée]calac|grutiers/i, "https://fr.wikipedia.org/wiki/Mecalac"],
    [/Transcâble|remontees-mecaniques/i, "https://remontees-mecaniques.net/bdd/liste-6-55-transcable.html"],
    [/kran-info|pingon-kran-info/i, "pieces/sources/members/pingon-kran-info-2013.pdf"],
    [/basias-mecalac/i, "pieces/sources/members/basias-mecalac-rha7400469.pdf"],
    [/Ligue savoisienne|Renaissance Ligue/i, "https://www.ligue-savoisienne.com/"],
    [/Miroir Academic/i, "personnes.html#jean-1952"],
    [/INA|Mediaclip/i, "https://mediaclip.ina.fr/fr/grc9603308287-la-ligue-savoisienne.html"],
    [/Discording Tales/i, "https://www.thediscordingtales.com/"],
    [/LinkedIn/i, "https://linkedin.com/in/hugues-ii-w-b-de-pingon"],
    [/Linköping|BIOCRACY/i, "personnes.html#hugues"],
    [/Wikipedia IT/i, "https://it.wikipedia.org/wiki/Filiberto_Pingone"],
    [/Penn Colenda|Colenda/i, "https://colenda.library.upenn.edu/catalog/81431-p37d2qq3m"],
    [/Columbus Rare Books/i, "https://www.columbusrarebooks.com/pages/books/909/philibert-de-pingon/sindon-evangelica-accesserunt-hymni-aliquot-insignis-bulla-pontificia"],
    [/Biblioteca Reale/i, "https://sindone.univoca.org/?portfolio=torino-biblioteca-reale-sindon-evangelica-accesserunt-hymni-aliquot-insignis-bulla-pontifica"],
    [/Sindon evangelica 1581/i, "https://commons.wikimedia.org/wiki/File:Pingone_Emanuele_Filiberto._Sindon_Evangelica_Accesserunt_hymni_aliquot,_insignis_bulla_pontificia._Torino,_Eredi_di_Niccol%C3%B2_Bevilaqua,_1581.png"],
    [/Perrillat/i, "https://hal.science/hal-04916109/document"],
    [/OpenEdition Alpara|Alpara/i, "https://books.openedition.org/alpara/1574"],
    [/OpenEdition PUR/i, "https://books.openedition.org/pur/129864"],
    [/Stanford/i, "http://republicofletters.stanford.edu/publications/voltaire/correspondents/"],
    [/Voltaire →/i, "monographie.html#connexions"],
    [/Portrait Dupra|Commons - Portrait/i, "https://commons.wikimedia.org/wiki/File:Portrait_of_Gaspard_de_Pingon_de_Prangin_(by_Giuseppe_Dupra).png"],
    [/Commons - Maison Pingon|Commons - Sindon/i, "https://commons.wikimedia.org/wiki/File:Maison_Pingon_Annecy_1.jpg"],
    [/Lake Annecy Story/i, "https://lakeannecystory.com/the-story/chapter-six/"],
    [/Archi-Wiki|Tourisme Annecy/i, "https://www.archi-wiki.org/Adresse:Maison_Pingon_%28Annecy%29"],
    [/Archiginnasio/i, "personnes.html#charles-emmanuel-pingon"],
    [/Wikipédia/i, "https://fr.wikipedia.org/wiki/Emmanuel-Philibert_de_Pingon"],
    [/AN Cultes|AN F\/7/i, "recherche.html"],
    [/Note Lochieu|1J 1497|1 J 1497|Baptême à Lochieu/i, "chapitres.html#lochieu-1617"],
    [/Même acte/i, "monographie.html#mariage-1789"],
    [/Prot\. 7|Répertoire des protocoles ducaux/i, "chapitres.html#poncin-notaires"],
    [/WP Emmanuel-Philibert|La Motte-Servolex/i, "https://fr.wikipedia.org/wiki/Emmanuel-Philibert_de_Pingon"],
    [/Wikipédia, Écully|Maison des Lions|Écully/i, "https://fr.wikipedia.org/wiki/%C3%89cully"],
    [/Hadès|hades/i, "http://forum.hades-presse.com/viewtopic.php?t=6326"],
    [/saintromainengier/i, "https://saintromainengier.fr/louis-pingon"],
    [/contamine-sarzin/i, "chapitres.html#fin-cusy"],
    [/Acad\. Savoie|Brocard|Échelles/i, "chapitres.html#malte-offices"],
    [/Guichenon, 1650|Malyvert/i, "https://archive.org/details/gri_33125010872857"],
    [/Histoire de Bresse/i, "guichenon.html"],
    [/hospitaliers-saint-jean|Feuillets/i, "chapitres.html#malte-offices"],
    [/BM Chambéry/i, "pieces/sources/devos-mareschal-calames-note.md"],
    [/^ad13-gorse-2026-12-02\.md$/i, "pieces/sources/ad13-gorse-2026-12-02.md"],
    [/^ad13-gorse-2026-12-04\.md$/i, "pieces/sources/ad13-gorse-2026-12-04.md"],
    [/^catalogues-hors-geneanet-2026-12-03\.md$/i, "pieces/sources/catalogues-hors-geneanet-2026-12-03.md"],
    [/^dole-etrepigney-note\.md$/i, "pieces/sources/dole-etrepigney-note.md"],
    [/^plaque-pingon-louis-ier-1560-bourgogne\.md$/i, "pieces/sources/plaque-pingon-louis-ier-1560-bourgogne.md"],
    [/^saint-romain-gier-parallel-note\.md$/i, "pieces/sources/saint-romain-gier-parallel-note.md"],
    [/^dig-motte-pingon-toponyme-2026-12-03\.md$/i, "pieces/sources/dig-motte-pingon-toponyme-2026-12-03.md"],
  ];

  const CONFLICT = {
    "fiche, fourchette conservée": { label: "Les arbres de Lucile et de Faust", href: "pieces/sources/geneanet-aranc-2026-12-03.md" },
    "Les arbres de Lucile et de Faust": { label: "Les arbres de Lucile et de Faust", href: "pieces/sources/geneanet-aranc-2026-12-03.md" },
    "lucile1950 cité comme 1673–1706": { label: "L’arbre de Lucile", href: "https://gw.geneanet.org/lucile1950" },
    "« Anne Galeroz Jasseron » 1673–1706 sur lucile1950": { label: "L’arbre de Lucile", href: "https://gw.geneanet.org/lucile1950" },
    "fiche abrégée": { label: "Les arbres de la famille", href: "pieces/sources/geneanet-aranc-2026-12-03.md" },
    "Les arbres de la famille, année 1649": { label: "Les arbres de la famille", href: "pieces/sources/geneanet-aranc-2026-12-03.md" },
    "db8912, cité dans la notice": { label: "Une fiche d’arbre en ligne", href: "pieces/sources/geneanet-aranc-2026-12-03.md" },
    "titre Devos 1994, privilégié dans la fiche - acte": { label: "Devos, Revue savoisienne, 1994", href: "pieces/sources/devos-mareschal-calames-note.md" },
    dubreuil: { label: "L’arbre de Dubreuil", href: "https://gw.geneanet.org/dubreuil" },
    "arbre patjack01, non substitué à 1748": { label: "L’arbre de patjack01", href: "https://gw.geneanet.org/patjack01?lang=fr&n=de+pingon&p=aime+vincent+gaspard" },
    "chaîne retenue pour le dessin, parce que c'est le lien parents[]": { label: "Requête de 1906 et l’arbre de Faust", href: "monographie.html#belley-1906" },
    "lecture Faust3 - non dessiné comme père": { label: "L’arbre de Faust", href: "https://gw.geneanet.org/faust3" },
    "pas une naissance": { label: "L’arbre de Lucile", href: "https://gw.geneanet.org/lucile1950" },
    "Devos 1994, privilégié": { label: "Devos, Revue savoisienne, 1994", href: "chapitres.html#fin-cusy" },
    Brocard: { label: "Brocard", href: "chapitres.html#fin-cusy" },
    "arbre patjack01, en regard": { label: "L’arbre de patjack01", href: "https://gw.geneanet.org/patjack01?lang=fr&n=de+pingon&p=aime+vincent+gaspard" },
    "anniversaire de la naissance, retenu": { label: "Les actes", href: "monographie.html#filiberto-naissance" },
    "arbres rsylvie74 / dubreuil / patrickscellie, en regard": { label: "Les arbres de la famille", href: "pieces/sources/geneanet-cusy-geneve-2026-12-14.md" },
    "fiche retenue ; Dubreuil dit parfois 1720": { label: "L’arbre de Dubreuil", href: "https://gw.geneanet.org/dubreuil" },
    "arbre, en regard": { label: "Les arbres de la famille", href: "pieces/sources/geneanet-cusy-geneve-2026-12-14.md" },
    "Goussancourt 1643, retenu": { label: "Martyrologe de Goussancourt, 1643", href: "https://archive.org/details/bub_gb_-IwL8ntNeU8C" },
    "arbre, non retenu : Emmanuel est l'aîné": { label: "Les arbres de la famille", href: "pieces/sources/geneanet-cusy-geneve-2026-12-14.md" },
  };

  function externalOf(href) {
    return /^https?:\/\//i.test(href);
  }

  function resolve(raw) {
    const text = String(raw || "").trim();
    if (!text || text === "à sourcer") return null;
    const url = text.match(/https?:\/\/[^\s)]+/);
    if (url) return { href: url[0].replace(/[.,;]+$/, ""), external: true };
    const file = text.match(/pieces\/[^\s,;)]+\.(?:md|html|jpg|jpeg|png|pdf|txt)/i);
    if (file) return { href: file[0], external: false };
    if (/^[\w.-]+\.md$/i.test(text)) return { href: "pieces/sources/" + text, external: false };
    for (const [re, href] of RULES) {
      if (!re.test(text)) continue;
      if (href) return { href, external: externalOf(href) };
      const inner = text.match(re);
      if (inner) return { href: inner[0], external: false };
    }
    const page = text.match(/[A-Za-z0-9./_-]+\.html(?:#[A-Za-z0-9_-]+)?/);
    if (page && !/family\.json/.test(text)) return { href: page[0], external: false };
    return null;
  }

  function skipVariant(variant) {
    const blob = `${variant.source || ""} ${variant.where || ""} ${variant.value || ""}`;
    return /children\[\]|champ birth vide|naissance absente/.test(blob);
  }

  function dateVariant(variant, personId) {
    if (!variant || skipVariant(variant)) return null;
    const known = CONFLICT[String(variant.source || "").trim()];
    let label = known ? known.label : String(variant.source || "").trim();
    let href = known && known.href ? known.href : null;
    if (known && known.person && personId) href = `arbre.html#${personId}`;
    if (!href) {
      const hit = resolve(variant.source) || resolve(variant.where);
      if (hit) href = hit.href;
    }
    if (!href) {
      const page = String(variant.where || "").match(/[A-Za-z0-9./_-]+\.html(?:#[A-Za-z0-9_-]+)?/);
      if (page) href = page[0];
    }
    if (!href && personId) href = `arbre.html#${personId}`;
    if (!label) return null;
    return { value: variant.value, label, href, external: externalOf(href || "") };
  }

  return { resolve, dateVariant, skipVariant };
});

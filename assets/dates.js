/* Dates de l'arbre Pingon.
   L'affichage écrit le mois en français. Il ne fabrique pas de millésime
   et ne change pas la valeur enregistrée.
   Tri : naissance connue d'abord ; sans naissance = non intercalée.
   « an III (1er prairial) » est converti seulement pour le tri (20 mai 1795). */
(function (root, factory) {
  const api = factory();
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  root.PingonDates = api;
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  const ROMAN = {
    I: 1, II: 2, III: 3, IV: 4, V: 5, VI: 6,
    VII: 7, VIII: 8, IX: 9, X: 10, XI: 11, XII: 12,
  };
  const FR_MONTH = [
    null, "janvier", "février", "mars", "avril", "mai", "juin",
    "juillet", "août", "septembre", "octobre", "novembre", "décembre",
  ];
  const EN_MONTH = [
    null, "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
  ];

  function inEnglish() {
    return window.PingonI18n && PingonI18n.lang === "en";
  }

  function months() {
    return inEnglish() ? EN_MONTH : FR_MONTH;
  }

  function frenchifyRoman(s) {
    return String(s).replace(
      /(\d{1,2})\s+(XII|XI|X|IX|VIII|VII|VI|V|IV|III|II|I)\s+(\d{4})/gi,
      (all, day, mon, year) => {
        const name = months()[ROMAN[mon.toUpperCase()]];
        return name ? `${Number(day)} ${name} ${year}` : all;
      }
    );
  }

  function formatDate(raw) {
    if (raw == null) return "";
    const s = String(raw).trim();
    if (!s) return "";
    const iso = s.match(/^(\d{4})-(\d{2})-(\d{2})$/);
    if (iso) {
      const name = months()[Number(iso[2])];
      if (!name) return s;
      return `${Number(iso[3])} ${name} ${iso[1]}`;
    }
    const ym = s.match(/^(\d{4})-(\d{2})$/);
    if (ym) {
      const name = months()[Number(ym[2])];
      return name ? `${name} ${ym[1]}` : s;
    }
    return glossBounds(frenchifyRoman(s));
  }

  function glossBounds(s) {
    if (!inEnglish()) return s;
    let out = String(s)
      .replace(/\baprès\b/gi, "after")
      .replace(/\bapres\b/gi, "after")
      .replace(/\bavant le\b/gi, "before")
      .replace(/\bavant\b/gi, "before")
      .replace(/\bvers\b/gi, "about")
      .replace(/\bv\.\s*/gi, "about ")
      .replace(/\benviron\b/gi, "about")
      .replace(/\bteste\b/gi, "will")
      .replace(/\bmort enfant\b/gi, "died in childhood")
      .replace(/\bannées\b/gi, "");
    out = out.replace(/\bbefore le\b/gi, "before");
    const monthPairs = [
      ["janvier", "January"],
      ["février", "February"],
      ["fevrier", "February"],
      ["mars", "March"],
      ["avril", "April"],
      ["mai", "May"],
      ["juin", "June"],
      ["juillet", "July"],
      ["août", "August"],
      ["aout", "August"],
      ["septembre", "September"],
      ["octobre", "October"],
      ["novembre", "November"],
      ["décembre", "December"],
      ["decembre", "December"],
    ];
    for (const [fr, en] of monthPairs) {
      out = out.replace(new RegExp(`\\b${fr}\\b`, "gi"), en);
    }
    return out.replace(/\s+/g, " ").trim();
  }

  function whenPhrase(raw) {
    const shown = formatDate(raw);
    if (!shown) return "";
    const en = inEnglish();
    if (/^\d{1,2} /.test(shown)) return en ? `on ${shown}` : `le ${shown}`;
    if (/^(janvier|février|mars|avril|mai|juin|juillet|août|septembre|octobre|novembre|décembre|January|February|March|April|May|June|July|August|September|October|November|December) \d{4}$/i.test(shown)) return en ? `in ${shown}` : `en ${shown}`;
    if (/^\d{4}$/.test(shown)) return en ? `in ${shown}` : `en ${shown}`;
    if (/^\d{4}\s*[–-]\s*\d{4}$/.test(shown)) {
      return en
        ? `from ${shown.replace(/\s*[–-]\s*/, " to ")}`
        : `de ${shown.replace(/\s*[–-]\s*/, " à ")}`;
    }
    if (/^\d{4}\s*\/\s*\d{4}$/.test(shown)) {
      const parts = shown.split(/\s*\/\s*/);
      return en ? `in ${parts[0]} or ${parts[1]}` : `en ${parts[0]} ou ${parts[1]}`;
    }
    if (shown.startsWith("~")) return en ? `about ${shown.slice(1).trim()}` : `vers ${shown.slice(1).trim()}`;
    return shown;
  }

  const LOTS = {
    2520: "le registre paroissial d’Aranc, 1787–1789",
    2502: "le registre paroissial d’Aranc",
    2497: "le registre paroissial d’Aranc",
    2471: "le registre d’Aranc, 1643–1650",
    2470: "le registre d’Aranc, 1641–1643",
    114983: "les registres de Vieu, 1721–1726",
    2496: "le registre d’Aranc, 1726–1729",
    2489: "le registre d’Aranc, 1705–1706",
    2476: "le registre d’Aranc, 1658–1679",
  };

  const NOTES = {
    "Jean Pingon (plafond) : aucune date.":
      "Jean Pingon est le plus ancien de cette ligne.",
    "Étienne : †1705 et mariage 1666, naissance absente. Rang face à Joseph (1649 / 1650) non fixé. Félix est l'aîné.":
      "Étienne meurt en 1705 et se marie en 1666. Sa naissance n’est pas connue. Son rang face à Joseph, né en 1649 ou en 1650, n’est pas fixé. Félix est l’aîné.",
    "Joseph marchand : naissance absente. Ordre face à Alexis (°17 VII 1702) non fixé.":
      "Joseph le marchand n’a pas de date de naissance. Alexis naît le 17 juillet 1702.",
    "Marie Savey : naissance « vers 1677 ».":
      "Marie Savey serait née vers 1677.",
    "Mariage Claude × Marie Savey : seulement « après 1706 ».":
      "Le mariage de Claude et de Marie Savey n’est daté que d’après 1706.",
    "Mariage Joseph × Mollie, 18 VI 1725 : cité, non vu (suite AD Vieu 1715–1727).":
      "Joseph épouse Mollie le 18 juin 1725. Le mariage est cité dans les registres de la famille.",
    "Claude François × Cattin : Faure parle d'environ 14 enfants ; six sont fichés. Antoine serait le 3e - l'ordre complet est donc ouvert.":
      "Claude François et Cattin auraient eu environ quatorze enfants, selon Faure. Six sont sur les fiches. Antoine serait le troisième. L’ordre complet n’est pas connu.",
    "Jean Marie : « an III (1er prairial) », affiché tel quel. Équivalence 20 V 1795 = conversion, pas un acte.":
      "Jean Marie est daté de l’an III, le 1er prairial. Le 20 mai 1795 est la conversion de cette date, et non une seconde date d’acte.",
    "Chanoine de Lagnieu : mort vers 1781. Distinct d’Augustin †1844.":
      "Le chanoine de Lagnieu meurt vers 1781. On le distingue d’Augustin, mort en 1844.",
    "Pierre, fils de Pierre-Joseph : « janvier 1952 » sans jour. Jean : 7 I 1952. Ordre tradition familiale.":
      "Pierre, fils de Pierre-Joseph, naît en janvier 1952. Jean naît le 7 janvier 1952.",
    "Claude, fils de Pierre-Joseph : naissance absente.":
      "Claude, fils de Pierre-Joseph, n’a pas de date de naissance.",
    "Aimé-Vincent-Gaspard : 1748 (Devos) contre 1753 (dubreuil). Mariage Montessus « 1773/76 ». Lieu de naissance « dit » Feuillasse (Gex).":
      "Aimé-Vincent-Gaspard naît en 1748 selon Devos, et en 1753 selon l’arbre de Dubreuil. Le mariage avec Montessus est daté de 1773 ou de 1776. Le lieu de naissance est dit la Feuillasse, à Gex.",
    "Gaspard chanoine : † « après 1790 ». Marie-Hyacinthe : † « après 1786? », naissance absente.":
      "Gaspard, le chanoine, meurt après 1790. Marie-Hyacinthe meurt après 1786, et sa naissance n’est pas connue.",
    "Pierre damoiseau : † « avant ~1424 ». François : † « après 1424 ».":
      "Pierre, le damoiseau, meurt avant 1424 environ. François meurt après 1424.",
    "Jean-Antoine : † « avant 1666 ». Mariage 1644 sans jour.":
      "Jean-Antoine meurt avant 1666. Son mariage de 1644 n’a pas de jour.",
    "Plusieurs unions dans la maison : Alexis × Louise Bied, Claude × Barbe Besson, Jean Marie × Rosalie, Jean-Louis × Henriette, Hyacinthe × Malyvert, Louis II × Chabeu (secondes noces), Aymé × Montmayeur, Anthelma Michaud.":
      "Les unions d’Alexis et de Louise Bied, de Claude et de Barbe Besson, de Jean Marie et de Rosalie, de Jean-Louis et d’Henriette, d’Hyacinthe et de Malyvert, les secondes noces de Louis II et de Chabeu, d’Aymé et de Montmayeur, d’Anthelma Michaud, sont celles de la maison.",
    "Requête 1906 (dossier) : un frère Pierre, mort en 1854, « aurait » été inscrit de Pingon. La requête de 1906 le nomme.":
      "La requête de 1906 dit qu’un frère Pierre, mort en 1854, aurait été inscrit de Pingon. La requête de 1906 le nomme parmi les frères.",
    "Jeanne Pingon °~1725 × 1749 Lance à Falletans (Jura) : hors fiches - distincte de Jeanne °1730 Aranc × Galiar.":
      "Jeanne Pingon, née vers 1725, épouse Lance en 1749 à Falletans, dans le Jura. On la distingue de Jeanne, née en 1730 à Aranc, qui épouse Galiar.",
    "Charles / Anthelme / Pie (Aranc 1730–1754) : groupe aimemarchal non raccordé à Étienne †1705 ni à Joseph marchand.":
      "Charles, Anthelme et Pie, à Aranc entre 1730 et 1754, viennent d’un arbre en ligne. On ne les raccorde ni à Étienne, mort en 1705, ni à Joseph le marchand.",
    "Antoine père de Gaspard (1E2329) : lien exact avec Hyacinthe / Marie-Hyacinthe non colligé.":
      "Antoine, père de Gaspard, est dans la cote 1 E 2329. Le lien exact avec Hyacinthe ou Marie-Hyacinthe n’est pas encore établi par un acte.",
    "Prénom de l'épouse d'Augustin côté père : le dossier cite la requête « Geneviève Suzanne Cattin » et l'acte collationné « Suzanne Geneviève Cattin ». Variante d'ordre des prénoms.":
      "Le prénom de l’épouse d’Augustin, du côté du père, varie d’ordre. La requête dit « Geneviève Suzanne Cattin ». L’acte relu dit « Suzanne Geneviève Cattin ».",
    "Enfants du second lit de Claude (Louis 1710, Angélique 1711, Luce 1714–1785, Félicité 1716, Charlotte 1717–1773, Denis 1719, Chrisostome 1721) : années dans la notice de Marie Savey, cités dans la notice de Marie Savey. Affichés comme cités, pas comme personnes du graphe.":
      "Les enfants du second lit de Claude, Louis en 1710, Angélique en 1711, Luce de 1714 à 1785, Félicité en 1716, Charlotte de 1717 à 1773, Denis en 1719 et Chrisostome en 1721, sont cités dans la notice de Marie Savey. Ils n’ont pas de fiche propre. On les montre comme cités, et non comme des personnes de l’arbre.",
  };

  function speakSource(raw) {
    const original = String(raw ?? "").trim();
    if (!original) return "";
    if (NOTES[original]) return NOTES[original];
    let text = frenchifyRoman(original);
    const exact = {
      "Arrêt 1779 OCR / preuve Malte 1560": "Arrêt de 1779 et preuve de Malte, 1560",
      "à sourcer": "Source encore à trouver",
      dubreuil: "L’arbre de Dubreuil",
      lucile1950: "L’arbre de Lucile",
      faust3: "L’arbre de Faust",
      Man8rove: "Un arbre en ligne",
      Geneanet: "Un arbre en ligne",
      "BMS AD Ain FRAD001_EC LOT2520": "Registre paroissial d’Aranc, 1787–1789, aux Archives de l’Ain",
      "tradition 27-23": "Généalogie de la maison",
      "arrêt 1779": "Arrêt de 1779",
    };
    const exactEn = {
      "Arrêt 1779 OCR / preuve Malte 1560": "Ruling of 1779 and Malta proof, 1560",
      "à sourcer": "Source still to be found",
      dubreuil: "The tree of Dubreuil",
      lucile1950: "The tree of Lucile",
      faust3: "The tree of Faust",
      Man8rove: "An online tree",
      Geneanet: "An online tree",
      "BMS AD Ain FRAD001_EC LOT2520": "Parish register of Aranc, 1787–1789, Archives de l’Ain",
      "tradition 27-23": "Genealogy of the house",
      "arrêt 1779": "Ruling of 1779",
    };
    if (Object.prototype.hasOwnProperty.call(exact, text)) {
      text = inEnglish() ? exactEn[text] || exact[text] : exact[text];
      return window.PingonI18n ? PingonI18n.tr(text) : text;
    }
    /* Parenthetical Geneanet citations keep the tree username
       (Geneanet lucile1950 - Name) / (Geneanet, tree tenamor - …).
       Bare source labels become readable: L’arbre de Lucile, sur Geneanet. */
    text = text.replace(/Geneanet,\s*arbre\s+/gi, inEnglish() ? "Geneanet, tree " : "Geneanet, arbre ");
    const geneanetHold = [];
    text = text.replace(
      /Geneanet,\s*tree\s+[A-Za-z0-9_+]+(?:\s*[-–—]\s*[^).,;]*)?/gi,
      (m) => {
        geneanetHold.push(m);
        return `\0GN${geneanetHold.length - 1}\0`;
      }
    );
    text = text.replace(
      /Geneanet\s+[A-Za-z0-9_+]+\s*[-–—]\s*[^).,;]*/gi,
      (m) => {
        geneanetHold.push(m);
        return `\0GN${geneanetHold.length - 1}\0`;
      }
    );
    text = text
      .replace(
        /Geneanet lucile1950/gi,
        inEnglish() ? "The tree of Lucile, on Geneanet" : "L’arbre de Lucile, sur Geneanet"
      )
      .replace(
        /Geneanet dubreuil/gi,
        inEnglish() ? "The tree of Dubreuil, on Geneanet" : "L’arbre de Dubreuil, sur Geneanet"
      )
      .replace(
        /Geneanet faust3/gi,
        inEnglish() ? "The tree of Faust, on Geneanet" : "L’arbre de Faust, sur Geneanet"
      )
      .replace(/Geneanet db8912/gi, inEnglish() ? "an online tree record" : "une fiche d’arbre en ligne")
      .replace(
        /La chaîne Geneanet remonte/g,
        inEnglish() ? "The online trees go back" : "Les arbres en ligne remontent"
      )
      .replace(/\b(?:La |la )?fiche db8912\b/g, inEnglish() ? "a record from that tree" : "une fiche de cet arbre")
      .replace(/db8912, cité/g, inEnglish() ? "an online tree record, cited" : "une fiche d’arbre en ligne, citée")
      .replace(/\bdb8912\b/g, inEnglish() ? "an online tree record" : "une fiche d’arbre en ligne");
    text = text
      .replace(/\bLucile1950\b/gi, inEnglish() ? "the tree of Lucile" : "l’arbre de Lucile")
      .replace(/\bFaust3\b/gi, inEnglish() ? "the tree of Faust" : "l’arbre de Faust");
    if (!inEnglish()) {
      text = text
        .replace(/(?<!de )\bDubreuil\b/g, "l’arbre de Dubreuil")
        .replace(/(?<!de )\bdubreuil\b/g, "l’arbre de Dubreuil")
        .replace(/l’arbre de Man8rove/g, "un arbre en ligne")
        .replace(/(?<!de )\bMan8rove\b/g, "un arbre en ligne");
    } else {
      text = text
        .replace(/(?<!of )(?<!de )\bDubreuil\b/g, "the tree of Dubreuil")
        .replace(/(?<!of )(?<!de )\bdubreuil\b/g, "the tree of Dubreuil")
        .replace(/l’arbre de Man8rove/g, "an online tree")
        .replace(/(?<!de )\bMan8rove\b/g, "an online tree")
        .replace(/\bthe tree of the tree of\b/g, "the tree of")
        .replace(/\bThe tree of the tree of\b/g, "The tree of");
    }
    text = text.replace(
      /chez l’arbre de Lucile et l’arbre de Dubreuil/g,
      inEnglish()
        ? "in the tree of Lucile and in that of Dubreuil"
        : "dans l’arbre de Lucile et dans celui de Dubreuil"
    );
    text = text.replace(/\bLOT(\d+)(?:\s+vue\s+(\d+))?/g, (_, num, vue) => {
      const base = LOTS[num] || (inEnglish() ? "a register of the Archives de l’Ain" : "un registre des Archives de l’Ain");
      if (!vue) return base;
      return inEnglish() ? `${base}, view ${vue}` : `${base}, vue ${vue}`;
    });
    text = text.replace(/(?<!sur )(?<!on )Geneanet\b/g, inEnglish() ? "an online tree" : "un arbre en ligne");
    geneanetHold.forEach((m, i) => {
      text = text.replace(`\0GN${i}\0`, m);
    });
    text = text
      .replace(/\bthe tree of the tree of\b/g, "the tree of")
      .replace(/\bThe tree of the tree of\b/g, "The tree of");
    text = text.replace(/Pour la collation des registres/g, "Pour lire les registres");
    text = text.replace(/lien exact avec Hyacinthe \/ Marie-Hyacinthe non colligé/g, "le lien exact avec Hyacinthe ou Marie-Hyacinthe n’est pas encore établi par un acte");
    text = text.replace(/acte collationné/g, "acte relu");
    text = text.replace(/non colligé/g, "n’est pas encore établi par un acte");
    text = text.replace(/captures d’arbres colligés/g, "pages d’arbres en ligne");
    text = text.replace(/arbres colligés/g, "arbres en ligne");
    text = text.replace(/colligé/g, "rapproché de l’acte");
    text = text.replace(/collation/g, "lecture");
    text = text.replace(/numéro de Sosa/g, "numéro d’arbre");
    text = text.replace(/supersédé l’arbre de Faust/g, "lecture plus ancienne");
    text = text.replace(/lecture l’arbre de Faust - non dessiné comme père/g, "l’arbre de Faust, qui ne le montre pas comme père");
    text = text.replace(/lecture l’arbre de Faust, fils d’Alexis/g, "l’arbre de Faust en fait le fils d’Alexis");
    text = text.replace(/à croiser avec /g, "à rapprocher de ");
    text = text.replace(/à croiser /g, "à comparer avec ");
    text = text.replace(/Il faut privilégier les registres de mairie et le registre complémentaire/g, "Le mariage se lit dans les registres de la mairie, et dans la copie qui en a été faite");
    text = text.replace(/Il faut les distinguer sur l’acte/g, "L’acte les distingue : le prénom seul ne suffit pas");
    text = text.replace(/Il faut le démêler d’Augustin, le cultivateur, mort en 1844/g, "On le distingue d’Augustin, le cultivateur, mort en 1844");
    text = text.replace(/Il faut croiser les registres et les notaires d’Aranc au XVIIe siècle, pour une fusion éventuelle/g, "Les registres et les notaires d’Aranc au XVIIe siècle peuvent encore le rapprocher de la ligne, ou le laisser à part");
    text = text.replace(/un arbre en ligne et l’arbre de Dubreuil/g, "un arbre en ligne et celui de Dubreuil");
    if (inEnglish()) {
      text = text.replace(/°\s*(\d{1,2} \S+ \d{4})/g, "born $1");
      text = text.replace(/\((\d{4})\s+([A-Za-zÀ-ÿ'’.\- ]+)\)/g, "(born $1, $2)");
      text = text.replace(/°\s*((?:1\d{3}|20\d{2}))\s+([A-Za-zÀ-ÿ'’.\-]+)/g, "born $1, $2");
      text = text.replace(/°\s*((?:1\d{3}|20\d{2}))/g, "born $1");
      text = text.replace(/†\s*(\d{4})/g, "died $1");
    } else {
      text = text.replace(/°\s*(\d{1,2} \S+ \d{4})/g, "né le $1");
      text = text.replace(/°\s*((?:1\d{3}|20\d{2}))/g, "né en $1");
      text = text.replace(/†\s*(\d{4})/g, "mort en $1");
    }
    text = text.replace(/family\.json,?\s*champ birth/gi, "la fiche, à la date de naissance");
    text = text.replace(/champ birth vide/gi, "la date de naissance n’est pas remplie");
    text = text.replace(/champ birth/gi, "la date de naissance");
    text = text.replace(/Le champ death/g, "La date de décès");
    text = text.replace(/Le champ suit/g, "La fiche suit");
    text = text.replace(/parents\[\]/g, "les parents indiqués");
    text = text.replace(/children\[\]/g, "la liste des enfants");
    text = text.replace(/family\.json/gi, "la fiche");
    text = text.replace(/recherche\.html/g, "l’archive");
    text = text.replace(/\bfiche claude-agathe-pere\b/g, "la fiche de Claude, père d’Agathe");
    text = text.replace(/\baimemarchal\b/gi, "un arbre en ligne");
    text = text.replace(/personnes du graphe/g, "personnes de l’arbre");
    text = text.replace(/affiché tel quel/g, "c’est la date de l’acte");
    text = text.replace(/Équivalence ([^.=]+) = conversion, pas un acte/g, "Le $1 est la conversion de cette date, et non une seconde date d’acte");
    text = text.replace(/n['’]est pas intercalé(?:e|s)?/g, "reste à part, faute de date de naissance");
    text = text.replace(/ne sont pas intercalées/g, "restent à part, faute de date de naissance");
    text = text.replace(/[Cc]hez l’arbre de /g, (m) => (m[0] === "C" ? "Dans l’arbre de " : "dans l’arbre de "));
    text = text.replace(/le lien les parents indiqués/g, "le lien indiqué par les parents");
    text = text.replace(/lecture du BMS 1789/g, "lecture des registres paroissiaux de 1789");
    text = text.replace(/,?\s*privilégié dans la fiche\s*-?\s*acte/g, "");
    text = text.replace(/,?\s*privilégié\b/g, "");
    text = text.replace(/,?\s*en regard\b/g, "");
    text = text.replace(/,?\s*non substitué[^.]*/g, "");
    text = text.replace(/,?\s*non retenu\b[^.]*/g, "");
    text = text.replace(/\bretenu sur la fiche\b/g, "");
    text = text.replace(/C’est le lien retenu pour le dessin\.?/g, "");
    text = text.replace(/l’arbre de Lucile et l’arbre de Dubreuil, si/g, "L’arbre de Lucile et celui de Dubreuil le rattachent");
    text = text.replace(/l’arbre de Faust ne rattache pas Joseph à Claude ; L’arbre de Lucile/g, "L’arbre de Faust ne rattache pas Joseph à Claude. L’arbre de Lucile");
    text = text.replace(/pas une naissance/g, "c’est l’année du mariage");
    text = text.replace(/ne pas lire 1725 comme une année de naissance/g, "1725 date le mariage. La naissance n’est pas connue");
    text = text.replace(/cité, non vu/g, "on le cite. L’acte n’a pas été revu");
    text = text.replace(/suite AD Vieu/g, "registres de Vieu");
    text = text.replace(/fiche abrégée/g, "les arbres de la famille");
    text = text.replace(/fiche, fourchette conservée/g, "les arbres de Lucile et de Faust");
    text = text.replace(/fourchette conservée/g, "les deux années");
    text = text.replace(/\bBMS\b/g, "registres paroissiaux");
    text = text.replace(/arrêt \/ Malte(?: 1560)?/g, "l’arrêt et la preuve de Malte, 1560");
    text = text.replace(/\bAD Ain\b,?/g, "Archives de l’Ain,");
    text = text.replace(/\bAD Rhône\b/g, "Archives du Rhône");
    text = text.replace(/\bWP\b/g, inEnglish() ? "Wikipedia" : "Wikipédia");
    text = text.replace(/Wikipedia FR - /g, inEnglish() ? "French Wikipedia, " : "Wikipédia, ");
    text = text.replace(/Archive locale - \S+/g, inEnglish() ? "the copy kept with the site" : "la copie conservée avec le site");
    text = text.replace(/^Mariage ([A-Za-zÀ-ÿ'’.\- ]+?) (\d{1,2} \S+ \d{4})$/, (_, place, when) =>
      inEnglish() ? `Marriage at ${place}, ${when}` : `Mariage à ${place}, le ${when}`
    );
    text = text.replace(/notice \(l’arbre de ([^)]+)\)/g, inEnglish() ? "after the tree of $1" : "d’après l’arbre de $1");
    text = text.replace(/l’arbre de ([A-Za-zéèêàùûôîï]+) \(notice\)/g, inEnglish() ? "the tree of $1" : "l’arbre de $1");
    text = text.replace(/l’arbre de l’arbre de /g, inEnglish() ? "the tree of " : "l’arbre de ");
    text = text.replace(/(^|[.!?…]\s+)(l’arbre de |un arbre en ligne|une fiche )/g, (_, lead, phrase) => {
      return lead + phrase.charAt(0).toUpperCase() + phrase.slice(1);
    });
    if (inEnglish()) {
      text = text
        .replace(/\bWikipédia\b/g, "Wikipedia")
        .replace(/\bUn arbre en ligne\b/g, "An online tree")
        .replace(/\bun arbre en ligne\b/g, "an online tree")
        .replace(/\bL’arbre de /g, "The tree of ")
        .replace(/\bl’arbre de /g, "the tree of ")
        .replace(/, sur Geneanet\b/g, ", on Geneanet")
        .replace(/\bsur Geneanet\b/g, "on Geneanet")
        .replace(/\bRequête Belley\b/g, "Belley petition")
        .replace(/\bRequête de Belley\b/g, "Belley petition")
        .replace(/\bNoticia, fiche Pingon\b/g, "Noticia, Pingon entry")
        .replace(/\bfiche Pingon\b/g, "Pingon entry")
        .replace(/\bMémoire 27-23\b/g, "Memoir 27-23")
        .replace(/\bArrêt Turin\b/g, "Ruling of Turin")
        .replace(/\bArrêt de Turin\b/g, "Ruling of Turin")
        .replace(/\bArrêt de 1779\b/g, "Ruling of 1779")
        .replace(/\bArrêt 1779\b/g, "Ruling of 1779")
        .replace(/\bl’arrêt de Turin\b/g, "the ruling of Turin")
        .replace(/\bl’arrêt de 1779\b/g, "the ruling of 1779")
        .replace(/\bl’arrêt of\b/g, "the ruling of")
        .replace(/\barrêt of\b/g, "ruling of")
        .replace(/\barrêt de\b/g, "ruling of")
        .replace(/\bMonographie maison\b/g, "House monograph")
        .replace(/\bCadette de Dôle\b/g, "Cadet line of Dôle")
        .replace(/\bcadette de Dôle\b/g, "cadet line of Dôle")
        .replace(/\bChapitres · /g, "Chapters · ")
        .replace(/\bChapitres — /g, "Chapters — ")
        .replace(/\bpièce 27-/g, "piece 27-")
        .replace(/\bpreuve Malte\b/g, "Malta proof")
        .replace(/\bserment du\b/g, "oath of")
        .replace(/\bBarreau de Paris\b/g, "Paris Bar")
        .replace(/\bextrait de l’inventaire\b/g, "inventory extract")
        .replace(/\bfamille Bégon\b/g, "Bégon family")
        .replace(/\bFamille de Malyvert\b/g, "Malyvert family")
        .replace(/\bconvoi d’Alexis\b/g, "Alexis’s funeral procession")
        .replace(/\bné en (\d{4})\b/gi, "born $1")
        .replace(/\bcarte parchemin\b/g, "parchment chart")
        .replace(/\bentry vue (\d+)\b/g, "entry, view $1")
        .replace(/\bvue (\d+) sur\b/g, "view $1 of")
        .replace(/\btestament d’/g, "will of ")
        .replace(/\btestament de\b/g, "will of")
        .replace(/\ble registre paroissial d’/g, "the parish register of ")
        .replace(/\bRegistre paroissial d’/g, "Parish register of ")
        .replace(/\bregistre paroissial d’/g, "parish register of ")
        .replace(/\baux Archives de l’Ain\b/g, "Archives de l’Ain")
        .replace(/\ble registre paroissial\b/g, "the parish register")
        .replace(/\ble parish register\b/g, "the parish register")
        .replace(/\b(\d+) enfants\b/g, "$1 children")
        .replace(/\bJacquet inventaire Aranc\b/g, "Jacquet Aranc inventory")
        .replace(/\binventaire Aranc\b/g, "Aranc inventory")
        .replace(/\bJacquet inventaire\b/g, "Jacquet inventory")
        .replace(/\bSource :/g, "Source:")
        .replace(/1725 = mariage 18 June 1725 à Vieu-d’Izenave/g, "1725 is the marriage of 18 June 1725 at Vieu-d’Izenave");
    }
    return window.PingonI18n ? PingonI18n.tr(text) : text;
  }

  function speakEvent(label, date, place) {
    const when = whenPhrase(date);
    const en = inEnglish();
    const placeShown =
      place && en && window.PingonI18n ? PingonI18n.tr(place) || place : place;
    const where = placeShown ? (en ? `, at ${placeShown}` : `, à ${placeShown}`) : "";
    const known = en
      ? {
          lettres: when ? `Letters, ${when}${where}` : `Letters${where}`,
          "fils Louis & Peyret": when ? `Louis and Peyret, his sons, ${when}` : "Louis and Peyret, his sons",
          "mariage Oraison": when ? `Marriage to Catherine d’Oraison, ${when}` : "Marriage to Catherine d’Oraison",
          "citoyen d’Aix": when ? `Citizen of Aix, ${when}${where}` : `Citizen of Aix${where}`,
          "cité au testament": when ? `Named in the will, ${when}${where}` : `Named in the will${where}`,
          "obsèques Grenaud": when ? `Present at Grenaud’s funeral, ${when}${where}` : "Present at Grenaud’s funeral",
          "présent au convoi d'Alexis": when ? `Present at Alexis’s funeral procession, ${when}` : "Present at Alexis’s funeral procession",
          "juge de paix (candidat)": when
            ? `Candidate for the office of justice of the peace, ${when}${where}`
            : "Candidate for the office of justice of the peace",
          "Feuillets, statuts": when ? `Statutes of the Feuillets, ${when}` : "Statutes of the Feuillets",
          "commandeur Feuillets": when ? `Commander of the Feuillets, ${when}` : "Commander of the Feuillets",
          "particule De Pingon": when ? `The particle “de”, ${when}` : "The particle “de”",
          "Sindon evangelica": when ? `The treatise on the Holy Shroud, ${when}${where}` : "The treatise on the Holy Shroud",
          "achat Cusy": when ? `Purchase of Cusy, ${when}${where}` : "Purchase of Cusy",
          "fief Cusy": when ? `Fief of Cusy, ${when}${where}` : "Fief of Cusy",
          "donation reçue": when ? `Gift received, ${when}${where}` : "Gift received",
          "recteur de la chapelle": when ? `Rector of the chapel, ${when}` : "Rector of the chapel",
          "chevalier de Malte": when ? `Knight of Malta, ${when}` : "Knight of Malta",
          naissance: when ? `Birth, ${when}${where}` : "Birth",
          décès: when ? `Death, ${when}${where}` : "Death",
          testament: when ? `Will, ${when}${where}` : "Will",
          donation: when ? `Gift, ${when}${where}` : "Gift",
          offrande: when ? `Offering, ${when}${where}` : "Offering",
          maire: when ? `Mayor, ${when}${where}` : `Mayor${where}`,
        }
      : {
      lettres: when ? `Des lettres, ${when}${where}` : `Des lettres${where}`,
      "fils Louis & Peyret": when ? `Louis et Peyret, ses fils, ${when}` : "Louis et Peyret, ses fils",
      "mariage Oraison": when ? `Mariage avec Catherine d’Oraison, ${when}` : "Mariage avec Catherine d’Oraison",
      "citoyen d’Aix": when ? `Citoyen d’Aix, ${when}${where}` : `Citoyen d’Aix${where}`,
      "cité au testament": when ? `Nommé dans le testament, ${when}${where}` : `Nommé dans le testament${where}`,
      "obsèques Grenaud": when ? `Présent aux obsèques de Grenaud, ${when}${where}` : "Présent aux obsèques de Grenaud",
      "présent au convoi d'Alexis": when ? `Présent au convoi d’Alexis, ${when}` : "Présent au convoi d’Alexis",
      "juge de paix (candidat)": when
        ? `Candidat à la charge de juge de paix, ${when}${where}`
        : "Candidat à la charge de juge de paix",
      "Feuillets, statuts": when ? `Statuts des Feuillets, ${when}` : "Statuts des Feuillets",
      "commandeur Feuillets": when ? `Commandeur des Feuillets, ${when}` : "Commandeur des Feuillets",
      "particule De Pingon": when ? `La particule « de », ${when}` : "La particule « de »",
      "Sindon evangelica": when ? `Le traité sur le saint suaire, ${when}${where}` : "Le traité sur le saint suaire",
      "achat Cusy": when ? `Achat de Cusy, ${when}${where}` : "Achat de Cusy",
      "fief Cusy": when ? `Fief de Cusy, ${when}${where}` : "Fief de Cusy",
      "donation reçue": when ? `Donation reçue, ${when}${where}` : "Donation reçue",
      "recteur de la chapelle": when ? `Recteur de la chapelle, ${when}` : "Recteur de la chapelle",
      "chevalier de Malte": when ? `Chevalier de Malte, ${when}` : "Chevalier de Malte",
      naissance: when ? `Naissance, ${when}${where}` : "Naissance",
      décès: when ? `Décès, ${when}${where}` : "Décès",
      testament: when ? `Testament, ${when}${where}` : "Testament",
      donation: when ? `Donation, ${when}${where}` : "Donation",
      offrande: when ? `Offrande, ${when}${where}` : "Offrande",
      maire: when ? `Maire, ${when}${where}` : `Maire${where}`,
    };
    if (known[label]) return known[label];
    const nice = String(label || "").replace(/ & /g, en ? " and " : " et ");
    const cap = nice ? nice.charAt(0).toUpperCase() + nice.slice(1) : "";
    const phrase = !when ? `${cap}${place ? where : ""}` : `${cap}, ${when}${where}`;
    return window.PingonI18n ? PingonI18n.tr(phrase) : phrase;
  }

  /** Clé de tri. prec: day | month | year | range | approx | bound | republic. */
  function birthKey(raw) {
    if (raw == null) return null;
    const s = String(raw).trim();
    if (!s) return null;
    if (/an\s+III/i.test(s) && /prairial/i.test(s)) {
      return { y: 1795, m: 5, d: 20, prec: "republic" };
    }
    let m = s.match(/^(\d{4})-(\d{2})-(\d{2})$/);
    if (m) return { y: +m[1], m: +m[2], d: +m[3], prec: "day" };
    m = s.match(/^(\d{4})-(\d{2})$/);
    if (m) return { y: +m[1], m: +m[2], d: 0, prec: "month" };
    m = s.match(/^(\d{4})$/);
    if (m) return { y: +m[1], m: 0, d: 0, prec: "year" };
    m = s.match(/^(\d{4})\s*\/\s*(\d{4})$/);
    if (m) return { y: +m[1], y2: +m[2], m: 0, d: 0, prec: "range" };
    if (/\bavant\b|\baprès\b|\bapres\b/i.test(s)) {
      const y = s.match(/(\d{4})/);
      if (y) return { y: +y[1], m: 0, d: 0, prec: "bound" };
    }
    if (/^vers\b|\benviron\b|°~/i.test(s) || /(^|[^0-9])~\s*\d{4}/.test(s)) {
      const y = s.match(/(\d{4})/);
      if (y) return { y: +y[1], m: 0, d: 0, prec: "approx" };
    }
    m = s.match(/(\d{1,2})\s+(XII|XI|X|IX|VIII|VII|VI|V|IV|III|II|I)\s+(\d{4})/i);
    if (m) {
      return { y: +m[3], m: ROMAN[m[2].toUpperCase()], d: +m[1], prec: "day" };
    }
    m = s.match(/(\d{4})/);
    if (m) return { y: +m[1], m: 0, d: 0, prec: "year" };
    return null;
  }

  function yearFlag(person, marriages) {
    /* omitCardBirth: keep birth in data / ordering, but do not show it on the card flag. */
    const k = person.omitCardBirth ? null : birthKey(person.birth);
    if (k && k.prec === "republic") return "an III";
    if (k && k.prec === "range") return `${k.y}/${String(k.y2).slice(2)}`;
    if (k && k.prec === "approx") return inEnglish() ? `c. ${k.y}` : `v. ${k.y}`;
    if (k && k.prec !== "bound") return String(k.y);
    const mk = (marriages || []).map((item) => birthKey(item.date)).find(Boolean);
    if (mk && mk.prec !== "bound") return `× ${mk.y}`;
    const dk = birthKey(person.death);
    if (dk) return `† ${dk.y}`;
    if (person.dateDisplay) return glossFlag(person.dateDisplay);
    return "";
  }

  /** Card flag text. French stays in the data; English comes from tr() / locales. */
  function glossFlag(s) {
    if (!s) return "";
    return String(s);
  }

  /**
   * @param {{p: any, i: number}[]} entries  i = ordre de la fiche parent
   * Les sans naissance restent après les datés, non intercalés.
   * Même mois sans jour commun : on garde l'ordre de la fiche et on signale.
   */
  function orderSiblings(entries) {
    const dated = [];
    const undated = [];
    entries.forEach((entry) => {
      const k = birthKey(entry.p.birth);
      if (!k || k.prec === "bound") undated.push({ ...entry, k: null });
      else dated.push({ ...entry, k });
    });
    dated.sort((a, b) => a.k.y - b.k.y || a.k.m - b.k.m || a.k.d - b.k.d || a.i - b.i);

    const open = new Set();
    const groups = new Map();
    dated.forEach((entry) => {
      if (!entry.k.m) return;
      const key = `${entry.k.y}-${entry.k.m}`;
      if (!groups.has(key)) groups.set(key, []);
      groups.get(key).push(entry);
    });
    groups.forEach((group) => {
      const days = new Set(group.map((entry) => entry.k.prec));
      const incomplete = group.some((entry) => entry.k.prec !== "day");
      if (group.length > 1 && incomplete && (days.size > 1 || group.every((entry) => entry.k.prec !== "day"))) {
        group.sort((a, b) => a.i - b.i);
        group.forEach((entry) => open.add(entry.p.id));
      }
    });

    const datedIds = new Map(dated.map((entry, index) => [entry.p.id, index]));
    const resorted = dated.slice().sort((a, b) => {
      if (open.has(a.p.id) && open.has(b.p.id) && a.k.y === b.k.y && a.k.m === b.k.m) {
        return a.i - b.i;
      }
      return datedIds.get(a.p.id) - datedIds.get(b.p.id);
    });

    return {
      people: [...resorted.map((entry) => entry.p), ...undated.map((entry) => entry.p)],
      undated: new Set(undated.map((entry) => entry.p.id)),
      open,
    };
  }

  return { formatDate, whenPhrase, speakSource, speakEvent, birthKey, yearFlag, glossFlag, orderSiblings, ROMAN };
});

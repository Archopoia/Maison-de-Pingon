#!/usr/bin/env python3
"""Écrit les lignes de texte des films (assets/films/NOM.fr.vtt et NOM.en.vtt).

Chaque ligne : début, fin, français, anglais. Les temps suivent les scènes de crayon/films.py.
Une ligne ne dit que ce que porte la source ; voir pieces/sources/films-crayon-2026-12-30.md.
"""
import pathlib
OUT = pathlib.Path(__file__).resolve().parents[2] / "assets/films"
L = {
 "artaude": [(2, 7.2, "Artaude prend du pain à la table familiale.", "Artaude takes bread from the family table."),
  (7.6, 14, "Elle le porte aux pauvres.", "She carries it to the poor."),
  (14.4, 20.8, "Elle leur donne ce qu’elle a retiré de sa table.", "She gives them what she took from her own table."),
  (21.2, 26.4, "Son époux la surprend.", "Her husband catches her."),
  (26.8, 29.2, "Le pain est caché dans son tablier.", "The bread is hidden in her apron."),
  (29.6, 34.6, "Il devient œillets, roses et violettes.", "It turns to carnations, roses and violets.")],
 "abeilles": [(.8, 7, "Claude-Eugène, baron de Cusy, écrit des vers.", "Claude-Eugène, baron of Cusy, writes verses."),
  (7.8, 14, "Il y prend le nom de chevalier des Abeilles.", "In them he calls himself the Knight of the Bees."),
  (15, 21.4, "Le mémoire de la maison le dit à Saint-Jean-de-Luz, pour le contrat de mariage de Louis XIV.", "The family memoir places him at Saint-Jean-de-Luz, for the marriage contract of Louis XIV."),
  (22.4, 28.6, "Et ses abeilles volent vers Cusy.", "And his bees fly home to Cusy.")],
 "foire": [(.8, 6.6, "25 juin 1651, jour de foire à Cusy.", "25 June 1651, fair day at Cusy."),
  (7.6, 14, "L’avocat Charvet est bâtonné devant tout le monde.", "The lawyer Charvet is beaten with a stick, in front of everyone."),
  (15, 21, "L’affaire ne s’arrête pas là.", "The matter does not end there."),
  (22, 28.4, "Elle va jusqu’au Sénat de Savoie.", "It goes all the way to the Senate of Savoy.")],
 "rousseau": [(.8, 7, "Chambéry, 1738. François-Marie-Hyacinthe de Pingon prend des leçons auprès de Jean-Jacques Rousseau.", "Chambéry, 1738. François-Marie-Hyacinthe de Pingon takes lessons from Jean-Jacques Rousseau."),
  (7.8, 13.6, "Le livre s’ouvre sur la mer.", "The book opens onto the sea."),
  (14.4, 21.4, "L’élève devient capitaine de galères de l’ordre de Malte,", "The pupil becomes a galley captain of the Order of Malta,"),
  (22.4, 28.4, "puis commandeur des Feuillets.", "and later commander of Les Feuillets.")],
 "voltaire": [(.8, 6.2, "Ferney, 22 mars 1761. Voltaire écrit à son voisin, Hyacinthe de Pingon.", "Ferney, 22 March 1761. Voltaire writes to his neighbour, Hyacinthe de Pingon."),
  (6.9, 11.9, "Il veut lui acheter à vie la terre de Feuillasse.", "He wants to buy the estate of Feuillasse from him, for life."),
  (12.7, 21.8, "La lettre s’en va.", "The letter is on its way."),
  (22.9, 28.6, "Le comte répond le 28 mars.", "The count replies on 28 March.")],
 "philibert": [(.8, 6.8, "Labalme, 23 avril 1560. Emmanuel-Philibert épouse Philiberte du Breul.", "Labalme, 23 April 1560. Emmanuel-Philibert marries Philiberte du Breul."),
  (7.8, 14.2, "Puis il écrit.", "Then he writes."),
  (15.2, 22.2, "L’histoire de Turin.", "The history of Turin."),
  (23.2, 28.8, "Et celle de sa maison, qu’il fait commencer à Aix en 1225.", "And that of his own house, which he begins at Aix in 1225.")],
 "duel": [(.8, 6.4, "Septembre 1598, entre Gières et Grenoble.", "September 1598, between Gières and Grenoble."),
  (7.4, 13.2, "Dom Philippin de Savoie se bat contre Créquy.", "Dom Philippin of Savoy fights Créquy."),
  (14.2, 18.2, "Son second est Charles-Emmanuel de Pingon.", "His second is Charles-Emmanuel de Pingon.")],
 "plume": [(.8, 6.8, "Aranc, 26 janvier 1635. Benoît de Pingon reçoit trois terres « par le bail d’une plume ».", "Aranc, 26 January 1635. Benoît de Pingon takes possession of three plots “by the handing over of a feather”."),
  (8, 19.6, "Les saisons passent sur le village.", "The seasons pass over the village."),
  (20.6, 27.4, "En 1767, l’abbé de Pingon lègue une maison pour le maître d’école.", "In 1767, the abbé de Pingon leaves a house for the schoolmaster.")],
 "pyroscaphe": [(.8, 6.8, "Écully, 10 mai 1783. Françoise-Magdeleine de Pingon épouse Claude-François de Jouffroy d’Abbans.", "Écully, 10 May 1783. Françoise-Magdeleine de Pingon marries Claude-François de Jouffroy d’Abbans."),
  (7.8, 14, "Il fait construire un bateau mû par la vapeur.", "He is having a boat built, driven by steam."),
  (15, 22.2, "Lyon, 15 juillet. Le Pyroscaphe remonte la Saône devant la foule.", "Lyon, 15 July. The Pyroscaphe travels up the Saône before the crowd.")],
 "communion": [(.8, 7.2, "Écully, 1799. On vient en secret.", "Écully, 1799. They come in secret."),
  (8, 14.2, "Françoise-Magdeleine de Pingon ouvre sa maison.", "Françoise-Magdeleine de Pingon opens her house."),
  (15.2, 21.6, "Le jeune Jean-Marie Vianney y fait sa première communion.", "There the young Jean-Marie Vianney makes his first communion."),
  (22.8, 29, "Il sera le curé d’Ars.", "He will be the Curé d’Ars.")],
 "aranc": [(.8, 7, "Aranc, 22 juin 1789. Augustin de Pingon épouse sa cousine Agathe.", "Aranc, 22 June 1789. Augustin de Pingon marries his cousin Agathe."),
  (8, 14, "Le curé écrit « de pingon » au registre, et les époux signent.", "The priest writes “de pingon” in the register, and the couple sign.")],
 "grues": [(.8, 7, "À Annecy, Pierre-Joseph dessine une grue plus légère, au bras triangulé.", "At Annecy, Pierre-Joseph draws a lighter crane with a triangulated jib."),
  (8, 14.6, "Elle monte sur les chantiers.", "It rises over the building sites."),
  (15.6, 21.8, "Les grues Pingon gagnent le Brésil,", "Pingon cranes reach Brazil,"),
  (22.8, 29, "et la foire de Moscou en 1964.", "and the Moscow fair in 1964.")],
}
t = lambda s: f"00:{int(s//60):02d}:{s%60:06.3f}"
if __name__ == "__main__":
    for k, rows in L.items():
        for i, g in ((2, "fr"), (3, "en")):
            (OUT / f"{k}.{g}.vtt").write_text("WEBVTT\n\n" + "\n".join(f"{t(r[0])} --> {t(r[1])}\n{r[i]}\n" for r in rows))

#!/usr/bin/env python3
"""Build data/places.json from family.json and the name-tree notices.

One pin per card. The chosen place comes from the card's `place` string when
that string names a mappable lieu; otherwise from occupation, summary, tags
or sources. A family seat is used only when the card itself implies it.
"""
from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FAMILY = ROOT / "data" / "family.json"
NOTICES = ROOT / "pieces" / "name-tree" / "notices.json"
OUT = ROOT / "data" / "places.json"

# Canonical gazetteer. precision: commune | region | country
G = {}


def add(key, lat, lon, precision, label, label_en=None, aliases=None):
    G[key] = {
        "lat": lat,
        "lon": lon,
        "precision": precision,
        "label": label,
        "labelEn": label_en or label,
        "aliases": aliases or [],
    }


# --- communes and named seats ---
add("aix", 43.5297, 5.4474, "commune", "Aix-en-Provence", aliases=["Aix", "Aix-en-Provence", "Aix / Provence", "Aix / Barcelone", "Arles / Aix", "Provence (Mayol, Aix)", "Savoie / Aix", "Pigonnet"])
add("pigonnet", 43.5165, 5.4680, "commune", "Le Pigonnet, Aix-en-Provence", "Le Pigonnet, Aix-en-Provence", ["Pigonnet", "Le Pigonnet"])
add("aranc", 45.9314, 5.5186, "commune", "Aranc", aliases=["Aranc", "Haranc (Aranc)", "Aranc (chapelle Saint-Michel)", "Aranc (Corcelles)", "Aranc / Corcelles", "Aranc / Boyeux-Saint-Jérôme", "Aranc / Rougemont", "Lagnieu / Aranc", "Nivollet-Montgriffon / Aranc", "Pingon (Aranc)"])
add("corcelles", 45.9380, 5.5300, "commune", "Corcelles, Aranc", "Corcelles, Aranc", ["Corcelles", "Corcelles / Vieu-d’Izenave"])
add("vieu", 46.0856, 5.5453, "commune", "Vieu-d’Izenave", aliases=["Vieu-d’Izenave", "Vieu"])
add("boyeux", 45.9780, 5.5120, "commune", "Boyeux-Saint-Jérôme", aliases=["Boyeux-Saint-Jérôme"])
add("rougemont", 45.9160, 5.5480, "commune", "Rougemont, près d’Aranc", "Rougemont, near Aranc", ["Rougemont"])
add("salagnat", 45.9280, 5.5250, "commune", "Salagnat, Aranc", "Salagnat, Aranc", ["Salagnat"])
add("nivollet", 45.9600, 5.4800, "commune", "Nivollet-Montgriffon", aliases=["Nivollet-Montgriffon"])
add("lagnieu", 45.9050, 5.3440, "commune", "Lagnieu", aliases=["Lagnieu"])
add("belley", 45.7592, 5.6886, "commune", "Belley", aliases=["Belley", "diocèse de Belley (Cultes)", "Savoie / Belley"])
add("poncin", 46.0850, 5.4070, "commune", "Poncin", aliases=["Poncin", "Poncin / Bugey"])
add("cusy", 45.7680, 6.0270, "commune", "Cusy", aliases=["Cusy", "Cusy (baronnie)", "Prangin (Lochieu) / Cusy"])
add("chambery", 45.5646, 5.9178, "commune", "Chambéry", aliases=["Chambéry", "Chambéry (Sainte-Ursule)", "Chambéry / Genevois", "Chambéry / Nantua / Aiguebelle", "Chambéry / Pingon (La Motte)", "Chambéry (rue de la Grenaterie) → Cusy → Turin"])
add("la-motte", 45.5967, 5.8770, "commune", "Pingon, La Motte-Servolex", "Pingon, La Motte-Servolex", ["Pingon (La Motte)", "La Motte-Servolex (hameau Pingon) / Chambéry", "Pingon (La Motte) / Turin / Chambéry", "Turin / Pingon (La Motte)", "La Motte-Servolex", "Château de Pingon", "Ferme de Pingon"])
add("lochieu", 45.9330, 5.7180, "commune", "Lochieu", aliases=["Lochieu", "Lochieu / Prangin", "Prangin", "Prangin (Lochieu)", "Marthod / Prangin", "Menon / Prangin", "Saint-Agnin / Prangin", "Lochieu (Colombier)"])
add("la-paliere", 45.9300, 5.7250, "commune", "La Palière, Lochieu", "La Palière, Lochieu", ["La Palière"])
add("sallenoves", 45.9960, 6.0230, "commune", "Sallenôves", aliases=["Sallenôves", "Conflans / Sallenôves", "Annecy → Rully / Sallenôves"])
add("nantua", 46.1534, 5.6060, "commune", "Nantua", aliases=["Nantua"])
add("annecy", 45.8992, 6.1294, "commune", "Annecy", aliases=["Annecy", "Annecy → Londres", "Neyron / Lyon / Annecy"])
add("veyrier", 45.8820, 6.1780, "commune", "Veyrier-du-Lac", aliases=["Veyrier-du-Lac", "Lyon → Veyrier-du-Lac"])
add("sevrier", 45.8650, 6.1400, "commune", "Sevrier", aliases=["Sevrier", "Sevrier / Haute-Savoie"])
add("lyon", 45.7640, 4.8357, "commune", "Lyon", aliases=["Lyon", "Saint-Paul de Lyon", "Lyon → Savoie", "Lyon → Veyrier-du-Lac", "Paris / Lyon", "Lyon (canonicat)"])
add("neyron", 45.8160, 4.9280, "commune", "Neyron", aliases=["Neyron", "Aranc → Neyron (Rhône)"])
add("ecully", 45.7746, 4.7775, "commune", "Écully", aliases=["Écully", "Dôle / Écully"])
add("paris", 48.8566, 2.3522, "commune", "Paris", aliases=["Paris", "Paris / Toulouse / Septimanie", "Roches-sur-Rognon / Écully / Paris"])
add("dole", 47.0920, 5.4900, "commune", "Dôle", aliases=["Dôle", "Dole / Menotey"])
add("etrepigney", 47.1570, 5.6780, "commune", "Étrepigney", aliases=["Étrepigney", "Étrepigney (Jura)", "Étrepigney (Jura, arr. Dole)", "Étrepigney / Franche-Comté"])
add("falletans", 47.1230, 5.4450, "commune", "Falletans", aliases=["Falletans (Jura)", "Falletans", "Falletans / Étrepigney"])
add("metz", 49.1193, 6.1757, "commune", "Metz", aliases=["Metz", "Metz / Versailles", "Metz / Paris"])
add("versailles", 48.8049, 2.1204, "commune", "Versailles", aliases=["Versailles"])
add("port-marly", 48.8900, 2.1100, "commune", "Le Port-Marly", "Le Port-Marly", ["Le Port-Marly", "Dôle / Écully / Le Port-Marly"])
add("menotey", 47.1550, 5.5120, "commune", "Menotey", aliases=["Menotey"])
add("feillens", 46.3340, 4.8910, "commune", "Feillens", aliases=["Feillens / Bresse"])
add("aiguebelle", 45.5440, 6.3070, "commune", "Aiguebelle", aliases=["Aiguebelle"])
add("marthod", 45.7260, 6.4050, "commune", "Marthod", aliases=["Marthod", "Marthod / Savoie"])
add("conflans", 45.6750, 6.3920, "commune", "Conflans", aliases=["Conflans"])
add("moutiers", 45.4856, 6.5311, "commune", "Moûtiers", aliases=["Moûtiers"])
add("culoz", 45.8490, 5.7800, "commune", "Culoz", aliases=["Culoz"])
add("premeyzel", 45.7480, 5.6580, "commune", "Premeyzel", aliases=["Premeyzel"])
add("bonvillaret", 45.5750, 6.2750, "commune", "Bonvillaret", aliases=["Bonvillaret"])
add("montfort", 45.7800, 5.9000, "region", "Montfort", aliases=["Montfort"])
add("crest", 45.7300, 6.0500, "region", "Le Crest", aliases=["Crest"])
add("marlioz", 45.6880, 5.9050, "commune", "Marlioz", aliases=["Marlioz"])
add("feuillan", 45.8000, 5.9500, "region", "Feuillan", aliases=["Feuillan"])
add("saint-ours", 45.6400, 5.8500, "region", "Saint-Ours", aliases=["Saint-Ours"])
add("saint-ange", 45.7000, 5.9800, "region", "Saint-Ange", aliases=["Saint-Ange"])
add("la-cueille", 45.7400, 6.0200, "region", "La Cueille", aliases=["La Cueille"])
add("givors", 45.5906, 4.7686, "commune", "Givors", aliases=["Givors", "Givors / Saint-Cyr"])
add("blaye", 45.1280, -0.6620, "commune", "Saint-Sauveur-de-Blaye", aliases=["Saint-Sauveur-de-Blaye", "Blaye"])
add("feuillets", 46.2050, 5.2250, "region", "Les Feuillets", "Les Feuillets", ["Feuillets / Échelles", "Savoie / Bresse (Feuillets)"])
add("echelles", 45.4360, 5.7550, "commune", "Les Échelles", aliases=["Les Échelles"])
add("feuillasse", 46.2320, 6.0800, "commune", "La Feuillasse", aliases=["Feuillasse", "Feuillasse / Genève"])
add("geneve", 46.2044, 6.1432, "commune", "Genève", "Geneva", ["Genève"])
add("turin", 45.0703, 7.6869, "commune", "Turin", aliases=["Turin", "Naples, Turin", "Turin / Casa del Pingone"])
add("naples", 40.8518, 14.2681, "commune", "Naples", aliases=["Naples", "France / Naples", "Aix → Orange / Naples (tradition)", "Abruzzes, Nocera, Naples", "Naples / Basilicate", "Naples, Cosenza, Oriolo", "Naples, Oriolo", "Naples, Oriolo, Alessandria (Calabre), Caserte", "Naples, Palerme", "Naples, Portici", "Oriolo, Naples", "Oriolo, Naples, Portici", "Oriolo, Naples, Rome, Sessa Aurunca", "Syracuse, Naples", "Provence, puis Naples, Abruzzes, Terre de Bari"])
add("oriolo", 39.9330, 16.4500, "commune", "Oriolo", aliases=["Oriolo", "Oriolo, Caserte"])
add("caserte", 41.0730, 14.3330, "commune", "Caserte", "Caserta", ["Caserte"])
add("palerme", 38.1157, 13.3615, "commune", "Palerme", "Palermo", ["Palerme"])
add("portici", 40.8160, 14.3370, "commune", "Portici", aliases=["Portici", "Palerme, Portici"])
add("capodimonte", 40.8680, 14.2480, "commune", "Capodimonte", aliases=["Capodimonte"])
add("chiaia", 40.8330, 14.2300, "commune", "Chiaia", aliases=["Chiaia"])
add("cosenza", 39.2980, 16.2540, "commune", "Cosenza", aliases=["Cosenza"])
add("salerne", 40.6824, 14.7681, "commune", "Salerne", "Salerno", ["Salerne"])
add("syracuse", 37.0755, 15.2866, "commune", "Syracuse", aliases=["Syracuse"])
add("rome", 41.9028, 12.4964, "commune", "Rome", aliases=["Rome", "Rome / Savoie"])
add("sessa", 41.2360, 13.9300, "commune", "Sessa Aurunca", aliases=["Sessa Aurunca"])
add("monteroduni", 41.5230, 14.1760, "commune", "Monteroduni", aliases=["Monteroduni"])
add("resina", 40.8060, 14.3480, "commune", "Resina", aliases=["Resina, Positano"])
add("positano", 40.6280, 14.4850, "commune", "Positano", aliases=["Positano"])
add("chieri", 45.0110, 7.8210, "commune", "Chieri", aliases=["Chieri (Piémont)", "Chieri"])
add("casasco", 44.8270, 8.9830, "commune", "Casasco", aliases=["Casasco (diocèse d’Asti)", "Casasco (diocèse d’Asti, Piémont)"])
add("biella", 45.5628, 8.0583, "commune", "Biella", aliases=["Biella (Piémont)", "Biella"])
add("novare", 45.4469, 8.6216, "commune", "Novare", "Novara", ["Novare (Piémont)", "Novare"])
add("pinerolo", 45.1350, 7.3770, "commune", "Pinerolo", aliases=["Pinerolo (Piémont)", "Pinerolo / Perosa (Piémont)", "Pinerolo"])
add("perosa", 44.9550, 7.1900, "commune", "Perosa Argentina", aliases=["Perosa"])
add("cuneo", 44.3845, 7.5427, "commune", "Cuneo", aliases=["Cuneo · Avigliana (Piémont)", "Cuneo"])
add("avigliana", 45.0790, 7.3960, "commune", "Avigliana", aliases=["Avigliana"])
add("savone", 44.3075, 8.4811, "commune", "Savone", "Savona", ["Savone (Ligurie)", "Savone"])
add("albissola", 44.3280, 8.5030, "commune", "Albissola Marina", aliases=["Albissola Marina (Ligurie)"])
add("padoue", 45.4064, 11.8768, "commune", "Padoue", "Padua", ["Padoue", "Padoue / Savoie"])
add("castellane", 43.8467, 6.5136, "commune", "Castellane", aliases=["Castellane (Haute-Provence)", "Castellane"])
add("oraison", 43.9170, 5.9180, "commune", "Oraison", aliases=["Oraison (Auraiso)", "Oraison (Auraiso), Haute-Provence", "Oraison / Clumanc", "Sigoyer / Oraison"])
add("clumanc", 44.0420, 6.3850, "commune", "Clumanc", aliases=["Clumanc"])
add("sigoyer", 44.3270, 6.0670, "commune", "Sigoyer", aliases=["Sigoyer"])
add("embrun", 44.5639, 6.4953, "commune", "Embrun", aliases=["Embrun (Dauphiné)", "Embrun"])
add("grenoble", 45.1885, 5.7245, "commune", "Grenoble", aliases=["Grenoble (Dauphiné)", "Grenoble", "Saint-Martin-le-Vinoux (Grenoble, Dauphiné)", "Dauphiné (horizon de Saint-Martin-le-Vinoux)", "Estra Pangueti (v. 1140)"])
add("vaunaveys", 44.7681, 5.0324, "commune", "Vaunaveys-la-Rochette", aliases=["Vaunaveys", "Vaunaveys-la-Rochette", "Les Picons", "Les Picons (Vaunaveys)", "Montgros"])
add("marges", 45.1478, 5.0364, "commune", "Margès", aliases=["Margès", "Marges", "Les Pangons", "Les Pangons (Margès)", "Pangot"])
add("saint-martin-vinoux", 45.2030, 5.7160, "commune", "Saint-Martin-le-Vinoux", aliases=["Saint-Martin-le-Vinoux"])
add("saint-marcellin", 45.1530, 5.3210, "commune", "Saint-Marcellin", aliases=["Saint-Marcellin (Dauphiné)"])
add("valence", 44.9334, 4.8924, "commune", "Valence", aliases=["Valence / Die", "Saint-Félix de Valence (Dauphiné)"])
add("die", 44.7536, 5.3703, "commune", "Die", aliases=["Die"])
add("saint-hugon", 45.4450, 6.1250, "commune", "Chartreuse de Saint-Hugon, Arvillard", "Saint-Hugon charterhouse, Arvillard", ["Chartreuse de Saint-Hugon (Arvillard)"])
add("conques", 44.5990, 2.3970, "commune", "Conques", aliases=["Conques (Rouergue)", "Conques (Rouergue) / Eynesse (Gironde)", "Conques"])
add("la-selve", 44.0900, 2.5480, "commune", "La Selve", aliases=["La Selve (Aveyron)", "Bégon (La Selve, Aveyron)", "Bégon / La Selve (Aveyron)", "Bégon", "Begoin", "Begonin", "Begonh"])
add("begonhes", 44.1750, 2.5310, "commune", "Cassagnes-Bégonhès", aliases=["Bégonhès", "Cassagnes-Bégonhès"])
add("la-reole", 44.5820, -0.0380, "commune", "La Réole", aliases=["La Réole (Gironde)", "La Réole / Duras (Gironde)", "La Réole"])
add("duras", 44.6760, 0.1820, "commune", "Duras", aliases=["Duras"])
add("eynesse", 44.8250, 0.1550, "commune", "Eynesse", aliases=["Eynesse (Gironde)", "Château de Picon, Eynesse (Gironde)", "Eynesse"])
add("montcaret", 44.8580, 0.0670, "commune", "Montcaret", aliases=["Montcaret / Vélines (Dordogne)", "Montcaret"])
add("velines", 44.8550, 0.1100, "commune", "Vélines", aliases=["Vélines"])
add("montravel", 44.8500, 0.0500, "commune", "Montravel", aliases=["Montravel (Dordogne)", "Montravel / Picon (Dordogne)", "Le Canet / Bretenord (Dordogne)", "Le Canet (Port-Sainte-Foy) / Bretenord / Montravel (Dordogne)"])
add("saint-emilion", 44.8936, -0.1553, "commune", "Saint-Émilion", aliases=["Saint-Émilion (Gironde)", "Bazadais / Saint-Émilion", "Bazadais / Saint-Émilion (Gironde)"])
add("pellegrue", 44.7440, 0.0750, "commune", "Pellegrue", aliases=["Pellegrue (Gironde)"])
add("monpazier", 44.6820, 0.8930, "commune", "Monpazier", aliases=["baylie de Monpazier"])
add("bordeaux", 44.8378, -0.5792, "commune", "Bordeaux", aliases=["Bordeaux / Puyguilhem / Clanexer"])
add("montpellier", 43.6108, 3.8767, "commune", "Montpellier", aliases=["Montpellier"])
add("condrieu", 45.4630, 4.7680, "commune", "Condrieu", aliases=["Saint-Romain-en-Gier / Condrieu"])
add("saint-romain-gier", 45.5550, 4.7080, "commune", "Saint-Romain-en-Gier", aliases=["Saint-Romain-en-Gier"])
add("macon", 46.3069, 4.8283, "commune", "Mâcon", aliases=["Mâcon", "Vetus Curte (Mâconnais)"])
add("anzy", 46.3210, 4.0550, "commune", "Anzy-le-Duc", aliases=["Anzy-le-Duc (Bourgogne)"])
add("rully", 46.8750, 4.7430, "commune", "Rully", aliases=["Rully", "Rully (Bourgogne)"])
add("rochefort-doubs", 47.1250, 5.5550, "commune", "Rochefort-sur-Nenon", aliases=["Rochefort-sur-le-Doubs (Franche-Comté / Bourgogne)"])
add("annoire", 46.9620, 5.2750, "commune", "Annoire", aliases=["Annoire"])
add("clermont", 45.7772, 3.0870, "commune", "Clermont", "Clermont-Ferrand", ["Clermont (Auvergne)", "Clermont"])
add("blois", 47.5861, 1.3359, "commune", "Blois", aliases=["Blois / Rochefort / Saintonge"])
add("andrezel", 48.6050, 2.8120, "commune", "Andrezel", aliases=["Andrezel (Brie) / Constantinople"])
add("constantinople", 41.0082, 28.9784, "commune", "Constantinople", "Constantinople", ["Constantinople"])
add("begnins", 46.4410, 6.2470, "commune", "Begnins", aliases=["Begnins (Vaud)", "Begnins", "Sapaudia / Begnins", "Sapaudia / pays de Begnins (Vaud)", "*Binningos", "Binningi", "Bingins", "Binnins", "Bignins"])
add("morges", 46.5110, 6.4980, "commune", "Morges", aliases=["Pays de Vaud / Morges"])
add("vienne", 45.5253, 4.8745, "commune", "Vienne", aliases=["Vienne"])
add("bingen", 49.9668, 7.8950, "commune", "Bingen", aliases=["Bingen", "Pinguia"])
add("andlau", 48.3870, 7.4170, "commune", "Andlau", aliases=["Andlau"])
add("binges", 47.3330, 5.3220, "commune", "Binges", aliases=["Binges", "Binges / Benges"])
add("pionneins", 46.0500, 4.9500, "commune", "Pionneins", aliases=["Pionneins", "Pionneins / château", "*Pinningos", "*Pingos"])
add("montluel", 45.8510, 5.0570, "commune", "Le Pingon, Montluel", "Le Pingon, Montluel", ["Le Pingon (Montluel)"])
add("theize", 45.9370, 4.6170, "commune", "Theizé", aliases=["Theizé", "Adpigo (832)", "Adpigo", "ad Pigo"])
add("oingt", 45.9470, 4.5820, "commune", "La Pigotière, Oingt", "La Pigotière, Oingt", ["La Pigotière", "La Picotière"])
add("villarembert", 45.2500, 6.3200, "commune", "Villarembert", aliases=["Villarembert"])
add("mollard", 45.2400, 6.3000, "commune", "Mollard Pingon, Villarembert", "Mollard Pingon, Villarembert", ["Mollard Pingon"])
add("pinget", 45.5800, 5.9300, "commune", "Pinget, près de Chambéry", "Pinget, near Chambéry", ["Pinget"])
add("saint-rambert", 45.9470, 5.4360, "commune", "Saint-Rambert-en-Bugey", aliases=["Saint-Rambert-en-Bugey"])
add("songieu", 45.9733, 5.7022, "commune", "Songieu", aliases=["Songieu", "Réous", "Réoux", "Réouz", "Réous, Songieu", "Réouz-en-Valromey"])
add("cremieu", 45.7250, 5.2500, "commune", "Crémieu", aliases=["Crémieu"])
add("lisle-abeau", 45.6190, 5.2250, "commune", "L’Isle-d’Abeau", aliases=["L’Isle-d’Abeau"])
add("bastie-cerdon", 46.0670, 5.4580, "commune", "La Bastie-sur-Cerdon", aliases=["La Bastie-sur-Cerdon", "L’Isle / La Bastie-sur-Cerdon", "L’Isle / La Bastie-sur-Cerdon / Savoie"])
add("saint-agnin", 45.5500, 5.2500, "commune", "Saint-Agnin", aliases=["Saint-Agnin"])
add("villard-sallet", 45.5120, 6.1450, "commune", "Villard-Sallet", aliases=["Villard-Sallet"])
add("beny", 46.3200, 5.2800, "commune", "Bény", aliases=["Bény (curé)"])
add("montmelian", 45.5020, 6.0540, "commune", "Montmélian", aliases=["Montmélian"])
add("thorens", 45.9950, 6.2450, "commune", "Thorens-Glières", "Thorens-Glières", ["Thorens", "Thorens-Glières"])
add("rumilly", 45.8660, 5.9450, "commune", "Rumilly", aliases=["Rumilly"])
add("meyrin", 46.2320, 6.0800, "commune", "Meyrin", aliases=["Meyrin"])
add("saint-chef", 45.6270, 5.3650, "commune", "Saint-Chef", aliases=["Saint-Chef"])
add("seyssel", 45.9580, 5.8330, "commune", "Seyssel", aliases=["Seyssel"])
add("santhia", 45.3670, 8.1700, "commune", "Santhià", aliases=["Santhià"])
add("pontcharra", 45.4330, 6.0180, "commune", "Pontcharra", aliases=["Pontcharra"])
add("metz-tessy", 45.9330, 6.1100, "commune", "Metz-Tessy", aliases=["Metz-Tessy", "aux vignes de Metz"])
add("saint-cassin", 45.5300, 5.8900, "commune", "Saint-Cassin", aliases=["Saint-Cassin"])
add("fribourg", 46.8060, 7.1620, "commune", "Fribourg", aliases=["Fribourg"])
add("maconnex", 46.3330, 6.0830, "commune", "Maconnex", aliases=["Maconnex"])
add("gieres", 45.1810, 5.7890, "commune", "Gières", aliases=["Gières"])
add("bourg", 46.2050, 5.2260, "commune", "Bourg-en-Bresse", aliases=["Bourg-en-Bresse", "Brou"])
add("hostel", 45.9000, 5.6200, "commune", "Hostel", aliases=["Hostel / Gruyère"])
add("gruyere", 46.5830, 7.0830, "commune", "Gruyère", aliases=["Gruyère"])
add("curtille", 46.7000, 6.8500, "commune", "Curtilles", aliases=["Curtilles"])
add("lantenay", 46.2200, 5.5500, "commune", "Lantenay", aliases=["Lantenay"])
add("belletruche", 45.9000, 5.7000, "region", "Belletruche", aliases=["Belletruche"])
add("la-tuille", 45.6500, 5.9200, "region", "La Tuille", aliases=["La Tuille / Sales"])
add("sales", 45.8700, 6.0500, "commune", "Sales", aliases=["Sales"])
add("serarches", 45.7000, 5.9500, "region", "Serarches", aliases=["Serarches"])
add("vabres", 43.9460, 2.8380, "commune", "Vabres", aliases=["Vabres (Rouergue)"])
add("vergna", 45.6000, 5.9000, "region", "Vergna", aliases=["Vergna"])
add("reynex", 45.6200, 5.8800, "region", "Reynex", aliases=["Reynex"])
add("monet", 45.9000, 5.6500, "region", "Monet / Macognin", aliases=["Monet / Macognin"])
add("roches-rognon", 48.2970, 5.2680, "commune", "Roches-sur-Rognon", aliases=["Roches-sur-Rognon", "Abbans / Roches-sur-Rognon"])
add("abbans", 47.1200, 5.8800, "commune", "Abbans", aliases=["Abbans"])
add("orange", 44.1380, 4.8080, "commune", "Orange", aliases=["Orange"])
add("arles", 43.6766, 4.6278, "commune", "Arles", aliases=["Arles"])
add("barcelone", 41.3874, 2.1686, "commune", "Barcelone", "Barcelona", ["Barcelone"])
add("londres", 51.5074, -0.1278, "commune", "Londres", "London", ["Londres"])
add("malte", 35.8997, 14.5146, "country", "Malte", "Malta", ["Malte / Levant", "Rhodes / Malte (tradition)"])
add("rhodes", 36.4341, 28.2176, "commune", "Rhodes", aliases=["Rhodes"])
add("saint-maximin", 43.4520, 5.8620, "commune", "Saint-Maximin-la-Sainte-Baume", aliases=["Saint-Maximin-la-Sainte-Baume (Var)"])
add("aspres", 44.5330, 5.7350, "commune", "Aspres-sur-Buëch", aliases=["Aspres (diocèse de Gap) / diocèse de Rodez"])
add("rodez", 44.3506, 2.5750, "commune", "Rodez", aliases=["diocèse de Rodez", "Saint-Amans (diocèse de Saint-Paul-Trois-Châteaux) / Rouergue"])
add("saint-paul-trois-chateaux", 44.3490, 4.7680, "commune", "Saint-Paul-Trois-Châteaux", aliases=["Saint-Paul-Trois-Châteaux"])
add("toulouse", 43.6047, 1.4442, "commune", "Toulouse", aliases=["Toulouse"])
add("wissembourg", 49.0370, 7.9450, "commune", "Wissembourg", aliases=["Weissenburg / Alsace"])
add("bologne", 44.4949, 11.3426, "commune", "Bologne", "Bologna", ["Savoie / Bologne"])
add("suisse", 46.8182, 8.2275, "country", "Suisse", "Switzerland", ["Suisse"])
add("france", 46.6034, 1.8883, "country", "France", aliases=["France"])
add("rasht", 39.0300, 70.3700, "region", "Pingon, Rasht", "Pingon, Rasht", ["Pingon (Rasht)"])

# --- regions and countries ---
add("savoie", 45.5660, 6.2500, "region", "Savoie", "Savoy", ["Savoie", "Aranc → Savoie", "Padoue / Savoie", "Marthod / Savoie", "Savoie / Tarentaise", "Genevois", "Chambéry / Genevois", "Arpingon", "Repingons", "Repingonnes"])
add("provence", 43.7000, 5.5000, "region", "Provence", aliases=["Provence"])
add("bugey", 45.9000, 5.6000, "region", "Bugey", aliases=["Bugey"])
add("bresse", 46.3000, 5.2000, "region", "Bresse", aliases=["Bresse"])
add("dauphine", 45.1880, 5.7240, "region", "Dauphiné", aliases=["Dauphiné"])
add("lyonnais", 45.7640, 4.8357, "region", "Lyonnais", aliases=["Lyonnais (pago Lugdunensi)"])
add("rouergue", 44.3500, 2.5700, "region", "Rouergue", aliases=["Rouergue"])
add("franche-comte", 47.1600, 6.0200, "region", "Franche-Comté", aliases=["Franche-Comté"])
add("champagne", 48.9560, 4.3630, "region", "Champagne", aliases=["Champagne"])
add("vaud", 46.6000, 6.5000, "region", "Pays de Vaud", "Vaud", ["Pays de Vaud"])
add("alsace", 48.3000, 7.5000, "region", "Alsace", aliases=["Alsace"])
add("rhenanie", 50.1100, 7.0000, "region", "Rhénanie", "Rhineland", ["Rhénanie"])
add("souabe", 48.4000, 9.0000, "region", "Alamannie / Souabe", "Alamannia / Swabia", ["Alamannie / Souabe"])
add("francie", 48.8566, 2.3522, "region", "Francie", "Francia", ["Francie mérovingienne", "Cour carolingienne"])
add("sapaudia", 46.2000, 6.1500, "region", "Sapaudia", aliases=["Sapaudia"])
add("dordogne", 45.1840, 0.7210, "region", "Périgord", "Périgord", ["pago Petragorico"])
add("bazadais", 44.4300, -0.2200, "region", "Bazadais", aliases=["Bazadais"])
add("haute-savoie", 46.0000, 6.4000, "region", "Haute-Savoie", aliases=["Haute-Savoie"])
add("tarentaise", 45.4860, 6.5310, "region", "Tarentaise", aliases=["Tarentaise"])
add("piemont", 45.0700, 7.6870, "region", "Piémont", "Piedmont", ["Piémont"])
add("ligurie", 44.4100, 8.9300, "region", "Ligurie", "Liguria", ["Ligurie"])
# Lieux ajoutés le 31 décembre 2026 (registres du pape, Rouergue, Gênes).
add("albi", 43.9289, 2.1464, "commune", "Albi", "Albi", ["Albi (Languedoc)", "Albi"])
add("luxembourg", 49.6117, 6.1319, "commune", "Luxembourg", "Luxembourg", ["Luxembourg"])
add("coblence", 50.3569, 7.589, "commune", "Coblence", "Koblenz", ["Coblence"])
add("millau", 44.0986, 3.0783, "commune", "Millau", "Millau", ["Millau (Rouergue)", "Millau"])
add("genes", 44.4056, 8.9463, "commune", "Gênes", "Genoa", ["Gênes (Ligurie)", "Gênes"])
add("caylus", 44.93, 2.6, "commune", "Caylus, en Carladez", "Caylus, in Carladez", ["Caylus, en Carladez"])
add("montdardier", 43.9269, 3.5908, "commune", "Montdardier", "Montdardier", ["Montdardier, en Cévennes", "Montdardier"])
add("selestat", 48.2594, 7.4542, "commune", "Sélestat", "Sélestat", ["Sélestat (Alsace)", "Sélestat"])
add("calabre", 39.3000, 16.2500, "region", "Calabre", "Calabria", ["Calabre", "Alessandria (Calabre)"])
add("abruzzes", 42.3500, 13.4000, "region", "Abruzzes", "Abruzzo", ["Abruzzes"])
add("basilicate", 40.5000, 16.0800, "region", "Basilicate", "Basilicata", ["Basilicate"])
add("terre-bari", 41.1250, 16.8700, "region", "Terre de Bari", aliases=["Terre de Bari"])
add("septimanie", 43.6100, 3.8800, "region", "Septimanie", "Septimania", ["Septimanie"])
add("saintonge", 45.7450, -0.6330, "region", "Saintonge", aliases=["Saintonge"])
add("levant", 34.0000, 35.0000, "region", "Levant", aliases=["Levant"])
add("nocera", 40.7450, 14.6400, "commune", "Nocera", aliases=["Nocera"])
add("peyrieu", 45.6780, 5.6790, "commune", "Peyrieu, en Bugey", "Peyrieu, in Bugey", ["Peyrieu, en Bugey"])
add("pignone-ligurie", 44.1780, 9.7240, "commune", "Pignone, en Ligurie", "Pignone, in Liguria", ["Pignone (Ligurie)"])

# Explicit resolution of every current family.json place string.
PLACE_RESOLVE = {
    "Abbans / Roches-sur-Rognon": "roches-rognon",
    "Abruzzes, Nocera, Naples": "naples",
    "Aiguebelle": "aiguebelle",
    "Aix": "aix",
    "Aix / Barcelone": "aix",
    "Aix / Provence": "aix",
    "Aix → Orange / Naples (tradition)": "naples",
    "Aix-en-Provence": "aix",
    "Alamannie / Souabe": "souabe",
    "Albissola Marina (Ligurie)": "albissola",
    "Andrezel (Brie) / Constantinople": "andrezel",
    "Annecy": "annecy",
    "Annecy → Londres": "londres",
    "Annecy → Rully / Sallenôves": "sallenoves",
    "Annoire": "annoire",
    "Anzy-le-Duc (Bourgogne)": "anzy",
    "Aranc": "aranc",
    "Aranc (Corcelles)": "corcelles",
    "Aranc (chapelle Saint-Michel)": "aranc",
    "Aranc / Boyeux-Saint-Jérôme": "aranc",
    "Aranc / Corcelles": "aranc",
    "Aranc / Rougemont": "aranc",
    "Aranc → Neyron (Rhône)": "neyron",
    "Aranc → Savoie": "savoie",
    "Arles / Aix": "aix",
    "Aspres (diocèse de Gap) / diocèse de Rodez": "aspres",
    "Bazadais / Saint-Émilion": "saint-emilion",
    "Bazadais / Saint-Émilion (Gironde)": "saint-emilion",
    "Begnins (Vaud)": "begnins",
    "Belletruche": "belletruche",
    "Belley": "belley",
    "Biella (Piémont)": "biella",
    "Blois / Rochefort / Saintonge": "blois",
    "Bordeaux / Puyguilhem / Clanexer": "bordeaux",
    "Bresse": "bresse",
    "Bugey": "bugey",
    "Bégon (La Selve, Aveyron)": "la-selve",
    "Bégon / La Selve (Aveyron)": "la-selve",
    "Bény (curé)": "beny",
    "Capodimonte": "capodimonte",
    "Casasco (diocèse d’Asti)": "casasco",
    "Casasco (diocèse d’Asti, Piémont)": "casasco",
    "Castellane (Haute-Provence)": "castellane",
    "Chambéry": "chambery",
    "Chambéry (Sainte-Ursule)": "chambery",
    "Chambéry (rue de la Grenaterie) → Cusy → Turin": "turin",
    "Chambéry / Genevois": "chambery",
    "Chambéry / Nantua / Aiguebelle": "chambery",
    "Chambéry / Pingon (La Motte)": "la-motte",
    "Champagne": "champagne",
    "Chartreuse de Saint-Hugon (Arvillard)": "saint-hugon",
    "Chiaia": "chiaia",
    "Chieri (Piémont)": "chieri",
    "Château de Picon, Eynesse (Gironde)": "eynesse",
    "Clermont (Auvergne)": "clermont",
    "Conflans": "conflans",
    "Conflans / Sallenôves": "sallenoves",
    "Conques (Rouergue)": "conques",
    "Conques (Rouergue) / Eynesse (Gironde)": "conques",
    "Corcelles / Vieu-d’Izenave": "corcelles",
    "Cosenza": "cosenza",
    "Cour carolingienne": "francie",
    "Cuneo · Avigliana (Piémont)": "cuneo",
    "Curtilles": "curtille",
    "Cusy": "cusy",
    "Dauphiné (horizon de Saint-Martin-le-Vinoux)": "saint-martin-vinoux",
    "Dauphiné (horizon de Grenoble et de Vif)": "dauphine",
    "Fief de Jarento de Balma, après Genevrea (Le Genevrey, Vif)": "dauphine",
    "Ovorio (Piémont)": "piemont",
    "Dole / Menotey": "dole",
    "Dôle": "dole",
    "Dôle / Écully": "ecully",
    "Embrun (Dauphiné)": "embrun",
    "Eynesse (Gironde)": "eynesse",
    "Falletans (Jura)": "falletans",
    "Feillens / Bresse": "feillens",
    "Feuillasse / Genève": "feuillasse",
    "France": "france",
    "France / Naples": "naples",
    "Franche-Comté": "franche-comte",
    "Francie mérovingienne": "francie",
    "Genevois": "savoie",
    "Genève": "geneve",
    "Grenoble (Dauphiné)": "grenoble",
    "Haranc (Aranc)": "aranc",
    "Hostel / Gruyère": "hostel",
    "La Motte-Servolex (hameau Pingon) / Chambéry": "la-motte",
    "La Réole (Gironde)": "la-reole",
    "La Réole / Duras (Gironde)": "la-reole",
    "La Selve (Aveyron)": "la-selve",
    "La Tuille / Sales": "la-tuille",
    "Lagnieu / Aranc": "aranc",
    "Lantenay": "lantenay",
    "Le Canet (Port-Sainte-Foy) / Bretenord / Montravel (Dordogne)": "montravel",
    "Le Canet / Bretenord (Dordogne)": "montravel",
    "Lochieu": "lochieu",
    "Lochieu / Prangin": "lochieu",
    "Lyon → Savoie": "lyon",
    "Lyon → Veyrier-du-Lac": "veyrier",
    "Lyonnais (pago Lugdunensi)": "lyonnais",
    "L’Isle / La Bastie-sur-Cerdon": "bastie-cerdon",
    "L’Isle / La Bastie-sur-Cerdon / Savoie": "bastie-cerdon",
    "Malte / Levant": "malte",
    "Marthod": "marthod",
    "Marthod / Prangin": "marthod",
    "Marthod / Savoie": "marthod",
    "Menon / Prangin": "lochieu",
    "Monet / Macognin": "monet",
    "Montcaret / Vélines (Dordogne)": "montcaret",
    "Monteroduni": "monteroduni",
    "Montpellier": "montpellier",
    "Montravel (Dordogne)": "montravel",
    "Montravel / Picon (Dordogne)": "montravel",
    "Mâcon": "macon",
    "Naples": "naples",
    "Naples / Basilicate": "naples",
    "Naples, Cosenza, Oriolo": "naples",
    "Naples, Oriolo": "naples",
    "Naples, Oriolo, Alessandria (Calabre), Caserte": "naples",
    "Naples, Palerme": "naples",
    "Naples, Portici": "naples",
    "Naples, Turin": "turin",
    "Neyron / Lyon / Annecy": "annecy",
    "Nivollet-Montgriffon / Aranc": "aranc",
    "Novare (Piémont)": "novare",
    "Oraison (Auraiso)": "oraison",
    "Oraison (Auraiso), Haute-Provence": "oraison",
    "Oraison / Clumanc": "oraison",
    "Oriolo": "oriolo",
    "Oriolo, Caserte": "oriolo",
    "Oriolo, Naples": "naples",
    "Oriolo, Naples, Portici": "portici",
    "Oriolo, Naples, Rome, Sessa Aurunca": "rome",
    "Padoue": "padoue",
    "Padoue / Savoie": "padoue",
    "Palerme, Portici": "portici",
    "Paris / Lyon": "paris",
    "Paris / Toulouse / Septimanie": "paris",
    "Pays de Vaud": "vaud",
    "Pays de Vaud / Morges": "morges",
    "Pellegrue (Gironde)": "pellegrue",
    "Pinerolo (Piémont)": "pinerolo",
    "Pinerolo / Perosa (Piémont)": "pinerolo",
    "Pingon (La Motte)": "la-motte",
    "Pingon (La Motte) / Turin / Chambéry": "la-motte",
    "Poncin": "poncin",
    "Poncin / Bugey": "poncin",
    "Prangin": "lochieu",
    "Prangin (Lochieu)": "lochieu",
    "Prangin (Lochieu) / Cusy": "lochieu",
    "Provence": "provence",
    "Provence (Mayol, Aix)": "aix",
    "Provence, puis Naples, Abruzzes, Terre de Bari": "naples",
    "Resina, Positano": "resina",
    "Reynex": "reynex",
    "Rhodes": "rhodes",
    "Rhodes / Malte (tradition)": "malte",
    "Rhénanie": "rhenanie",
    "Rochefort-sur-le-Doubs (Franche-Comté / Bourgogne)": "rochefort-doubs",
    "Roches-sur-Rognon / Écully / Paris": "paris",
    "Rome / Savoie": "rome",
    "Rouvanor": "aix",
    "Rully": "rully",
    "Rully (Bourgogne)": "rully",
    "Saint-Agnin / Prangin": "saint-agnin",
    "Saint-Amans (diocèse de Saint-Paul-Trois-Châteaux) / Rouergue": "saint-paul-trois-chateaux",
    "Saint-Félix de Valence (Dauphiné)": "valence",
    "Saint-Marcellin (Dauphiné)": "saint-marcellin",
    "Saint-Martin-le-Vinoux (Grenoble, Dauphiné)": "saint-martin-vinoux",
    "Saint-Maximin-la-Sainte-Baume (Var)": "saint-maximin",
    "Saint-Paul de Lyon": "lyon",
    "Saint-Romain-en-Gier / Condrieu": "saint-romain-gier",
    "Saint-Émilion (Gironde)": "saint-emilion",
    "Salerne": "salerne",
    "Sallenôves": "sallenoves",
    "Sapaudia / Begnins": "begnins",
    "Sapaudia / pays de Begnins (Vaud)": "begnins",
    "Savoie": "savoie",
    "Savoie / Aix": "aix",
    "Savoie / Belley": "belley",
    "Savoie / Bologne": "bologne",
    "Savoie / Bresse (Feuillets)": "feuillets",
    "Savoie / Tarentaise": "tarentaise",
    "Savone (Ligurie)": "savone",
    "Serarches": "serarches",
    "Sevrier / Haute-Savoie": "sevrier",
    "Sigoyer / Oraison": "oraison",
    "Suisse": "suisse",
    "Syracuse, Naples": "naples",
    "Turin": "turin",
    "Turin / Pingon (La Motte)": "la-motte",
    "Valence / Die": "valence",
    "Vergna": "vergna",
    "Vetus Curte (Mâconnais)": "macon",
    "Villard-Sallet": "villard-sallet",
    "Weissenburg / Alsace": "wissembourg",
    "baylie de Monpazier": "monpazier",
    "diocèse de Belley (Cultes)": "belley",
    "pago Petragorico": "dordogne",
    "Écully": "ecully",
    "Étrepigney (Jura)": "etrepigney",
    "Étrepigney (Jura, arr. Dole)": "etrepigney",
    "Étrepigney / Franche-Comté": "etrepigney",
}

# Name-tree notices: one pin each.
NAME_TREE_PLACE = {
    "branch-germanique": ("clermont", "summary", "comte Becco de Clermont"),
    "branch-burgonde": ("begnins", "summary", "Binningi de Begnins"),
    "branch-rouergate": ("la-selve", "summary", "Bégon à La Selve"),
    "branch-bingen": ("bingen", "summary", "Bingen, sur le Rhin"),
    "pinge": ("bingen", "title", "Bingen"),
    "pinguia": ("bingen", "summary", "Bingen"),
    "de-pinguia": ("bingen", "summary", "Bingen"),
    "rozelino": ("andlau", "summary", "Andlau, 1064"),
    "pinguins": ("vienne", "title", "Vienne, 1234"),
    "henry-1225": ("aix", "summary", "citoyen d’Aix"),
    "de-begono": ("albi", "summary", "chanoine d’Albi"),
    "pigo-lux": ("luxembourg", "title", "Luxembourg, 1324"),
    "de-pigono-genes": ("genes", "title", "Gênes, 1255"),
    "picon-pincon-1310": ("paris", "summary", "détenu à Paris"),
    "branch-conques": ("conques", "summary", "Conques"),
    "branch-lyonnaise": ("theize", "summary", "Adpigo à Theizé"),
    "branch-provence": ("aix", "summary", "chaîne d’Aix"),
    "branch-savoie": ("savoie", "summary", "homonymes, ancrage savoisien de la notice"),
    "branch-seigneuries": ("la-motte", "summary", "sièges de la maison, château de Pingon"),
    "becco": ("clermont", "summary", "comte de Clermont"),
    "bego": ("paris", "summary", "comtes de Paris"),
    "begonis": ("paris", "summary", "dossier comtal parisien"),
    "bigo": ("paris", "summary", "sources parisiennes"),
    "bicgo": ("francie", "summary", "dossier germanique, siège non nommé"),
    "bico": ("francie", "summary", "dossier germanique, siège non nommé"),
    "picco": ("paris", "summary", "comte Picco, annales"),
    "bigon-fr": ("paris", "summary", "comte, traductions françaises"),
    "bego-wit": ("lyon", "summary", "Savigny et Saint-Victor"),
    "begue": ("rouergue", "summary", "formes romanes, branche rouergate"),
    "begues": ("rouergue", "summary", "lecture romane, Romania 1897"),
    "bigon-it": ("piemont", "summary", "Bigon d’Italie"),
    "bino": ("begnins", "summary", "branche burgonde, Begnins"),
    "bingo": ("begnins", "summary", "hypothèse burgonde, Begnins"),
    "pingo": ("begnins", "summary", "piste burgonde, Begnins"),
    "pingon-a": ("begnins", "summary", "aboutissement hypothétique, Begnins"),
    "pingon-b": ("pionneins", "summary", "Pionneins, Dombes"),
    "conques-bego": ("conques", "summary", "abbé de Conques"),
    "conques-begonis": ("conques", "summary", "Begonis de Conchas"),
    "conques-begonem": ("conques", "summary", "abbé de Conques"),
    "grimoard": ("conques", "summary", "cartulaire de Conques"),
    "de-picone": ("la-reole", "summary", "Grimoardum de Picone à La Réole"),
    "de-pico": ("la-reole", "summary", "La Réole"),
    "pinconus-montcaret": ("montcaret", "summary", "Montcaret"),
    "picono": ("aix", "summary", "témoin à Aix, 1244"),
    "pigone": ("aix", "summary", "Aix, 1246"),
    "pinco": ("saint-hugon", "summary", "Saint-Hugon, 1247"),
    "picont": ("aix", "summary", "graphies aixoises"),
    "piconus": ("aix", "summary", "Aix, XIIIe siècle"),
    "pierre-pigon": ("aix", "summary", "Aix, 1256"),
    "pingon-aix": ("aix", "summary", "maison à Aix"),
    "pigono-ou": ("aix", "summary", "dossier aixois"),
    "de-pigono": ("aix", "summary", "forme latine aixoise"),
    "piconus-pinerolo": ("pinerolo", "summary", "Pinerolo, 1183"),
    "pinzonus": ("chieri", "summary", "Chieri"),
    "pinconus-chieri": ("chieri", "summary", "Chieri, 1273"),
    "de-pingono": ("novare", "summary", "Novare, 1246"),
    "pignone": ("naples", "summary", "maison Pignone à Naples"),
    "pignonus": ("naples", "summary", "dossier napolitain"),
    "humbert": ("lyon", "summary", "Saint-Paul de Lyon, 1307"),
    "pingonis": ("poncin", "summary", "notaires de Poncin"),
    "pingon-aranc": ("aranc", "summary", "Aranc"),
    "pingone": ("turin", "summary", "Turin"),
    "pinconius": ("aranc", "summary", "forme reprise à Aranc et dans les latinistes"),
    "pincon-forms": ("aranc", "summary", "variantes autour de Pinconius"),
    "pigoz": ("aranc", "summary", "registres d’Aranc"),
    "binges": ("binges", "title", "Binges"),
    "binningos": ("begnins", "title", "Begnins"),
    "binningi": ("begnins", "title", "Begnins"),
    "bingins": ("begnins", "title", "Begnins"),
    "binnins": ("begnins", "title", "Begnins"),
    "bignins": ("begnins", "title", "Begnins"),
    "begnins": ("begnins", "title", "Begnins"),
    "pinningos": ("pionneins", "summary", "Pionneins"),
    "pingos": ("pionneins", "summary", "Pionneins"),
    "pionneins": ("pionneins", "title", "Pionneins"),
    "begoin": ("la-selve", "summary", "La Selve"),
    "begonin": ("la-selve", "summary", "La Selve"),
    "begonh": ("la-selve", "summary", "La Selve"),
    "begon": ("la-selve", "summary", "Bégon à La Selve"),
    "piconum": ("la-selve", "summary", "Piconum, La Selve"),
    "begonhes": ("begonhes", "title", "Cassagnes-Bégonhès"),
    "la-selve": ("la-selve", "title", "La Selve"),
    "conques-place": ("conques", "title", "Conques"),
    "adpigo": ("theize", "summary", "Theizé"),
    "ad-pigo": ("theize", "summary", "Theizé"),
    "theize": ("theize", "title", "Theizé"),
    "pigotiere": ("oingt", "summary", "Oingt"),
    "picotiere": ("oingt", "summary", "Oingt"),
    "aix-place": ("aix", "title", "Aix"),
    "pigonnet": ("pigonnet", "title", "Pigonnet"),
    "poncin": ("poncin", "title", "Poncin"),
    "aranc-place": ("aranc", "title", "Aranc"),
    "salagnat": ("salagnat", "title", "Salagnat"),
    "chambery": ("chambery", "title", "Chambéry"),
    "turin": ("turin", "title", "Turin"),
    "annecy": ("annecy", "title", "Annecy"),
    "moutiers": ("moutiers", "title", "Moûtiers"),
    "la-motte": ("la-motte", "title", "La Motte-Servolex"),
    "chateau-pingon": ("la-motte", "title", "château de Pingon"),
    "ferme-pingon": ("la-motte", "title", "Ferme de Pingon"),
    "cusy": ("cusy", "title", "Cusy"),
    "prangin": ("lochieu", "summary", "Prangin à Lochieu"),
    "marlioz": ("marlioz", "title", "Marlioz"),
    "sallenoves": ("sallenoves", "title", "Sallenôves"),
    "culoz": ("culoz", "title", "Culoz"),
    "premeyzel": ("premeyzel", "title", "Premeyzel"),
    "montfort": ("montfort", "title", "Montfort"),
    "bonvillaret": ("bonvillaret", "title", "Bonvillaret"),
    "crest": ("crest", "title", "Crest"),
    "lochieu": ("lochieu", "title", "Lochieu"),
    "feuillasse": ("feuillasse", "title", "Feuillasse"),
    "dole": ("dole", "title", "Dôle"),
    "feuillets": ("feuillets", "title", "Feuillets"),
    "givors": ("givors", "title", "Givors"),
    "feuillan": ("feuillan", "title", "Feuillan"),
    "saint-ours": ("saint-ours", "title", "Saint-Ours"),
    "saint-ange": ("saint-ange", "title", "Saint-Ange"),
    "la-cueille": ("la-cueille", "title", "La Cueille"),
    "etrepigney": ("etrepigney", "title", "Étrepigney"),
    "rougemont": ("rougemont", "title", "Rougemont"),
    "nantua": ("nantua", "title", "Nantua"),
    "la-paliere": ("la-paliere", "title", "La Palière"),
    "blaye": ("blaye", "title", "Blaye"),
    "lyon-canonica": ("lyon", "title", "Lyon"),
    "mollard": ("mollard", "title", "Mollard Pingon"),
    "villarembert": ("villarembert", "title", "Villarembert"),
    "arpingon": ("savoie", "summary", "toponyme savoisien"),
    "pinget": ("pinget", "title", "Pinget"),
    "repingons": ("savoie", "summary", "toponyme"),
    "repingonnes": ("savoie", "summary", "toponyme"),
    "montluel-pingon": ("montluel", "title", "Montluel"),
    "pingon-rasht": ("rasht", "title", "Pingon, Rasht"),
    "piconis-grenoble": ("dauphine", "summary", "fief de Jarento de Balma ; la paroisse n’est pas nommée"),
    "pango-ovorio": ("piemont", "summary", "Ovorio, sans identification avec une commune"),
    "picino-1040": ("piemont", "summary", "toponyme piémontais, commune non nommée"),
    "estra-pangueti": ("grenoble", "summary", "Grenoble, bâtiment nommé vers 1140"),
    "les-picons": ("vaunaveys", "title", "Vaunaveys"),
    "les-pangons": ("marges", "title", "Margès"),
}

BRANCH_SEAT = {
    "savoy-tradition": "aix",
    "aranc-medieval": "aranc",
    "savoy": "savoie",
    "dole": "dole",
    "aranc": "aranc",
    "collateral": "aranc",
    "pignone-del-carretto": "naples",
    "binningi-begnins": "begnins",
    "begon-paris": "paris",
    "bingen-pinguia": "bingen",
    "forstemann-attestations": "francie",
    "begon-asti": "casasco",
    "begon-cluny-savigny": "lyonnais",
    "seigneurs-picon": "conques",
    "dauphine-piconis": "grenoble",
    "aix-picono-witnesses": "aix",
    "picon-savone": "savone",
    "picco-houses": "piemont",
    "begon-blois": "blois",
    "piemont-pinzonus": "chieri",
}

# Longer labels first when scanning free text.
SCAN_LABELS = []


def fold(s: str) -> str:
    s = unicodedata.normalize("NFKD", s or "")
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    return s.lower()


def build_scan_index():
    items = []
    for key, row in G.items():
        labels = [row["label"]] + list(row.get("aliases") or [])
        for lab in labels:
            lab = (lab or "").strip()
            if len(fold(lab)) < 5:
                continue
            items.append((len(lab), lab, key))
    items.sort(reverse=True)
    return items


def scan_text(text: str, prefer_last=False):
    blob = text or ""
    folded = fold(blob)
    hits = []
    for _, lab, key in SCAN_LABELS:
        needle = fold(lab)
        if len(needle) < 5:
            continue
        for match in re.finditer(r"(?<![a-z0-9-])" + re.escape(needle) + r"(?![a-z0-9-])", folded):
            # Belley in the 1906 requête is the court, not a residence.
            if key == "belley" and "requete belley" in folded:
                window = folded[max(0, match.start() - 12) : match.end() + 12]
                if "requete belley" in window or "belley 9" in folded:
                    continue
            hits.append((match.start(), len(needle), key, lab))
    if not hits:
        return None, None
    kept = []
    for start, length, key, lab in hits:
        end = start + length
        covered = any(
            other_start <= start and other_start + other_len >= end and other_len > length
            for other_start, other_len, _, _ in hits
        )
        if not covered:
            kept.append((start, length, key, lab))
    if prefer_last:
        kept.sort(key=lambda item: (item[0], item[1]))
        return kept[-1][2], kept[-1][3]
    kept.sort(key=lambda item: (item[1], -item[0]), reverse=True)
    return kept[0][2], kept[0][3]


def source_blob(person: dict) -> str:
    bits = [
        person.get("occupation") or "",
        person.get("summary") or "",
        " ".join(person.get("tags") or []),
        " ".join(person.get("possessions") or []) if isinstance(person.get("possessions"), list) else "",
    ]
    return "\n".join(str(b) for b in bits)


def resolve_place_string(raw: str):
    raw = (raw or "").strip()
    if not raw:
        return None
    if raw in PLACE_RESOLVE:
        return PLACE_RESOLVE[raw]
    if raw in G:
        return raw
    key, _ = scan_text(raw)
    return key


def entry_for(key, source_field, reason, precision=None):
    row = G[key]
    return {
        "placeKey": key,
        "label": row["label"],
        "labelEn": row["labelEn"],
        "lat": row["lat"],
        "lon": row["lon"],
        "precision": precision or row["precision"],
        "from": source_field,
        "reason": reason,
    }


def assign_person(person: dict):
    pid = person["id"]
    place = (person.get("place") or "").strip()
    if place:
        key = resolve_place_string(place)
        if key:
            return entry_for(key, "place", f"place : {place}")
    occ = person.get("occupation") or ""
    kinship_only = bool(re.match(r"^(pere|mere|epoux|epouse|fils|fille)\b", fold(occ)))
    if occ and not kinship_only:
        key, lab = scan_text(occ)
        if key:
            return entry_for(key, "occupation", f"occupation : {lab}")
    summary = person.get("summary") or ""
    key, lab = scan_text(summary, prefer_last=True)
    if key:
        return entry_for(key, "summary", f"summary : {lab}")
    tags = " ".join(person.get("tags") or [])
    key, lab = scan_text(tags)
    if key:
        return entry_for(key, "tags", f"tags : {lab}")
    seat = BRANCH_SEAT.get(person.get("branch") or "")
    if seat:
        return entry_for(
            seat,
            "branch-seat",
            f"siège de branche, lieu personnel non nommé sur la fiche ({person.get('branch')})",
            precision="region" if G[seat]["precision"] == "commune" else G[seat]["precision"],
        )
    return None


def assign_notice(nid: str, notice: dict):
    if nid in NAME_TREE_PLACE:
        key, field, reason = NAME_TREE_PLACE[nid]
        return entry_for(key, field, reason)
    title = ((notice.get("title") or {}).get("fr")) or ""
    summary = ((notice.get("summary") or {}).get("fr")) or ""
    key, lab = scan_text(title + "\n" + summary)
    if key:
        return entry_for(key, "summary", f"notice : {lab}")
    return None


def gazetteer_export():
    out = {}
    for key, row in G.items():
        out[key] = {
            "lat": row["lat"],
            "lon": row["lon"],
            "precision": row["precision"],
            "label": row["label"],
            "labelEn": row["labelEn"],
        }
    return out


def aliases_export():
    aliases = {}
    for raw, key in PLACE_RESOLVE.items():
        aliases[raw] = key
    for key, row in G.items():
        aliases[row["label"]] = key
        for lab in row.get("aliases") or []:
            aliases.setdefault(lab, key)
    return aliases


def main():
    global SCAN_LABELS
    SCAN_LABELS = build_scan_index()
    family = json.loads(FAMILY.read_text())
    notices = json.loads(NOTICES.read_text())
    people = {}
    unsupported = []
    for person in family["people"]:
        row = assign_person(person)
        if not row:
            unsupported.append(person["id"])
            people[person["id"]] = {
                "placeKey": None,
                "lat": None,
                "lon": None,
                "precision": None,
                "from": None,
                "reason": "aucun lieu soutenu par la fiche",
            }
        else:
            people[person["id"]] = row
    name_tree = {}
    nt_unsupported = []
    for nid, notice in notices.items():
        row = assign_notice(nid, notice)
        if not row:
            nt_unsupported.append(nid)
            name_tree[nid] = {
                "placeKey": None,
                "lat": None,
                "lon": None,
                "precision": None,
                "from": None,
                "reason": "aucun lieu soutenu par la notice",
                "kind": notice.get("kind"),
            }
        else:
            row["kind"] = notice.get("kind")
            name_tree[nid] = row
    payload = {
        "meta": {
            "title": "Lieux de la carte",
            "updated": "2026-12-24",
            "people": len(people),
            "nameTree": len(name_tree),
            "unsupportedPeople": unsupported,
            "unsupportedNameTree": nt_unsupported,
            "note": "Un lieu par fiche. La carte lit data/family.json et pieces/name-tree/notices.json ; une fiche nouvelle dont le lieu figure au gazetteer est placée même sans entrée dédiée.",
        },
        "gazetteer": gazetteer_export(),
        "aliases": aliases_export(),
        "branchSeats": BRANCH_SEAT,
        "people": people,
        "nameTree": name_tree,
    }
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
    placed = sum(1 for v in people.values() if v.get("lat") is not None)
    nt_placed = sum(1 for v in name_tree.values() if v.get("lat") is not None)
    seats = sum(1 for v in people.values() if v.get("from") == "branch-seat")
    print(f"people {len(people)} placed {placed} branch-seat {seats} unsupported {len(unsupported)}")
    print(f"nameTree {len(name_tree)} placed {nt_placed} unsupported {len(nt_unsupported)}")
    if unsupported:
        print("unsupported people:", ", ".join(unsupported))
    if nt_unsupported:
        print("unsupported notices:", ", ".join(nt_unsupported))


if __name__ == "__main__":
    main()

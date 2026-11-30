"""Libellés des divisions NAF rév. 2 (deux premiers chiffres), pour afficher un secteur lisible."""

DIVISIONS = {
    "01": "Agriculture", "02": "Sylviculture", "03": "Pêche et aquaculture", "05": "Extraction de houille",
    "06": "Extraction d'hydrocarbures", "07": "Extraction de minerais", "08": "Autres industries extractives",
    "09": "Services de soutien aux industries extractives", "10": "Industrie agroalimentaire", "11": "Fabrication de boissons",
    "12": "Fabrication de produits à base de tabac", "13": "Industrie textile", "14": "Industrie de l'habillement",
    "15": "Industrie du cuir et de la chaussure", "16": "Travail du bois", "17": "Industrie du papier et du carton",
    "18": "Imprimerie", "19": "Cokéfaction et raffinage", "20": "Industrie chimique", "21": "Industrie pharmaceutique",
    "22": "Caoutchouc et plastique", "23": "Produits minéraux non métalliques (verre, béton, céramique)",
    "24": "Métallurgie", "25": "Fabrication de produits métalliques", "26": "Électronique et informatique (fabrication)",
    "27": "Fabrication d'équipements électriques", "28": "Fabrication de machines et équipements",
    "29": "Industrie automobile", "30": "Autres matériels de transport (aéronautique, naval, ferroviaire)",
    "31": "Fabrication de meubles", "32": "Autres industries manufacturières", "33": "Réparation et installation de machines",
    "35": "Énergie (électricité, gaz)", "36": "Captage et distribution d'eau", "37": "Assainissement",
    "38": "Gestion et valorisation des déchets", "39": "Dépollution", "41": "Construction de bâtiments",
    "42": "Génie civil", "43": "Travaux de construction spécialisés (BTP)", "45": "Commerce et réparation automobile",
    "46": "Commerce de gros", "47": "Commerce de détail", "49": "Transport terrestre", "50": "Transport par eau",
    "51": "Transport aérien", "52": "Entreposage et logistique", "53": "Activités de poste et de courrier",
    "55": "Hébergement", "56": "Restauration", "58": "Édition", "59": "Audiovisuel", "60": "Radio et télévision",
    "61": "Télécommunications", "62": "Programmation et conseil informatique", "63": "Services d'information",
    "64": "Services financiers", "65": "Assurance", "66": "Auxiliaires financiers", "68": "Activités immobilières",
    "69": "Activités juridiques et comptables", "70": "Conseil de gestion et sièges sociaux",
    "71": "Architecture, ingénierie et contrôle technique", "72": "Recherche et développement",
    "73": "Publicité et études de marché", "74": "Autres activités spécialisées", "75": "Activités vétérinaires",
    "77": "Location", "78": "Emploi et intérim", "79": "Agences de voyage", "80": "Sécurité",
    "81": "Services aux bâtiments", "82": "Services administratifs aux entreprises", "84": "Administration publique",
    "85": "Enseignement", "86": "Santé", "87": "Hébergement médico-social", "88": "Action sociale",
    "90": "Arts et spectacles", "91": "Bibliothèques et musées", "92": "Jeux de hasard", "93": "Sports et loisirs",
    "94": "Organisations associatives", "95": "Réparation de biens", "96": "Autres services personnels",
}


def secteur(naf: str | None) -> str:
    if not naf:
        return ""
    return DIVISIONS.get(naf[:2], "")

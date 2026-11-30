# Démarche : une machine à leads pour les Agents IA de Katalyx

## 1. Le problème

Katalyx veut appeler des entreprises qui ont **aujourd'hui** un besoin que ses agents IA résolvent. Une liste de PME du bon secteur ne suffit pas : sans raison d'appeler maintenant, l'appel est froid et le taux de conversion s'effondre.

Le système part donc du **signal**, un fait public, daté et vérifiable, qui montre un besoin. Il remonte ensuite à l'entreprise, puis au décideur. Chaque lead livré se justifie par une phrase que le commercial peut dire au téléphone : « J'ai vu que vous recrutiez un deviseur le 17 novembre… ».

## 2. Le choix de l'offre : Agents IA et Audit IA

| Critère | Agents IA et Audit IA | Formation IA | Développement sur mesure |
|---|---|---|---|
| Valeur d'un client | Élevée (audit, prototype, production, maintenance) | Moyenne (650 € à quelques jours) | Élevée mais cycle long |
| Signaux publics détectables | Nombreux (recrutements sur des process répétitifs, projets IA, AO) | Peu spécifiques | Rares |
| Différenciation Katalyx | Forte : « des développeurs qui forment » | Concurrence très dense | Concurrence des ESN |
| Porte d'entrée | Audit d'une demi-journée, facile à vendre au téléphone | Bonne | Faible |

L'audit à 800 € HT par jour est une première vente à faible risque pour le client. Il mène ensuite naturellement au prototype et à la mise en production. C'est la meilleure offre pour un appel sortant.

## 3. Le client idéal

Le profil est tiré du site de Katalyx :

- **Taille** : PME ou ETI de 10 à 2 000 salariés. Le dirigeant décide vite et le budget existe.
- **Secteurs** : industrie, BTP, agroalimentaire, aéronautique et défense, santé, services professionnels, SaaS non spécialisés en IA.
- **Douleur** : des process répétitifs comme les devis, l'ADV, la qualité, le reporting et la documentation.
- **Bonus géographique** : la région Sud et l'Occitanie, accessibles depuis Aix-en-Provence.
- **Exclusions** : les éditeurs de logiciels et les ESN (concurrents), l'intérim et le recrutement, les grands groupes, les entreprises sans salarié.

## 4. Les signaux et leurs sources

| Signal | Source | Pourquoi c'est un signal | Température typique |
|---|---|---|---|
| Recrutement « chef de projet IA », « automatisation », « IA générative » dans une entreprise non tech | API France Travail (officielle, gratuite) | Besoin explicite, daté, avec un budget (un salaire) | Chaud |
| Recrutement d'un deviseur, d'un chiffreur, d'une assistante ADV ou d'un assistant qualité | API France Travail | Un process répétitif qui grossit : exactement ce que font les agents Devis, Administratif et Qualité. Un agent coûte moins cher qu'un poste. | Tiède à chaud |
| Appel d'offres public sur l'IA, un chatbot ou l'automatisation | API open data du BOAMP | Besoin explicite, budgété, avec une date limite | Chaud (canal : réponse à l'AO) |
| Levée de fonds, rachat, nouvelle usine, projet IA annoncé | Google Actualités et presse business (RSS) | La croissance fait exploser la charge administrative ; le dirigeant cherche à structurer | Tiède |

Pourquoi ces sources plutôt que du scraping de LinkedIn ou de Welcome to the Jungle : elles sont **officielles ou ouvertes, stables et légales**. Le système est ainsi relançable sans risque de blocage et sans enfreindre des conditions d'utilisation.

## 5. Le pipeline en six étapes

1. **Collecte.** Les offres d'emploi des 7 derniers jours, les appels d'offres ouverts et les articles des 30 derniers jours.
2. **Extraction.** Claude lit les titres et extraits de presse. Il en tire le nom de l'entreprise française concernée et la nature de l'événement, et il écarte les tendances, les tribunes et les entreprises dont le métier est l'IA.
3. **Identification.** Chaque nom est rapproché de la base Recherche d'entreprises (INSEE et RNE) : SIREN, activité NAF, effectif, chiffre d'affaires, siège et dirigeants. Le rapprochement est flou mais strict (seuil de similarité, départage par département et par effectif). Un nom ambigu est abandonné plutôt que mal attribué.
4. **Filtres déterministes.** Sont exclus les leads déjà livrés, les activités hors cible, les entreprises trop petites ou trop grandes, et les structures sans preuve d'activité. Un **pré-score** gratuit (force du signal, fraîcheur, secteur, taille, région) classe ensuite les candidats et seuls les 40 meilleurs vont à Claude.
5. **Qualification par Claude.** Pour chaque entreprise, Claude reçoit sa fiche légale et ses signaux. Il rend une évaluation **structurée et validée par schéma** : éligibilité, température, score sur 100, signal clé, justification, agents Katalyx à proposer, fonction à appeler, accroche d'appel, trois questions de découverte et niveau de confiance.
6. **Décideur et export.** Le nom du dirigeant vient du registre officiel. L'e-mail et le téléphone professionnels viennent de Dropcontact ou de Lusha si une clé est fournie. Les 10 meilleurs leads sont exportés en CSV, en JSON et en fiches d'appel, puis mémorisés pour ne jamais être relivrés.

### Architecture technique : outils, modèles, prompts, automatisation

| Brique | Choix | Rôle |
|---|---|---|
| Langage | Python 3.11+, environ 1 200 lignes, 14 tests hors ligne (pytest) | Pipeline complet, relançable par une seule commande |
| Sources de signaux | API France Travail « Offres d'emploi v2 », API open data du BOAMP, Google Actualités (RSS), flux RSS de Maddyness, FrenchWeb, Gomet' et Made in Marseille | Détecter les besoins datés |
| Registre | API Recherche d'entreprises (data.gouv.fr : INSEE et RNE) | SIREN, activité NAF, effectif, chiffre d'affaires, siège, dirigeants |
| Modèle | Claude Opus 5.5 (Anthropic), sortie JSON validée par un schéma Pydantic, prompt système mis en cache | Extraction des articles (effort faible) et qualification (effort élevé) |
| Prompt `prompts/extraction.md` | Lit les titres et extraits de presse par lots de 40 | Rattache chaque article à une entreprise française, son événement et sa ville ; écarte tendances, tribunes et entreprises dont le métier est l'IA |
| Prompt `prompts/offre_katalyx.md` | Décrit l'offre, les six agents, le client idéal et les exclusions | Injecté dans le prompt de qualification |
| Prompt `prompts/scoring.md` | Grille de qualification en 8 étapes | Éligibilité, température, score sur 100, cas d'usage, décideur, accroche, questions, confiance |
| Enrichissement | Dropcontact ou Lusha (optionnels), sinon coordonnées vérifiées à la main | E-mail, téléphone, LinkedIn du décideur |
| Réglages | `config.toml` | Mots-clés, fraîcheur, secteurs, tailles, départements, modèle, effort |
| Mémoire | `data/historique.json` | Ne jamais relivrer une entreprise |
| Automatisation | Workflow GitHub Actions (`.github/workflows/leads.yml`) : tests, exécution, export en artefact, mise à jour de l'historique | Relance planifiable chaque lundi |
| Sorties | CSV (Excel), fiches d'appel Markdown, JSON | Prêt à appeler ou à importer dans un CRM |

## 6. La grille de qualification

La température dépend du **signal le plus fort**, pas du volume de signaux.

- **Chaud** : un besoin explicite d'IA ou d'automatisation de moins de 21 jours, couvert par l'offre. Score de 70 ou plus.
- **Tiède** : un besoin probable mais implicite (recrutement sur un process répétitif, croissance forte), ou un besoin explicite plus ancien.
- **Froid** : l'entreprise est dans la cible, mais rien ne dit qu'elle a un besoin. Score de 45 ou moins.

Le score sur 100 se répartit ainsi :

| Composante | Points |
|---|---|
| Force du signal | 40 |
| Adéquation avec la cible (secteur, taille, maturité) | 25 |
| Fraîcheur | 15 |
| Accessibilité du décideur | 10 |
| Proximité d'Aix-en-Provence | 10 |

Claude doit aussi écarter les homonymes et les signaux qui concernent une autre entreprise (le fonds, le client, l'acheteur). Il distingue dans sa justification ce qui est observé de ce qui est déduit. Le classement final trie par température, puis par score. Les acheteurs publics sont plafonnés à deux par livraison, car leur canal est la réponse à l'appel d'offres, pas l'appel téléphonique.

## 7. Pourquoi ce lead est appelable

Chaque ligne du fichier donne au commercial :

- **qui appeler** : le nom du dirigeant au registre, sa fonction et la fonction à viser ;
- **pourquoi maintenant** : le signal, sa date et le lien vers la source, à vérifier en 10 secondes ;
- **quoi proposer** : l'agent Katalyx correspondant et l'audit ;
- **quoi dire** : une accroche de deux ou trois phrases et trois questions de découverte.

## 8. Relance et industrialisation

- `python -m leadgen` produit 10 nouveaux leads. L'historique garantit qu'aucune entreprise n'est livrée deux fois.
- Il est planifiable chaque lundi avec cron ou GitHub Actions. Le workflow fourni se lance à la main ; la planification hebdomadaire est à réactiver une fois les clés configurées dans les secrets du dépôt, pour éviter des exécutions en mode dégradé. Le coût est d'environ 2 à 4 $ de Claude par exécution, plus les crédits d'enrichissement de contacts.
- Tout est réglable dans `config.toml` (mots-clés, secteurs, région, fraîcheur), et les prompts sont des fichiers texte modifiables par l'équipe commerciale.
- Sans clé Claude, un mode dégradé par règles tourne quand même, et il est signalé dans chaque ligne exportée.

Pistes d'amélioration :

- Ajouter des sources : Welcome to the Jungle et Indeed via un partenaire de données, BODACC pour les créations d'établissements et les cessions, et les profils LinkedIn des dirigeants via un outil autorisé.
- Relier le résultat des appels au score : un feedback « RDV obtenu / pas intéressé » pour recalibrer la grille.
- Pousser les leads directement dans le CRM de Katalyx (HubSpot ou Pipedrive) au lieu d'un CSV.

## 9. RGPD, CGU et confidentialité

- La **base légale** est l'intérêt légitime (art. 6.1.f du RGPD), admis par la CNIL pour la prospection B2B. Les personnes sont contactées sur leurs coordonnées professionnelles, pour une offre en rapport avec leur fonction.
- **Minimisation** : seuls le nom, la fonction et les coordonnées professionnelles sont gardés. Aucune donnée personnelle n'est extraite des offres d'emploi.
- Les **sources** sont publiques et officielles (INSEE, RNE, BOAMP, France Travail). Les enrichisseurs choisis sont conformes RGPD ; Dropcontact, français, ne stocke pas de base de contacts.
- **Information et opposition** : lors du premier contact, Katalyx indique la source des données et permet de s'opposer. L'historique sert aussi de liste d'exclusion.
- **CGU** : aucune donnée n'est extraite de LinkedIn ni d'un site qui l'interdit. Les sources sont des API officielles, des flux RSS publics et des pages publiées par les entreprises elles-mêmes. Le lien LinkedIn fourni est un lien de recherche, à ouvrir à la main.
- **Discrétion** : aucun prospect n'a été contacté pendant ce travail, et Katalyx n'est cité nulle part auprès de tiers. Le programme s'identifie aux API sous un nom neutre (`leadgen-b2b`), et les accroches disent « nous », sans nommer Katalyx.
- **Données nominatives hors du dépôt** : les coordonnées vérifiées (`data/contacts_verifies.json`) et les fichiers de leads (`sortie/`) sont exclus de git. Le dépôt public ne contient aucune donnée personnelle.

## 10. La livraison du 30 novembre 2026

Les 10 leads livrés sont dans `sortie/leads_2026-11-30_13h34.*` (CSV, fiches d'appel, JSON), joints à l'e-mail.

| Étape | Volume |
|---|---|
| Articles de presse collectés (Google Actualités, Maddyness, FrenchWeb, Gomet', Made in Marseille) | 164 |
| Appels d'offres BOAMP ouverts sur l'IA ou l'automatisation | 2 |
| Articles rattachés à une entreprise française cible | 32 |
| Entreprises identifiées au registre | 29 |
| Entreprises qualifiées par Claude | 20 |
| Écartées par Claude (homonymes, grands groupes, fonds, éditeurs de logiciels) | 8 |
| **Leads livrés** | **10 : 2 chauds, 8 tièdes** |

Les deux leads chauds sont des appels d'offres publics ouverts, qui se traitent par une réponse écrite avant la date limite (16 et 18 décembre). Les huit tièdes sont des industriels en croissance (levée de fonds, rachat, nouvelle usine, plan d'embauches), dont deux dans la région Sud : Rhône Energies à Fos-sur-Mer et Eurodia à Pertuis.

**Contrôle qualité.** Chaque lead retenu a été vérifié à la main sur des sources publiques. Ce contrôle a corrigé trois erreurs du système :

- un **homonyme** : « Rhône Energies » avait été rattaché à une PME de maintenance de Villeurbanne, alors que l'article parle de la raffinerie de Fos-sur-Mer. Le rattachement a été corrigé à la main ; l'amélioration prévue est de départager les homonymes avec la ville et l'activité citées dans l'article ;
- un **commissaire aux comptes** proposé comme décideur, faute de dirigeant personne physique. C'est désormais exclu par une règle et un test ;
- trois entreprises **présidées par une holding** (Altho, Recyf, TRA-C), sans nom de personne. Le système remonte maintenant automatiquement à la holding pour trouver la personne qui la dirige.

**Deux adaptations pour cette livraison**, faute de clés fonctionnelles :

1. **Qualification par Claude en « mode relais ».** Je n'ai pas pu ajouter de crédit à l'API Anthropic. Le pipeline a donc écrit ses requêtes dans des fichiers (`python -m leadgen --relais`), et Claude les a traitées depuis une session Claude Code, **avec exactement les mêmes prompts et le même schéma de sortie** que l'API, validé par Pydantic. Avec une clé API, la même étape tourne seule, sans changement de code.
2. **Coordonnées vérifiées à la main.** Sans crédit Dropcontact ou Lusha, le standard, le site et l'e-mail générique de chaque lead ont été relevés sur des sources publiques : site de l'entreprise, avis BOAMP, fiches d'exposant, registre. La source et la fiabilité de chaque numéro sont indiquées dans la colonne `fiabilite_coordonnees`. **Aucun e-mail nominatif n'a été deviné.**

**Bilan des champs demandés :**

| Champ | Rempli | Remarque |
|---|---|---|
| Prénom, nom, poste | 7/10 avec un nom | Les deux acheteurs publics sont joignables par leur service des marchés ; Hifi Filter France ne publie pas le nom de son dirigeant (président : la holding suisse) |
| Entreprise, site, secteur, taille, localisation | 10/10 | Pour Rhône Energies et Altho, la localisation est celle du site industriel, pas du siège parisien |
| Téléphone | 10/10 | Standards de l'entreprise, avec leur source ; aucune ligne directe |
| E-mail professionnel | 5/10 | Adresses publiées par les entreprises (commercial@, contact@, marchés publics, un contact commercial nominatif) ; pour deux autres, seul le format probable est connu et indiqué comme non vérifié ; aucun e-mail du décideur n'est vérifiable sans enrichisseur |
| LinkedIn | 7/10, en lien de recherche | Aucun profil n'a pu être confirmé par une source publique ; le lien ouvre la recherche nom + entreprise, à valider en un clic |
| Signal et source, chaleur justifiée | 10/10 | |

Avec un crédit Dropcontact, l'e-mail nominatif et le profil LinkedIn s'ajoutent automatiquement (environ 1 € par contact).

## 11. Temps passé

| Étape | Temps |
|---|---|
| Analyse de l'offre Katalyx, choix de la cible et des signaux | environ 3 h |
| Développement du pipeline, des prompts et des tests | environ 10 h |
| Exécution réelle, mode relais, qualification, vérification manuelle des 10 leads et corrections | environ 4 h |
| Rédaction de ce document | environ 1 h |
| **Total** | **environ 18 h** |

En régime de croisière, une relance prend 3 à 8 minutes de calcul, plus environ 20 minutes de vérification humaine des 10 leads avant les appels.

## 12. Coûts

| Poste | Cette livraison | En production (par lot de 10 leads) |
|---|---|---|
| Sources (France Travail, BOAMP, Recherche d'entreprises, Google Actualités, RSS) | 0 € | 0 € |
| Claude (extraction et qualification d'environ 40 entreprises avec Opus 5.5) | 0 € (mode relais, inclus dans l'abonnement Claude) | environ 2 à 4 $ |
| Enrichissement des contacts (Dropcontact) | 0 € (vérification manuelle) | environ 10 à 15 € (environ 1 € par contact trouvé) |
| Hébergement (GitHub Actions, lancement chaque lundi) | 0 € | 0 € (offre gratuite) |
| **Total** | **0 €** | **environ 15 à 20 € par lot, soit 1,5 à 2 € par lead** |

## 13. Limites connues

- Les offres d'emploi sont la source la plus chaude. **Pour cette livraison, la clé France Travail a été refusée par le serveur (`invalid_client`, application probablement pas encore activée).** Les leads reposent donc sur la presse et le BOAMP, d'où 8 tièdes sur 10. Avec cette source, le système vise surtout des recrutements de deviseurs, d'assistants ADV ou de chefs de projet IA, qui donnent des leads chauds. Une source en panne n'arrête plus le pipeline : elle est signalée et ignorée.
- Le volume de presse d'une même journée est limité. Après cette livraison, il reste peu de candidats de qualité pour une deuxième relance immédiate ; une relance hebdomadaire, avec des signaux frais, produit de nouveaux leads.
- Le dirigeant officiel n'est pas toujours la bonne personne à appeler dans une ETI ou une filiale de groupe (Fives Nordon, Hifi Filter). La colonne `fonction_a_appeler` le précise.
- La presse ne donne souvent qu'un titre et un extrait. Claude qualifie avec prudence et le niveau de confiance le signale.
- Le rapprochement par nom peut rater une entreprise à l'enseigne différente de sa raison sociale. Le système préfère alors l'abandonner plutôt que de livrer la mauvaise entreprise.
- Les coordonnées directes dépendent d'un enrichisseur payant. Sans lui, le lead contient le nom du dirigeant, le standard de l'entreprise, la fiche officielle et un lien de recherche LinkedIn. Les 10 leads de cette livraison ont tous un standard vérifié, mais aucun n'a de ligne directe du décideur.

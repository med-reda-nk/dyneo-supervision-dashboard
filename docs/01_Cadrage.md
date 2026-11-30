# Cadrage du projet

## Résumé exécutif

Dyneo veut transformer sa ligne pédagogique de raquettes à neige en système cyber-physique d’apprentissage. Le besoin prioritaire consiste à réduire le temps entre l’apparition d’un écart de production, sa compréhension et la mise en œuvre d’une action corrective. La proposition est un système local de supervision qui collecte des événements de quatre postes, caractérise les anomalies, met en avant des causes plausibles avec leurs éléments de preuve et recommande une action connue. Le responsable confirme le diagnostic et garde la décision.

Le premier démonstrateur doit éprouver la chaîne événement → règle → alerte → recommandation avec des événements synthétiques, puis sur une courte campagne terrain. Il ne doit pas être présenté comme un système prédictif ou comme une preuve de gains avant mesure.

## Contexte fourni

Les modalités MS4-2026 décrivent une ligne flexible à quatre postes. Aujourd’hui, le dernier opérateur met à jour le tableau de performance à la fin de chaque produit. Si la ligne dérive, le responsable se déplace entre les postes, observe les files de pièces et inspecte les bacs rouges de retouches/rebuts. Il peut repérer le poste en difficulté, mais la cause exacte reste difficile à isoler. Les causes potentielles mentionnées sont humaines, liées au processus, aux matières ou à l’environnement.

Les synthèses TP1 et TP2 apportent le contexte de production et des mesures antérieures. Le TP1 décrit un premier run de 20 minutes avec six opérateurs débutants et un standard peu explicite ; pour les calculs, le rapport suppose une raquette conforme sur 18 demandées, tout en indiquant qu’aucune ne l’était réellement. Le TP2 décrit une mise en ligne à quatre opérateurs avec un contenu de travail de 247 secondes et un takt de 75 secondes, puis 13 conformes sur 13 produites pour une demande de 16.

Le mode opératoire de montage identifie les modules et pièces, le contrôle de kitting, des pièges droite/gauche, l’ordre de montage, le sens de talonnière/barrette, ainsi que les contrôles finaux. Ces points doivent alimenter le référentiel d’anomalies et d’actions après validation terrain.

## Problème à résoudre

Le tableau actuel signale un retard global mais n’explique pas à quel poste ni pour quelle raison il se produit. La recherche manuelle de cause est lente et peut s’appuyer sur des impressions. L’objectif du projet est d’apporter au responsable des faits contextualisés plus rapidement, sans interrompre le flux ni remplacer la discussion avec les opérateurs.

## Objectifs mesurables du système

Les seuils ci-dessous sont des objectifs de conception à confirmer, pas des performances constatées :

| Mesure | Cible initiale proposée | Méthode |
|---|---:|---|
| Délai de visibilité d’un événement | ≤ 5 s après réception par la passerelle | Horodatages événement et affichage |
| Délai de signalement d’une anomalie persistante | ≤ 10 s après franchissement du seuil | Test d’injection horodaté |
| Complétude des événements de test | ≥ 95 % | Événements attendus comparés aux événements enregistrés |
| Traçabilité d’une recommandation | 100 % des alertes ont règle, preuves, version et horodatages | Audit de l’historique |
| Disponibilité durant une session pédagogique | À convenir avec Dyneo | Journal de service pendant les runs |

## Périmètre

**Inclus dans le dossier :** spécification fonctionnelle, architecture de référence, options de capteurs et protocoles, schéma de données, règles transparentes, flow Node-RED de démonstration, catalogue initial d’actions, modèle de ROI et plan de validation.

**À réaliser/valider sur site :** mesures réelles de cycle et de files, cartographie exacte des quatre opérations, choix d’interfaces de capteurs, intégration réseau et cybersécurité DSI, essais avec opérateurs et manager, confirmation du coût des composants et des coûts d’exploitation.

**Hors périmètre du premier PoC :** commande de machines, décisions automatiques, identification nominative des opérateurs, captation audio/vidéo, prédiction statistique, intégration ERP/MES et promesse de ROI chiffrée.

## Résultats historiques à interpréter avec prudence

| Run | Données des documents | Lecture correcte |
|---|---|---|
| TP1 | Demande 18, run 20 min, 6 opérateurs ; une conformité supposée pour le calcul, zéro réellement validée selon le texte | Les valeurs 5,56 %, 0,5 raquette/h/opérateur, 80 €/raquette et 2 h/raquette reposent sur l’hypothèse d’une conformité et sur 40 €/h/opérateur. Elles ne sont pas une baseline qualité fiable. |
| TP2 | Demande 16, 20 min ; takt 75 s ; work content 247 s ; 4 opérateurs ; 13 conformes sur 13 produites | Satisfaction de la demande = 13/16 = 81,25 % ; qualité parmi produites = 13/13 = 100 % ; productivité = 9,75 raquettes/h/opérateur ; coût de main-d’œuvre = 4,10 €/raquette si 40 €/h/opérateur. |

Le temps de montage TP2 calculé comme 4 × 20 min / 13 = 6,15 minutes de travail opérateur par raquette conforme, proche des 6 min 9 s du rapport. Il s’agit d’un contenu de main-d’œuvre divisé par les sorties conformes, pas nécessairement du temps écoulé entre deux sorties.

## Décisions demandées à Dyneo / DSI avant pilote

1. Confirmer la définition exacte d’un cycle et les quatre points de mesure de poste.
2. Choisir les seuils de takt, retard, accumulation et vieillissement d’alerte à partir d’un run de référence.
3. Confirmer si Node-RED peut être installé sur une passerelle locale et si un broker MQTT existe déjà.
4. Désigner le propriétaire du catalogue d’actions et la personne autorisée à clôturer les incidents.
5. Valider les durées de conservation et les règles de traitement des données liées au travail.

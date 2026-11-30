# Analyse fonctionnelle et exigences

## Parties prenantes

| Acteur | Besoin / responsabilité |
|---|---|
| Responsable de production / manager | Voir rapidement où agir, comprendre les preuves, choisir et suivre l’action |
| Opérateur | Signaler un arrêt, un défaut ou un manque de matière sans saisie lourde ni classement individuel |
| Équipe pédagogique / amélioration continue | Configurer standards, causes, actions et seuils ; conduire les A3 inconnus |
| DSI / administrateur | Déployer, sécuriser, maintenir et sauvegarder l’infrastructure |
| Direction / pilote du projet | Évaluer résultats opérationnels, coûts et ROI après comparaison équitable |

## Frontières du système

Le système observe la production et propose de l’information. Les opérateurs et capteurs publient des événements ; le système valide les champs, calcule les indicateurs, compare aux seuils et associe les situations connues à des actions. Le manager vérifie la situation sur le terrain, valide l’action et enregistre le résultat. Pour un cas nouveau, le système crée une fiche de collecte destinée à l’analyse A3 / 5 Pourquoi / Ishikawa. Aucune alerte ne déclenche un arrêt ou un mouvement de machine.

## Fonctions de service

| ID | Fonction | Résultat attendu |
|---|---|---|
| FS-01 | Acquérir les événements des 4 postes | Événements horodatés avec identifiants de poste, type et source |
| FS-02 | Détecter une dérive de cadence | Comparaison de cycle/production cumulée au takt et à la fenêtre choisie |
| FS-03 | Détecter un goulot ou une accumulation | Alerte poste lorsque le WIP d’entrée ou son ancienneté dépasse le seuil |
| FS-04 | Qualifier un incident qualité | Enregistrer type de défaut, poste de détection, quantité et pièce/module concerné |
| FS-05 | Croiser les indices | Rapprocher retard, WIP, arrêt, défaut et codes matière/environnement disponibles |
| FS-06 | Recommander une action connue | Afficher action, responsable suggéré, preuve de déclenchement et source du standard |
| FS-07 | Escalader un cas inconnu | Ouvrir un dossier d’analyse avec les données et questions manquantes |
| FS-08 | Visualiser l’état de ligne | Afficher statut global, statut par poste, takt, temps de cycle, WIP et alertes |
| FS-09 | Suivre une intervention | Enregistrer accusé de prise en compte, action choisie, début/fin et résultat |
| FS-10 | Produire des mesures ROI | Exporter les événements et agrégats nécessaires à la comparaison avant/après |
| FS-11 | Gérer la configuration | Versionner seuils, catalogue d’actions, postes et unités de mesure |
| FS-12 | Signaler les défauts de collecte | Détecter capteur muet, horloge incohérente ou payload invalide et afficher « donnée indisponible » |

## Exigences fonctionnelles

| ID | Exigence vérifiable | Priorité |
|---|---|---|
| EX-01 | Chaque événement accepté possède un `event_id`, un `timestamp`, un `station_id`, un `event_type` et une source. | Must |
| EX-02 | Le système accepte au minimum les types `cycle`, `wip`, `defect`, `stop` et `environment`. | Must |
| EX-03 | Le responsable peut lire en un écran la ligne globale et les quatre postes, avec les événements les plus récents. | Must |
| EX-04 | Toute alerte indique son niveau, sa règle, les valeurs mesurées, le seuil, l’heure et les actions associées. | Must |
| EX-05 | Les seuils et fenêtres temporelles sont configurables et leur version est enregistrée avec l’alerte. | Must |
| EX-06 | Un incident connu peut être accusé réception, affecté, annoté et clôturé avec un résultat. | Should |
| EX-07 | Un incident sans correspondance claire est signalé « diagnostic à confirmer » et fournit un jeu de faits pour l’analyse. | Must |
| EX-08 | Les événements reçus hors ordre sont conservés avec leur horodatage source ; le calcul d’état utilise une tolérance configurable. | Should |
| EX-09 | Un événement invalide n’est pas utilisé dans le diagnostic ; son rejet est journalisé sans données personnelles. | Must |
| EX-10 | Le système indique l’état de fraîcheur de chaque source afin qu’une absence de données ne soit jamais interprétée comme une production normale. | Must |
| EX-11 | Un administrateur autorisé peut modifier le catalogue et les seuils ; les changements sont traçables. | Should |
| EX-12 | L’écran ne présente pas de classement ou score individuel des opérateurs. | Must |

## Exigences non fonctionnelles

| Domaine | Exigence de conception |
|---|---|
| Réactivité | Objectifs initiaux ≤ 5 s d’affichage et ≤ 10 s de détection après collecte ; à confirmer lors du pilote. |
| Disponibilité | Fonctionnement local pendant une session, avec tampon local en cas de coupure réseau. |
| Fiabilité | Horloge synchronisée ; identifiants idempotents ; validation de schéma ; seuil d’alerte distinct d’un défaut de communication. |
| Exploitabilité | Export des événements en JSON/CSV ; configuration documentée ; sauvegarde restaurable. |
| Sécurité | Réseau segmenté ; authentification et rôles ; TLS lorsque les flux quittent la machine locale ; secrets hors du flow exporté. |
| Utilisabilité | Codes courts et interface lisible à distance ; indication claire du fait, de l’hypothèse et de la recommandation. |
| Vie privée | Pas de nom, biométrie, audio, vidéo ni mesure continue de gestes ; indicateurs agrégés par poste/équipe et finalité d’amélioration du processus. |

## Règles métier initiales

Les seuils doivent être paramétrés à partir du standard validé du run concerné. Le TP2 donne un exemple historique de takt 75 s et une cible de cycle à 95 % du takt (71,25 s), tandis que le TP1 utilise une demande différente. Ce ne sont donc pas des constantes universelles.

| Situation | Déclencheur à valider | Qualification / action suggérée |
|---|---|---|
| Retard de poste | Cycle supérieur au seuil pendant N cycles ou sorties cumulées sous plan | Vérifier méthode, outillage, ergonomie et disponibilité amont ; ne pas attribuer la cause au seul opérateur |
| Accumulation | WIP à l’entrée du poste ≥ seuil pendant une durée minimale | Vérifier poste aval, balance de ligne et état du flux |
| Défaut / retouche | Défaut déclaré ou rebut ajouté au bac rouge | Isoler la pièce selon standard, qualifier le code défaut et contrôler le lot / appairage |
| Arrêt | Arrêt manuel ou absence d’événement au-delà du délai de silence | Vérifier sécurité et cause au poste ; appeler le manager si nécessaire |
| Manque / mauvais composant | Code matière ou contrôle kitting en échec | Suspendre l’utilisation du bac, vérifier quantité/type et appairage gauche/droite |
| Cas inconnu | Aucun code ou plusieurs règles contradictoires | « Cause non déterminée » ; lancer collecte A3 et conserver les indices |

Les règles sont une aide au tri. Une corrélation temporelle entre données ne prouve pas une cause racine.

## Scénario d’usage nominal

1. Un poste publie un cycle ou un événement de défaut/arrêt.
2. Le système vérifie son format, son horodatage et sa fraîcheur.
3. Le moteur compare la mesure aux seuils configurés et met à jour les indicateurs de poste et de ligne.
4. Si une règle est déclenchée, une alerte est créée avec mesures et source.
5. Le manager examine l’alerte et vérifie les indices au poste sans arrêter le flux lorsque cela est sûr.
6. Pour un cas connu, il choisit une action du catalogue, en suit le résultat et clôture l’incident.
7. Pour un cas inconnu, il ouvre une analyse structurée et enrichit le catalogue après validation.

## Critères d’acceptation du pilote

- Les quatre postes apparaissent distinctement et le système affiche « données périmées » si une source ne transmet plus.
- Un événement de cycle au-dessus du seuil produit une alerte contenant valeur, seuil et poste corrects.
- Une accumulation ou un défaut déclenche le bon type de qualification.
- Un code connu affiche une action issue du catalogue ; un code inconnu n’invente pas de cause.
- Les événements peuvent être exportés et rapprochés du tableau de production sur un run de validation.
- Le responsable confirme que les recommandations aident l’investigation et ne masquent pas les incertitudes.
- Le DSI valide segmentation, accès, sauvegardes et journalisation avant toute connexion à des capteurs réels.

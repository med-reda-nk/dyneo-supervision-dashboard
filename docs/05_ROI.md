# Évaluation du retour sur investissement

## Principe

Évaluer le dispositif sur un pilote comparant des runs avant et après supervision. Le système doit réduire les pertes mesurées (temps de diagnostic, arrêt/attente, rebuts ou retouches) sans détériorer la sécurité, la qualité ou les conditions de travail. Le ROI ne peut pas être déduit des performances historiques TP1/TP2, car les scénarios, équipes, demandes et standards diffèrent.

## Indicateurs

| Indicateur | Formule | Unité / collecte |
|---|---|---|
| Satisfaction demande | unités conformes / demande | % par run |
| Qualité au premier passage | unités conformes / unités assemblées | % ; préciser le traitement des retouches |
| Rebut | unités rebutées / unités assemblées | % |
| Productivité par opérateur | unités conformes / (opérateurs × heures de run) | unités/h/opérateur |
| Contenu de main-d’œuvre par conforme | opérateurs × heures de run / unités conformes | h/unité |
| Coût de main-d’œuvre par conforme | coût horaire chargé par opérateur × opérateurs × heures / unités conformes | €/unité ; exclut coûts matière et investissement |
| Délai de détection | heure de première détection − heure de début estimé de l’écart | secondes/minutes |
| Délai de résolution | heure de retour à l’état maîtrisé − heure de détection | minutes |
| Temps d’investigation manager | minutes consacrées à trouver/qualifier la cause | min/run |
| Faux positifs | alertes non confirmées / alertes totales | % |
| Complétude télémétrie | événements reçus / événements attendus | % |

Les indicateurs doivent être définis avec un dénominateur explicite. « Satisfaction client » (conformes/demandés), « taux qualité » (conformes/produits) et « productivité par opérateur » mesurent des choses différentes.

## Baseline issue des documents

Le TP1 rapporte un run de 20 minutes, 6 opérateurs et une demande de 18. Son rapport suppose une unité conforme pour le calcul, malgré une note indiquant qu’aucune n’a réellement été validée. Les résultats calculés (5,56 % de demande, 0,5 unité/h/opérateur, 80 €/unité de main-d’œuvre) servent uniquement à illustrer la formule et ne doivent pas être utilisés comme baseline du ROI.

Le TP2 rapporte 13 unités conformes sur 13 assemblées, demande 16 en 20 minutes, 4 opérateurs, 247 s de contenu de travail et 40 €/h/opérateur. Les ratios calculés sont 81,25 % de satisfaction de demande, 100 % qualité au premier passage selon le compte rendu, 9,75 unités/h/opérateur, 4,10 €/unité de coût de main-d’œuvre et 6,15 min de contenu de main-d’œuvre par unité. Ces valeurs sont un point de repère pédagogique, pas une comparaison causale avec TP1.

## Modèle de coûts

**Investissement initial** = capteurs + supports/câblage + PLC/E/S ou passerelle + configuration Node-RED + intégration réseau/IT + formation + mise en service.

**Coût récurrent annuel** = maintenance/calibration + remplacement de capteurs + hébergement/serveur + support DSI + temps d’administration + licences si applicable.

**Bénéfice annuel brut** = heures d’investigation évitées × coût horaire manager + heures d’arrêt évitées × coût horaire de la ressource contrainte + rebuts/retouches évités × coût de traitement unitaire.

Éviter le double comptage : si un même arrêt est valorisé dans les heures d’arrêt et dans la production perdue, ne pas compter deux fois cette perte. Convertir les minutes en heures et séparer les coûts opérateur du coût manager.

**Bénéfice annuel net** = bénéfice annuel brut − coût récurrent annuel.

**ROI sur la période d’évaluation** = (bénéfices cumulés − coûts récurrents cumulés − investissement initial) / investissement initial × 100. Définir une période commune (par exemple 12 mois) et ne pas mélanger flux annuels et coûts de plusieurs années.

**Délai de retour simple** = investissement initial / bénéfice annuel net, si le bénéfice net est strictement positif.

Présenter deux variantes : (A) économies de temps réellement redéployées ou évitées ; (B) valeur de capacité supplémentaire seulement si la production supplémentaire peut répondre à une demande. Ne pas convertir automatiquement du temps libéré en économies de trésorerie.

## Exemple de calcul à remplacer par les mesures pilote

Exemple illustratif, sans valeur de prévision : si un système évite 12 h d’investigation annuelle à 40 €/h, 8 h d’arrêt à 40 €/h et 100 € de coûts de retouche, le bénéfice brut est 900 €/an. Avec 300 €/an de coût récurrent, le bénéfice net vaut 600 €/an. Pour un investissement initial hypothétique de 1 200 €, le retour simple est 2 ans. Ces paramètres ne proviennent pas des documents et doivent être remplacés par des mesures et devis Dyneo.

## Protocole d’évaluation

1. Mesurer au moins plusieurs runs représentatifs avant pilote ; conserver équipe, durée, mix produit, demande et standard.
2. Mesurer les mêmes indicateurs après introduction, en notant les changements de formation, d’outils, d’implantation et de standard.
3. Pour chaque incident, horodater apparition estimée, détection, diagnostic, action, retour à l’état maîtrisé et résultat qualité.
4. Comparer médianes et dispersion, pas seulement une moyenne de petit échantillon ; expliquer les écarts de contexte.
5. Mesurer taux de faux positifs, alertes manquées et disponibilité des sources avant de conclure sur le bénéfice.
6. Obtenir les coûts réels par devis et temps de mise en œuvre ; faire valider les hypothèses par finance/DSI.
7. Rédiger une décision de passage à l’échelle avec intervalle de confiance qualitatif, limites et coûts récurrents.

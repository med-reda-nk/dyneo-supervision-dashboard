# Sources, traçabilité et hypothèses

## Documents du dossier utilisés

| Source | Éléments repris |
|---|---|
| `modalités du projet MS4-2026-V0.pdf` | Besoin de supervision, ligne flexible à quatre postes, difficultés d’investigation, familles de causes, exigences de spécification, architecture, Node-RED et ROI |
| `2026 Synthèse TP1 ORIA Usine ecole_livrable N°1.pdf` | Contexte Usine École, premier run, définition des indicateurs, hypothèse de conformité clairement signalée, problèmes de standard/formation/kitting/outillage |
| `2026-2027 Synthèse TP2 ORIA Usine ecole_livrable N2.pdf` | Axes qualité et flux, takt 75 s, contenu de travail 247 s, quatre opérateurs, qualité et productivité du second run, pistes de Yamazumi |
| `A3_TP31.docx` | Causes envisagées : pièces défectueuses, ergonomie/bruit, outil de vissage, maintien des crampons, détrompeurs, formation, fatigue, standard, bacs incomplets, inversions gauche/droite ; problème de validation qualité et plan d’action évoqué |
| `Mode Opératoire Raquette.pptx` | Contrôle kitting ; appairage pied gauche/droit ; vis/types/quantités ; montage crampons et plaquette ; sens talonnière et barrette ; montage sangles ; vérifications finales |

Les rapports TP1 et TP2 sont des observations pédagogiques distinctes et ne décrivent pas un essai comparatif du système de supervision. Certaines pages du TP2 laissent les zones de Hoshin, d’implantation ou de Yamazumi sous forme d’illustrations, qui ne fournissent pas de mesures numériques exploitables dans le texte extrait. Les valeurs reprises ici sont celles explicitement lisibles dans les documents.

## Références externes officielles

- Node-RED, [documentation officielle](https://nodered.org/docs/) : runtime événementiel et guide utilisateur.
- Node-RED, [sécuriser le runtime](https://nodered.org/docs/user-guide/runtime/securing-node-red) : l’éditeur n’est pas sécurisé par défaut ; HTTPS et authentification doivent être configurés avant exposition.
- OPC Foundation, [vue d’ensemble OPC UA](https://reference.opcfoundation.org/specs/OPC-10000-1/4) : modèle d’information, de messages, de communication et de conformité pour l’échange entre équipements et systèmes.
- OASIS, [spécification MQTT 5.0](https://docs.oasis-open.org/mqtt/mqtt/v5.0/os/mqtt-v5.0-os.html) : norme MQTT et options d’authentification, autorisation et communication sécurisée.
- Union européenne, [RGPD, article 5](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=uriserv:OJ.L_.2016.119.01.0001.01.ENG) : limitation des données aux finalités nécessaires.
- CNIL, [contrôle de l’activité des personnes employées](https://cnil.fr/fr/controle-de-lactivite-des-personnes-employees) : proportionnalité et limites de la mesure de performance individuelle au travail.

Les liens justifient les choix techniques et de minimisation ; ils ne remplacent pas la validation de l’architecture par la DSI ni l’analyse RGPD applicable au dispositif déployé.

## Hypothèses à confirmer

| Hypothèse | Pourquoi elle compte | Validation prévue |
|---|---|---|
| La ligne possède exactement quatre postes et le même routage durant le futur pilote. | Définit les points de collecte. | Visite terrain / standard de ligne. |
| Les cycles sont observables par sortie de pièce ou signal de fin sans perturber le geste. | Conditionne la qualité des temps de cycle. | Chronométrage croisé et essai capteur. |
| Le seuil de 75 s représente un run TP2 seulement. | La demande varie entre TP1 (18) et TP2 (16). | Confirmer le takt cible par campagne. |
| Les opérateurs peuvent saisir un code de défaut/arrêt utile. | Capteur seul ne révèle pas la cause. | Atelier utilisateur et test de charge de saisie. |
| Node-RED et un broker local sont acceptables pour la DSI. | Détermine plateforme et protocoles. | Revue DSI, version supportée et politique de mise à jour. |
| Un historique agrégé suffit à l’objectif. | Réduit la collecte personnelle et la complexité. | Revue métier/RH/DPO si nécessaire. |
| Les actions du catalogue reflètent les standards courants. | Évite de recommander une action obsolète ou dangereuse. | Validation par responsable production et sécurité. |

## Corrections de lecture des indicateurs

- « Conforme / demande » est la satisfaction de demande ; « conforme / produit » est la qualité au premier passage. Les deux ne doivent pas être confondus.
- Le coût TP2 de 4,10 € utilise implicitement 40 €/h **par opérateur**, 4 opérateurs et 20 min de run : 40 × 4 × (20/60) / 13 ≈ 4,10 €/unité. Le rapport l’écrit sous forme 40 / 9,75, ce qui revient au même si 40 € est bien un coût horaire par opérateur.
- Au TP1, l’arithmétique 40 / 0,5 = 80 €/unité suppose également un coût de 40 €/h par opérateur et la conformité conventionnelle annoncée. Le rapport indique zéro unité réellement validée : le coût par unité conforme réel n’est donc pas calculable à partir de ce run.
- Le takt exprime le rythme de demande ; le temps de cycle est une mesure de poste. Un cycle individuel supérieur au takt peut être un indice, mais le diagnostic doit également considérer le cumul de production, le WIP, l’amont/aval et les pertes.

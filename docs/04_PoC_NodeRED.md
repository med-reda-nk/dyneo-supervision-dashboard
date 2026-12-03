# Guide du prototype Node-RED

## Ce que fait le prototype

Le flow `flows/supervision-poc.json` reçoit un événement JSON, valide les champs essentiels, conserve un historique en mémoire et applique trois règles explicites : cycle supérieur au takt, WIP à l’entrée élevé, défaut/arrêt déclaré. Les événements produisent une recommandation simple ou un diagnostic à confirmer. Le flow sert aussi une interface web légère à la racine, avec des pages de synthèse, métriques, journaux, analytics descriptives, règles, séries temporelles, maintenance et configuration. Il inclut aussi l’acquisition MQTT du Poste 1 et une séquence opérateur guidée sur quatre postes : démarrer le Poste 1, puis terminer chaque poste et démarrer le suivant avec le même bouton de transfert, jusqu’à clôturer le Poste 4. La bannière des postes affiche le temps actif ou terminé; une baisse d’une unité du compteur YOLO démarre automatiquement le cycle du Poste 1 après la première lecture de référence.

Le flow constitue une preuve de concept fonctionnelle de la chaîne événement → qualification → interface. Il inclut un broker MQTT Aedes local pour la preuve de concept, mais ne comprend pas de base persistante, authentification, TLS, système de comptes ni capteurs physiques. La configuration et l’historique restent en mémoire. Les seuils de démonstration sont modifiables depuis la page Configuration ou le nœud `Configuration démo` et ne sont pas des seuils validés Dyneo.

## Pré-requis et import

- Node-RED installé localement avec le nœud `node-red-contrib-aedes` pour le broker MQTT du PoC.
- Utiliser un port accessible uniquement depuis la machine de démonstration.
- Importer le fichier JSON depuis le menu **Import** de l’éditeur, puis **Deploy**.
- Ne pas exposer la machine à Internet ou au réseau de production sans revue DSI.

## Routes

| Méthode | Route | Résultat |
|---|---|---|
| GET | `/api/health` | `ok`, version PoC et heure serveur |
| GET | `/api/status` | Dernier événement, événements récents et résumé des alarmes |
| GET | `/api/events` | Historique mémoire (200 événements par défaut) |
| POST | `/api/event` | Valide un événement JSON et retourne `accepted`, `event` et `alerts` |
| GET | `/api/operator/state` | État, progression et derniers horodatages de la séquence opérateur |
| POST | `/api/operator/action` | Démarre la séquence, effectue un transfert poste-à-poste ou termine le Poste 4 |
| GET | `/api/config` | Seuils et version de configuration actifs |
| PUT | `/api/config` | Valide, enregistre et retourne les nouveaux seuils |
| GET | `/dashboard` | Interface web DYNEO, servie sur la même origine que les API |

La page Configuration modifie les seuils du flow en appelant `PUT /api/config`. Les plages acceptées sont : takt et cycle entre 1 et 3 600 secondes, WIP entre 1 et 1 000 pièces, historique entre 20 et 5 000 événements. Une configuration est conservée dans le contexte mémoire du flow et porte un numéro de version ; elle revient aux valeurs d’initialisation après redémarrage si aucun magasin de contexte persistant n’est configuré. La page utilise un jeu de démonstration clairement indiqué lorsque l’API Node-RED est indisponible.

La navigation comprend **Overview**, **Line metrics**, **Event logs**, **Analytics**, **Rule models**, **Time series**, **Maintenance** et **Configuration**. L’export CSV est disponible depuis Event logs. Les graphes descriptifs ne constituent pas une analyse prédictive. La page Maintenance ne remplace pas une GMAO : les heures machine, les historiques de maintenance et les ordres de travail ne font pas partie du schéma d’événement actuel.

## Exemple d’événement

```json
{
  "event_id": "demo-0001",
  "timestamp": "2026-11-03T10:15:30.250Z",
  "station_id": "ST02",
  "event_type": "cycle",
  "source": "simulator",
  "cycle_time_s": 78.2,
  "wip_in": 3
}
```

Exemple PowerShell :

```powershell
$event = @{
  event_id = 'demo-0001'
  timestamp = (Get-Date).ToUniversalTime().ToString('o')
  station_id = 'ST02'
  event_type = 'cycle'
  source = 'simulator'
  cycle_time_s = 78.2
  wip_in = 3
} | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri 'http://localhost:1880/api/event' -ContentType 'application/json' -Body $event
Invoke-RestMethod -Uri 'http://localhost:1880/api/status'
```

La réponse affiche notamment une alerte de cycle si le seuil de démonstration est dépassé. Les valeurs par défaut reprennent l’exemple TP2 : takt 75 s et alerte à plus de 75 s. Il faut choisir ensuite un seuil de cycle cible (le TP2 évoque 95 % du takt, soit 71,25 s) distinct du seuil de dépassement du takt.

## Autres scénarios

**Défaut déclaré :** `event_type: "defect"`, `defect_code: "wrong_left_right"`, `quantity: 1`. Le flow propose une vérification du kitting et de l’appairage.

**Accumulation :** `event_type: "wip"`, `wip_in: 5`. Le flow signale un niveau supérieur au seuil de démonstration.

**Cause inconnue :** `event_type: "stop"`, `stop_code: "unknown"`. Le flow propose une analyse manager/A3 sans inventer de cause racine.

## Tests manuels d’acceptation

1. `GET /api/health` retourne `ok: true`.
2. POST d’un cycle de 60 s produit une réponse acceptée sans alerte de cycle.
3. POST d’un cycle de 80 s avec `ST02` produit une alerte contenant poste, mesure et seuil.
4. POST d’un événement WIP avec cinq pièces déclenche la règle d’accumulation.
5. POST d’un défaut droite/gauche propose le contrôle kitting / appairage.
6. POST d’un JSON sans `station_id` est rejeté avec HTTP 400.
7. `GET /api/events` retourne les événements acceptés les plus récents.

## Limites et passage en pilote

Les tests ci-dessus sont des essais manuels à exécuter lors du déploiement ; le flow n’a pas été exécuté dans une instance Node-RED dans ce dossier. L’historique est volatil et sera effacé au redémarrage. Avant tout pilote réel : ajouter une persistance, une politique de rétention, authentification de l’ingestion, TLS, validation stricte des types/unités, protection anti-doublon, contrôle de fraîcheur et journal d’audit ; faire valider les seuils et le catalogue par Dyneo. La création d’un incident n’implique jamais une action automatique sur une machine.

# Architecture proposée · Raspberry Pi, MQTT et accès distant

```mermaid
flowchart LR
  subgraph Atelier["Atelier"]
    Arduino["Arduino + capteurs<br/>température · bouton"]
    Scanner["Scanner code-barres<br/>ou saisie opérateur"]
  end

  subgraph Pi["Raspberry Pi · serveur local"]
    MQTT["Broker Mosquitto<br/>MQTT local"]
    Camera["Caméra CSI / USB<br/>connectée au Pi 4"]
    CameraBridge["Service Python · Picamera2<br/>MJPEG · API YOLO"]
    Vision["Traitement d’image<br/>OpenCV / modèle validé"]
    NR["Node-RED<br/>ingestion · règles · API"]
    App["Dashboard web<br/>indicateurs · journaux · réglages"]
    DB[("Historique local")]
    Proxy["Nginx · même origine<br/>dashboard + API + caméra"]

    MQTT --> NR
    Camera --> CameraBridge
    CameraBridge -->|"/camera/stream · même origine"| App
    Camera -->|"images locales"| Vision
    Vision -->|"résultat de détection"| MQTT
    NR --> App
    NR --> DB
    Proxy -->|"dashboard"| App
    Proxy -->|"/api/*"| NR
  end

  Users["Utilisateurs autorisés"]
  Tailscale["Tailscale Serve<br/>HTTPS · réseau privé"]

  Arduino -->|"mesures MQTT"| MQTT
  Scanner --> App
  Users --> Tailscale --> Proxy

  classDef current fill:#eee9f4,stroke:#76266d,color:#25212a,stroke-width:1.5px;
  classDef proposed fill:#fff3df,stroke:#e79517,color:#45351f,stroke-width:1.5px;
  class NR,App,CameraBridge current;
  class Arduino,Scanner,Camera,MQTT,Vision,DB,Proxy,Users,Tailscale proposed;
```

## Fonctionnement

1. L’Arduino publie ses mesures sur le broker MQTT local. Node-RED s’abonne aux topics, valide les messages et met à jour le dashboard. Si la carte Arduino n’a pas de Wi-Fi ou d’Ethernet, elle peut envoyer les données au Raspberry Pi par USB/série, qui les publie ensuite sur MQTT.
2. La caméra CSI/USB est un composant raccordé au Raspberry Pi 4. Un service local expose son aperçu au dashboard sur `/camera/stream` (même origine) et envoie ses images au traitement local du Pi. Le service d’image publie seulement un résultat structuré — par exemple `défaut détecté`, poste et horodatage — sur MQTT. Ne pas transporter les images brutes dans MQTT.
3. Le dashboard et Node-RED tournent sur le Raspberry Pi. Une base locale conserve l’historique au-delà du redémarrage ; le stockage mémoire du PoC actuel ne suffit pas à cet usage.
4. Tailscale Serve donne accès à l’application aux personnes membres du tailnet et connectées à Tailscale. Cela ne rend pas le site public sur Internet.

## Points de vigilance

- **Le logiciel actuel n’est pas encore déployé sur Raspberry Pi.** Le flow Node-RED et le dashboard existent dans le projet ; MQTT, la caméra, le stockage durable et Tailscale restent des extensions à installer et configurer.
- **Protéger l’éditeur Node-RED.** Ne pas publier directement le port complet du runtime sans sécuriser l’administration : utiliser une authentification et, idéalement, un reverse proxy qui n’expose que le dashboard et l’API nécessaires.
- **Sécuriser MQTT.** Utiliser des comptes et des ACL par topic, désactiver les connexions anonymes et garder le broker sur le réseau local. Ne pas exposer le port MQTT au public.
- **Valider la vision avant d’en faire une décision qualité.** La caméra n’est pas dans la liste de matériel du sujet de TP. Prévoir une position et un éclairage constants, un jeu d’images représentatif et une validation humaine des détections. Les photos de la liste de défauts servent de références, pas à elles seules de jeu d’entraînement validé.
- **Le matériel compte.** Les performances de traitement d’image dépendent du modèle de Raspberry Pi et de la complexité du traitement ; ces deux éléments ne sont pas précisés.
- **Les données existantes sont pédagogiques.** Le classeur contient des scénarios synthétiques, pas des résultats mesurés sur la ligne. Le niveau sonore et le rythme cardiaque ne sont pas retenus : les capteurs correspondants ne figurent pas dans le matériel du TP.

## État des composants

| Composant | État |
|---|---|
| Flow Node-RED et dashboard web | Présents dans le projet ; historique et réglages encore en mémoire |
| Raspberry Pi comme serveur | Déploiement proposé |
| Broker MQTT et publication Arduino | À installer et intégrer ; vérifier la connectivité réseau de la carte |
| Caméra et traitement d’image | Extension à cadrer, instrumenter et valider |
| Base locale persistante | À choisir et intégrer |
| Tailscale Serve | À installer ; accès réservé aux membres autorisés du tailnet |

**Sources du projet :** les documents pédagogiques d’origine restent dans le dossier de travail et ne sont pas redistribués dans ce dépôt public. Flow d’installation : [raspberry-pi.json](../flows/raspberry-pi.json).

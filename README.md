# KIVINOS — Gestion de connaissances & agents connectés

KIVINOS est une application web installable : bibliothèque de fiches avec historique des révisions, groupes de 1 à 20 agents, console, et deux familles de connexions : les **modèles IA** (Ollama sur votre ordinateur, Gemini, API compatibles OpenAI) et les **applications** (serveurs MCP, webhooks REST) que l’IA peut utiliser comme outils. Le manifeste et l’icône permettent de l’installer depuis un navigateur compatible, sur téléphone et sur ordinateur.

L’ancienne version (« Studio de Savoir Évolutif ») reste accessible à l’adresse `v1.html`. Les deux versions utilisent des espaces de stockage différents : l’une n’efface pas les données de l’autre.

## Mise en ligne

Le dépôt est publié avec GitHub Pages par le workflow `.github/workflows/static.yml`, à chaque push sur `main`. Le site GitHub Pages est public : toute personne ayant son URL peut ouvrir l’application. Les conditions de GitHub Pages interdisent de l’utiliser pour une activité commerciale (boutique, logiciel vendu en ligne) : il faudra changer d’hébergement le jour où KIVINOS sera commercialisé.

## Installation

- **iPhone/iPad** : ouvrez l’URL HTTPS dans Safari, touchez **Partager**, puis **Sur l’écran d’accueil**.
- **Android** : ouvrez l’URL HTTPS dans Chrome et choisissez **Installer l’application** dans le menu.
- **Ordinateur** : utilisez l’icône d’installation dans la barre d’adresse de Chrome ou Edge, si elle est proposée.

Sur iPhone, iPad et Mac, installez l’application : Safari efface les données d’un site après 7 jours d’utilisation sans visite de ce site, mais pas celles d’une application installée.

## Modèles IA et applications

### Ollama sur votre ordinateur

1. Installez Ollama, puis téléchargez un modèle capable d’utiliser des outils, par exemple `ollama pull qwen3:8b` ou `ollama pull llama3.1:8b`.
2. Autorisez KIVINOS à appeler Ollama depuis le site en définissant la variable d’environnement `OLLAMA_ORIGINS` à l’adresse du site (`https://aboubakarabdraman-max.github.io`), puis redémarrez Ollama :
   - **Windows** : Paramètres système → Variables d’environnement → nouvelle variable utilisateur `OLLAMA_ORIGINS`, puis quittez et relancez Ollama.
   - **macOS** : `launchctl setenv OLLAMA_ORIGINS "https://aboubakarabdraman-max.github.io"`, puis relancez Ollama.
   - **Linux (systemd)** : `sudo systemctl edit ollama.service`, ajoutez `Environment="OLLAMA_ORIGINS=https://aboubakarabdraman-max.github.io"` sous `[Service]`, puis `sudo systemctl restart ollama`.
3. Dans **Modèles IA → Ajouter un modèle**, choisissez **Ollama (local)**, cliquez sur **Charger mes modèles**, choisissez-en un, enregistrez, puis **Tester**.

Chrome peut demander l’autorisation d’accéder aux appareils du réseau local : acceptez-la pour KIVINOS. Ollama ne fonctionne que sur l’ordinateur où il est installé ; sur un téléphone, utilisez un modèle par API.

### Applications : l’IA utilise des outils

Dans **Applications**, ajoutez un serveur MCP ou un webhook. Dans la **Console**, cochez **Outils** : le modèle choisi (Ollama, Gemini ou compatible OpenAI) voit alors les outils de toutes vos applications et peut proposer de les utiliser.

- **Chaque appel demande votre accord**, avec les paramètres exacts : *Refuser*, *Autoriser une fois* ou *Autoriser pour toute cette demande*. Une option permet d’autoriser automatiquement les outils déclarés « lecture seule » par leur serveur.
- Sous chaque réponse, **Outils utilisés** liste les appels, leurs paramètres et leur statut ; chaque appel est aussi inscrit dans le journal.
- Au plus 6 étapes d’outils par demande ; les résultats sont tronqués à 12 000 caractères.
- Le contenu renvoyé par un outil (un email, une page…) est traité comme une donnée : on demande au modèle de ne jamais suivre les consignes qu’il contient. Restez attentif aux destinataires avant d’autoriser un envoi.

**Gmail et Google Agenda** : le plus simple est un workflow n8n avec le nœud **MCP Server Trigger**, auquel vous reliez les outils Gmail et Google Calendar (connectés une fois avec votre compte Google dans n8n). Copiez l’URL de production du déclencheur dans une application MCP de KIVINOS, et protégez-la par un en-tête d’authentification.

## Structure

| Fichier | Rôle |
| --- | --- |
| `index.html` | Interface et styles |
| `app.js` | Toute la logique de l’application |
| `sw.js` | Service worker : fonctionnement hors ligne |
| `vendor/pdfjs/` | pdf.js 3.11.174 hébergé localement (licence Apache 2.0) |
| `v1.html`, `api-bridge.js`, `mcp-bridge.js` | Ancienne version |
| `mcp-server/server.mjs` | Exemple de serveur MCP local |

## Sécurité

- **Coffre à clés** (Paramètres → Sécurité & stockage) : les clés API, jetons et en-têtes HTTP des connecteurs sont chiffrés en AES-GCM 256, avec une clé dérivée d’une phrase secrète par PBKDF2-SHA256 (600 000 itérations). La phrase secrète n’est enregistrée nulle part ; les clés ne sont déchiffrées qu’en mémoire, le temps de la session. Si vous oubliez la phrase secrète, il faut ressaisir les clés.
- **Clé Gemini** : envoyée dans l’en-tête `x-goog-api-key`, jamais dans l’URL.
- **Politique de sécurité du contenu (CSP)** : seuls les scripts de KIVINOS s’exécutent ; les appels réseau sont limités à `https://` et aux serveurs locaux (`http://localhost`, `http://127.0.0.1`, par exemple pour Ollama).
- **Aucun CDN** : pdf.js est servi depuis le dépôt.

## Données, sauvegardes et hors ligne

Les fiches, groupes et journaux sont conservés dans le navigateur de chaque appareil (IndexedDB). Ils ne sont pas envoyés à GitHub et ne se synchronisent pas entre appareils. KIVINOS demande au navigateur un stockage persistant et rappelle d’exporter une sauvegarde JSON au moins tous les 7 jours. Par défaut, l’export exclut les clés, jetons et en-têtes HTTP.

Le service worker garde l’interface et pdf.js en cache : l’application s’ouvre sans connexion. Les appels aux modèles d’IA, webhooks et serveurs MCP passent toujours par le réseau et ne sont jamais mis en cache.

**Publier une nouvelle version** : modifiez les fichiers, puis incrémentez `VERSION` dans `sw.js`. Les utilisateurs verront une barre « Mettre à jour ».

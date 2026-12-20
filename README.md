# KIVINOS — Gestion de connaissances & agents connectés

KIVINOS est une application web installable : bibliothèque de fiches avec historique des révisions, groupes de 1 à 20 agents, console, et connecteurs réels (Gemini, API compatibles OpenAI, Webhook REST, serveurs MCP). Le manifeste et l’icône permettent de l’installer depuis un navigateur compatible, sur téléphone et sur ordinateur.

L’ancienne version (« Studio de Savoir Évolutif ») reste accessible à l’adresse `v1.html`. Les deux versions utilisent des espaces de stockage différents : l’une n’efface pas les données de l’autre.

## Mise en ligne

Le dépôt est publié avec GitHub Pages par le workflow `.github/workflows/static.yml`, à chaque push sur `main`. Le site GitHub Pages est public : toute personne ayant son URL peut ouvrir l’application. Les conditions de GitHub Pages interdisent de l’utiliser pour une activité commerciale (boutique, logiciel vendu en ligne) : il faudra changer d’hébergement le jour où KIVINOS sera commercialisé.

## Installation

- **iPhone/iPad** : ouvrez l’URL HTTPS dans Safari, touchez **Partager**, puis **Sur l’écran d’accueil**.
- **Android** : ouvrez l’URL HTTPS dans Chrome et choisissez **Installer l’application** dans le menu.
- **Ordinateur** : utilisez l’icône d’installation dans la barre d’adresse de Chrome ou Edge, si elle est proposée.

Sur iPhone, iPad et Mac, installez l’application : Safari efface les données d’un site après 7 jours d’utilisation sans visite de ce site, mais pas celles d’une application installée.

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

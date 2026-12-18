# KIVINOS — Studio de Savoir Évolutif

KIVINOS est une application web installable. Le manifeste et l’icône du site permettent son installation depuis un navigateur compatible sur téléphone et ordinateur.

## Mise en ligne

Le dépôt doit être publié avec GitHub Pages pour obtenir une adresse HTTPS. Dans **Settings → Pages**, configurez la source de publication selon les options disponibles pour le dépôt. Le site GitHub Pages est public : toute personne ayant son URL peut ouvrir l’application, même si le dépôt source reste privé. N’activez pas Pages sans vouloir rendre l’application accessible publiquement.

## Installation

- **iPhone/iPad** : ouvrez l’URL HTTPS dans Safari, touchez **Partager**, puis **Sur l’écran d’accueil**.
- **Android** : ouvrez l’URL HTTPS dans Chrome et choisissez **Installer l’application** dans le menu.
- **Ordinateur** : utilisez l’icône d’installation dans la barre d’adresse de Chrome ou Edge, si elle est proposée.

Tailwind CSS et les polices sont chargés depuis des CDN. PDF.js et jsPDF ne sont chargés que lorsque l’extraction ou l’export PDF est demandé.

## Console IA

La **Console IA** propose Gemini, Ollama, les fournisseurs compatibles OpenAI (OpenAI, OpenRouter et Groq) et les quatre algorithmes locaux. Les clés des fournisseurs compatibles et les URL de Webhook/MCP sont conservées dans le stockage local du navigateur; elles ne sont pas incluses dans l’historique ni les exports de la Console. Les appels aux fournisseurs externes nécessitent une connexion Internet et les clés configurées dans **Paramètres → Cerveau IA**.

## Données et chiffrement

Les fiches et journaux sont conservés dans le stockage local du navigateur de chaque appareil. Ils ne sont pas envoyés à GitHub Pages et ne se synchronisent pas automatiquement entre appareils. Exportez puis importez un pack `.kvenc` pour déplacer une sauvegarde.

L’export AES-GCM requiert HTTPS et une phrase secrète définie par l’utilisateur; KIVINOS n’en fournit pas par défaut. Gardez cette phrase secrète en lieu sûr. Les exports Drive/MEGA sont des fichiers à téléverser manuellement, pas des intégrations de synchronisation.

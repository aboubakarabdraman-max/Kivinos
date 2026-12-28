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

1. Installez Ollama, puis téléchargez un modèle capable d’utiliser des outils, par exemple `ollama pull qwen3:4b` (2,5 Go).
2. Autorisez KIVINOS à appeler Ollama depuis le site en définissant la variable d’environnement `OLLAMA_ORIGINS` à l’adresse du site (`https://aboubakarabdraman-max.github.io`), puis redémarrez Ollama :
   - **Windows** : Paramètres système → Variables d’environnement → nouvelle variable utilisateur `OLLAMA_ORIGINS`, puis quittez Ollama (icône près de l’horloge) et relancez-le.
   - **macOS** : `launchctl setenv OLLAMA_ORIGINS "https://aboubakarabdraman-max.github.io"`, puis relancez Ollama.
   - **Linux (systemd)** : `sudo systemctl edit ollama.service`, ajoutez `Environment="OLLAMA_ORIGINS=https://aboubakarabdraman-max.github.io"` sous `[Service]`, puis `sudo systemctl restart ollama`.
3. Dans **Modèles IA → Ajouter un modèle**, choisissez **Ollama (local)** et cliquez sur **Détecter les modèles installés** : chaque modèle s’affiche avec sa taille et ses capacités (*outils*, *réflexion*). Choisissez-en un marqué *outils*, enregistrez, puis **Tester réellement**.

KIVINOS parle à Ollama par son API native (`/api/chat`), ce qui permet deux réglages par modèle :

- **Mémoire de contexte** (8 192 jetons par défaut). Sans réglage, Ollama s’arrête à 4 096 jetons sur un ordinateur avec moins de 24 Go de mémoire graphique et coupe le reste sans prévenir : les outils et leurs résultats n’y tiendraient pas. Plus de mémoire demande plus de RAM.
- **Réflexion avant de répondre** (désactivée par défaut). Avec qwen3, elle donne des réponses plus réfléchies, mais beaucoup plus lentes sans carte graphique.

Chrome peut demander l’autorisation d’accéder aux appareils du réseau local : acceptez-la pour KIVINOS. Ollama ne fonctionne que sur l’ordinateur où il est installé ; sur un téléphone, utilisez un modèle par API.

**Grok (xAI)** : Modèles IA → Ajouter un modèle → type « Grok (xAI) ». L’adresse est `https://api.x.ai/v1` (l’adresse `api.grok.com` refuse les appels depuis un site web) et le modèle proposé est `grok-4.7`. Il suffit de coller la clé xAI (elle commence par `xai-`). Chaque demande consomme des crédits du compte xAI.

Depuis la v2.3.2, KIVINOS refuse d’enregistrer un modèle Ollama sans nom de modèle (le bouton « Détecter les modèles installés » le remplit), signale sur sa carte un modèle déjà enregistré sans nom, et prévient sur téléphone ou tablette qu’Ollama sur `localhost` n’est pas joignable, avec un bouton pour ajouter Gemini à la place.

### Applications : l’IA utilise des outils

Dans **Applications**, ajoutez un serveur MCP ou un webhook. Dans la **Console**, cochez **Outils** : le modèle choisi (Ollama, Gemini ou compatible OpenAI) voit alors les outils de toutes vos applications et peut proposer de les utiliser.

- **Chaque appel demande votre accord**, avec les paramètres exacts : *Refuser*, *Autoriser une fois* ou *Autoriser cet outil pour cette demande*. Ce dernier choix ne vaut que pour l’outil affiché : autoriser une recherche n’autorise pas un envoi d’email. Une option permet d’autoriser automatiquement les outils déclarés « lecture seule » (par le serveur MCP, ou par vous pour un webhook).
- Pour un webhook, le champ **Ce que fait cette application** est le seul texte que l’IA lit pour décider quand l’utiliser : décrivez-y précisément le texte attendu.
- Sous chaque réponse, **Outils utilisés** liste les appels, leurs paramètres et leur statut ; chaque appel est aussi inscrit dans le journal.
- Au plus 6 étapes d’outils par demande ; les résultats sont tronqués à 12 000 caractères.
- Le contenu renvoyé par un outil (un email, une page…) est traité comme une donnée : on demande au modèle de ne jamais suivre les consignes qu’il contient. Restez attentif aux destinataires avant d’autoriser un envoi.

**Adresse n8n.** Il faut l’URL de production du nœud (elle contient `/mcp/` ou `/webhook/`), pas l’adresse de la page n8n. KIVINOS refuse l’adresse d’une page, remplace une URL de test MCP par celle de production, et explique quoi vérifier si n8n ne répond pas (workflow non publié, jeton manquant…).

**Transports MCP.** KIVINOS essaie d’abord le transport HTTP diffusable. Si le serveur exige une session mais cache au navigateur l’en-tête `Mcp-Session-Id` (pas d’`Access-Control-Expose-Headers`), comme le nœud n8n « MCP Server Trigger », KIVINOS passe automatiquement au transport SSE, où l’identifiant de session voyage dans l’adresse. L’adresse d’envoi annoncée par un serveur SSE doit être sur le même serveur : sinon, KIVINOS refuse, pour ne pas envoyer votre jeton ailleurs.

### Piloter une application

**Applications → Piloter** envoie une demande directement à une application reliée, sans passer par un modèle IA.

- Choisissez l’application et l’action. KIVINOS construit le formulaire à partir de ce que l’outil annonce (texte, nombre, date, choix, oui/non, liste) et refuse d’envoyer si un champ obligatoire est vide.
- **Suivi des demandes** affiche l’état, la durée et la réponse. Plusieurs demandes peuvent tourner en même temps ; gardez KIVINOS ouvert jusqu’à la réponse. Une demande coupée par la fermeture de la page est marquée « Interrompu » : l’application a pu l’exécuter quand même.
- Chaque réponse peut devenir une fiche ou partir vers une autre application. **Reprendre** remplit de nouveau le formulaire, sans rien envoyer.
- **Garder comme raccourci** prépare un bouton pour une demande fréquente. Les raccourcis font partie de la sauvegarde, pas le suivi.
- **Laisser l’IA choisir** (si un modèle est configuré) : l’IA choisit l’application et l’action, avec votre accord avant chaque appel.
- Une action que son serveur déclare destructive, ou qui écrit dans un dossier, demande une confirmation.

Pour ajouter une action plus tard, branchez un outil sur le nœud « MCP Server Trigger » de n8n, publiez, puis cliquez sur **Tester réellement** : l’action apparaît avec son formulaire. Le suivi (50 demandes au plus) est conservé dans une petite base du navigateur à part, `kivinos_pilotage_v1`.

### Dossier de l’ordinateur

Dans **Applications → Ajouter une application → Dossier de l’ordinateur**, choisissez un dossier (Chrome ou Edge sur ordinateur). L’IA reçoit alors des outils pour **lister**, **chercher** (par nom, dans les sous-dossiers) et **lire** les fichiers texte et PDF de ce dossier, et, si vous cochez la case, pour **créer ou remplacer** des fichiers `.txt`, `.md`, `.csv`, `.json` ou `.html`, toujours avec votre accord.

- KIVINOS n’a accès qu’au dossier choisi : les chemins avec `..` ou un chemin complet du disque sont refusés.
- L’accès au dossier est conservé dans une petite base du navigateur à part (`kivinos_dossiers_v1`) ; la bibliothèque n’est pas modifiée. Chrome peut redemander l’autorisation à la visite suivante : cliquez sur « Tester réellement » sur la carte, puis « Autoriser à chaque visite ».
- Le bouton **Sauvegarder KIVINOS ici** écrit dans ce dossier la même sauvegarde que l’export sans clés.

### Gmail et Google Agenda avec n8n installé chez vous

L’essai de n8n Cloud dure 14 jours. L’édition Community, installée sur votre ordinateur, est gratuite et sans limite de durée. Depuis n8n 3.0, elle s’installe avec Docker :

1. Installez Docker Desktop. Dans un terminal (sous Windows : dans WSL, avec l’intégration WSL 2 de Docker Desktop activée) : `curl -fsSL https://get.n8n.io | sh`. n8n s’ouvre sur `http://localhost:5678`. Pour l’arrêter : `docker compose -f ./n8n/compose.yml down` ; pour le relancer : `docker compose -f ./n8n/compose.yml up -d`.
2. Créez un workflow avec le nœud **MCP Server Trigger**, authentification **Bearer auth** (un jeton que vous inventez).
3. Branchez-y **Gmail Tool**, **Google Calendar Tool**, etc.
4. Publiez le workflow et copiez son URL de production (`http://localhost:5678/mcp/…`).
5. Dans KIVINOS : **Applications → Ajouter une application → Serveur MCP**, collez l’URL et le jeton, transport **Automatique**, puis **Tester réellement**.

Pour relier votre compte Google, n8n installé chez vous a besoin de son propre identifiant OAuth, gratuit, créé dans Google Cloud Console, avec l’adresse de retour `http://localhost:5678/rest/oauth2-credential/callback`. Tant que l’application Google reste en mode « Test », Google révoque l’accès au bout de 7 jours : il faut alors reconnecter le compte dans n8n.

### Recherche d’études avec un agent n8n

Un agent n8n fait la recherche secondaire : il cherche des études d’experts et des rapports déjà publiés dans HAL, Crossref, la Banque mondiale et le web, lit les meilleurs, et renvoie une fiche en français où chaque fait porte sa source. Un workflow n8n « MCP Server Trigger » expose cet agent à KIVINOS par l’outil `recherche_documentaire`.

1. Le workflow n8n « KIVINOS — Recherche d’études (agent) » contient l’agent. Il utilise les crédits n8n pour son modèle IA : aucun identifiant à créer. Il n’a pas d’adresse publique, seul un autre de vos workflows peut l’appeler.
2. Le workflow « KIVINOS — Outils en ligne (MCP) » l’expose par l’outil `recherche_documentaire`.
3. Dans KIVINOS : **Mes applications**, puis **Tester réellement** sur la carte n8n pour recharger la liste des actions.
4. **Piloter**, action « Recherche documentaire », écrivez la question, puis **Envoyer la demande** (3 minutes au plus). Avec un modèle IA, vous pouvez aussi choisir **Mode : Recherche d’études** dans la **Console** : il lance l’agent après votre accord.
5. **Créer une fiche** range le résultat dans la bibliothèque et remplit le champ « Sources » avec les adresses citées.

Chaque recherche consomme des crédits n8n (modèle, recherche web, lecture de pages). La question est envoyée à des sites externes : n’y mettez pas d’information personnelle. Vérifiez toujours les sources importantes : un agent peut mal résumer une étude.

## Structure

| Fichier | Rôle |
| --- | --- |
| `index.html` | Interface et styles |
| `app.js` | Toute la logique de l’application |
| `sw.js` | Service worker : fonctionnement hors ligne |
| `vendor/pdfjs/` | pdf.js 3.11.174 hébergé localement (licence Apache 2.0) |
| `vendor/v1/` | Styles compilés et jsPDF 4.2.1, utilisés seulement par `v1.html` |
| `v1.html`, `api-bridge.js`, `mcp-bridge.js` | Ancienne version |
| `mcp-server/server.mjs` | Exemple de serveur MCP local |

## Armoires de la bibliothèque

**Bibliothèque → Armoires** range les informations par secteur (l’armoire), puis par rayon (entreprises, clients, fournisseurs, problèmes, événements, études et savoirs), puis par livre (une entreprise, un problème…). Chaque livre affiche ses informations dans un tableau : type (fait, déduction, idée à tester), état (à vérifier, vérifié, rejeté), intérêt sur 10, date, et le détail avec ses sources. La page d’une entreprise montre 20 cases : 12 éléments d’étude (demande, concurrence, obstacles, offre, PESTEL, fournisseurs, distribution, prix, taille du marché, tendances, SWOT et 4P, hypothèses) qui s’ouvrent sur leurs questions et leurs réponses, et 8 cases seulement affichées. Chaque élément a son tableau de bord, dessiné à partir des chiffres des réponses (une ligne par chiffre : `Nom : valeur | ancienne valeur`) : répartition, balance des négociations, boussole PESTEL, cercles TAM/SAM/SOM, saisons, SWOT… Rien n’est dessiné sans chiffres. Avec une ancienne valeur, l’entreprise est montrée en hausse ou en baisse. « Voir un exemple » ouvre une entreprise inventée, jamais enregistrée. Un résultat reçu dans **Applications → Piloter** se range avec le bouton « Ranger dans une armoire ». Les données vivent dans une base séparée (`kivinos_armoires_v1`) et sont incluses dans les sauvegardes.

## Outils d’études

L’onglet **Outils d’études** de la bibliothèque suit les sites qui regroupent des études déjà faites par des experts (HAL, Europe PMC, Banque mondiale, etc.). Un seul site est traité à la fois, jour par jour ; quand il est fini, le suivant commence.

- **Équipe n8n** : part d’aujourd’hui et remonte vers 2020, seule, si son workflow est publié.
- **Équipe Claude** : part de 2020 et avance, quand on l’appelle. Elle reprend ce que n8n a raté.
- **Recevoir les nouveaux savoirs** appelle l’outil MCP `lire_savoirs` de n8n (lecture seule) et range chaque savoir dans le rayon « Études et savoirs » de son secteur. Un savoir modifié dans KIVINOS n’est jamais remplacé.

Un savoir « à vérifier » reste une piste : lisez la remarque du vérificateur et l’étude d’origine avant de décider.

## Sécurité

- **Coffre à clés** (Paramètres → Sécurité & stockage) : les clés API, jetons et en-têtes HTTP des connecteurs sont chiffrés en AES-GCM 256, avec une clé dérivée d’une phrase secrète par PBKDF2-SHA256 (600 000 itérations). La phrase secrète n’est enregistrée nulle part ; les clés ne sont déchiffrées qu’en mémoire, le temps de la session. Si vous oubliez la phrase secrète, il faut ressaisir les clés. Le coffre se verrouille seul après 15 minutes sans activité (réglable).
- **Clé Gemini** : envoyée dans l’en-tête `x-goog-api-key`, jamais dans l’URL.
- **Politique de sécurité du contenu (CSP)** : seuls les scripts de KIVINOS s’exécutent ; les appels réseau sont limités à `https://` et aux serveurs locaux (`http://localhost`, `http://127.0.0.1`, par exemple pour Ollama).
- **Aucun script venu d’un autre site** : pdf.js, jsPDF et les styles sont servis depuis le dépôt, y compris pour `v1.html`. Cette page partage l’adresse, donc le stockage, de la nouvelle version : un script étranger chargé là aurait pu lire les clés de KIVINOS. Elle garde seulement les polices de Google Fonts, et sa CSP autorise les scripts intégrés à la page, dont son code dépend.
- **Import de sauvegarde** : un connecteur importé ne reprend les clés déjà enregistrées que si son adresse est inchangée, et il ne peut pas se déclarer « lecture seule » lui-même. N’importez que vos propres sauvegardes.
- **Liens** : dans les réponses et les fiches, seuls les liens `http(s)` sont cliquables, et le vrai site est affiché à côté du texte du lien.
- **Cadres** : KIVINOS refuse de s’afficher à l’intérieur d’un autre site.
- **Serveurs MCP en ligne** : KIVINOS signale ceux qui répondent sans jeton. Toute personne qui en connaît l’adresse pourrait les utiliser, et consommer vos crédits.
- **`mcp-server/server.mjs`** : écoute seulement sur l’ordinateur (`127.0.0.1`), exige un jeton (tiré au sort si `KIVINOS_MCP_TOKEN` n’est pas défini) et n’accepte que les sites listés dans `KIVINOS_MCP_ORIGINS`.

## Données, sauvegardes et hors ligne

Les fiches, groupes et journaux sont conservés dans le navigateur de chaque appareil (IndexedDB). Ils ne sont pas envoyés à GitHub et ne se synchronisent pas entre appareils. KIVINOS demande au navigateur un stockage persistant et rappelle d’exporter une sauvegarde JSON au moins tous les 7 jours. Par défaut, l’export exclut les clés, jetons et en-têtes HTTP.

Le service worker garde l’interface et pdf.js en cache : l’application s’ouvre sans connexion. Les appels aux modèles d’IA, webhooks et serveurs MCP passent toujours par le réseau et ne sont jamais mis en cache.

**Publier une nouvelle version** : modifiez les fichiers, puis incrémentez `VERSION` dans `sw.js`. Les utilisateurs verront une barre « Mettre à jour ».

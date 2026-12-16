# KIVINOS — Studio de Savoir Évolutif

KIVINOS est une application web installable. Le manifeste et l’icône du site permettent son installation depuis un navigateur compatible sur téléphone et ordinateur.

## Mise en ligne

Le dépôt doit être publié avec GitHub Pages pour obtenir une adresse HTTPS. Dans **Settings → Pages**, configurez la source de publication selon les options disponibles pour le dépôt. Le site GitHub Pages est public : toute personne ayant son URL peut ouvrir l’application, même si le dépôt source reste privé. N’activez pas Pages sans vouloir rendre l’application accessible publiquement.

## Installation

- **iPhone/iPad** : ouvrez l’URL HTTPS dans Safari, touchez **Partager**, puis **Sur l’écran d’accueil**.
- **Android** : ouvrez l’URL HTTPS dans Chrome et choisissez **Installer l’application** dans le menu.
- **Ordinateur** : utilisez l’icône d’installation dans la barre d’adresse de Chrome ou Edge, si elle est proposée.

Tailwind CSS, les polices et PDF.js sont chargés depuis des CDN; une connexion internet est nécessaire à ces services.

## Données et chiffrement

Les fiches et journaux sont conservés dans le stockage local du navigateur de chaque appareil. Ils ne sont pas envoyés à GitHub Pages et ne se synchronisent pas automatiquement entre appareils. Exportez puis importez un pack `.kvenc` pour déplacer une sauvegarde.

L’export AES-GCM requiert HTTPS et une phrase secrète définie par l’utilisateur; KIVINOS n’en fournit pas par défaut. Gardez cette phrase secrète en lieu sûr. Les exports Drive/MEGA sont des fichiers à téléverser manuellement, pas des intégrations de synchronisation.

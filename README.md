# VoiceStudio partagé — préparation privée

Ce dépôt conserve les voix et réglages retenus pour une future distribution autonome de VoiceStudio. **Lucy (eng) et John (eng) sont validés.** Les douze autres emplacements attendent les prochains échantillons.

Le dépôt contient les références vocales, les paramètres, les prises acceptées et leurs segments bruts. Il ne contient pas l’installation personnelle de l’auteur, ses projets ou sa base de données. À ce stade, **ce catalogue n’est pas encore une distribution installable complète de VoiceStudio**.

## Voix retenues

| Voix | Langue | Profil | Essai continu accepté |
|---|---|---|---|
| Lucy (eng) | Anglais, femme | [Réglages validés](voix/Lucy_v1/reglages_valides.json) | [61,2 secondes](voix/Lucy_v1/une_minute/Lucy_une_minute.mp3) |
| John (eng) | Anglais, homme | [Réglages validés](voix/John_v1/reglages_valides.json) | [59,29 secondes](voix/John_v1/essai/John_une_minute.mp3) |

Chaque voix possède huit références : neutre, curiosité, réflexion, surprise, confusion, correction, satisfaction et amusement. Curiosité, réflexion et satisfaction ont été acceptées sur les passages continus. Les autres références sont conservées sans prétendre avoir reçu cette même validation.

Les fichiers MP3 sont téléchargeables depuis leur page GitHub. Les enregistrements et leurs références se lisent également après clonage avec un lecteur audio local.

## Cloner et contrôler le catalogue

```sh
git clone https://github.com/RemiDev-cell/VoiceStudio-partage.git
cd VoiceStudio-partage
python scripts/verifier_catalogue.py
```

Le dépôt étant privé, le compte GitHub utilisé doit y avoir accès. Sur les systèmes où Python se nomme `python3`, utiliser `python3` à la place de `python`. Le contrôle du catalogue utilise uniquement la bibliothèque standard : il n’installe rien et ne télécharge aucun modèle.

## Ce qui doit être reproduit

Le moteur des essais est **Chatterbox Multilingual V3**, avec `exaggeration=0.4`, `cfg_weight=0.35`, `temperature=0.65` et graine de base `20261204`. Le modèle et les versions de l’environnement source sont documentés dans chaque fichier `provenance_moteur.json`.

Une référence expressive est choisie par réplique. Le modèle ne combine pas automatiquement les huit références et n’a pas été réentraîné. La référence neutre reste celle du profil par défaut. L’intégration du choix d’expression dans l’interface de la future version de VoiceStudio reste à réaliser ; le format de profil natif seul stocke une référence par défaut.

Les raccords utilisent un ajustement de gain constant par segment, un retrait prudent du silence extérieur, de courtes pauses et des fondus de 4 ms. Les gains sont à **recalculer pour tout nouveau texte** : les gains des prises acceptées ne sont pas universels. Ne pas ajouter de souffle, de fond sonore ou de modification de tempo pour reproduire les essais.

Les fichiers d’origine, les copies de travail et les audios acceptés sont conservés sans changement sonore. Les paramètres et empreintes permettent de comparer toute évolution. Une régénération peut varier selon le matériel et les dépendances ; les prises acceptées restent la référence d’écoute.

## Reprise par un agent IA

Lire [AGENTS.md](AGENTS.md), puis [le plan d’intégration](docs/PLAN_INTEGRATION.md). `catalogue_voix.json` indique les voix acceptées et les emplacements encore en attente. `projet.json` conserve les références des dépôts et du modèle utilisés pour les essais.

La future installation devra diagnostiquer Windows, macOS ou Linux, l’architecture, la mémoire, le GPU et l’espace disponible **avant d’installer des dépendances ou de télécharger des modèles**. Si la reproduction prévue n’est pas possible, expliquer les différences et attendre le choix du collègue avant d’installer une solution adaptée.

## État du projet

- Deux voix anglaises acceptées ; douze emplacements encore en attente.
- Catalogue versionné, références et audios acceptés conservés.
- Installateur portable, intégration complète à VoiceStudio et qualification sur machines destinataires : à réaliser.
- L’ancienne sélection de voix de catalogue est mise de côté.

Voir [LICENSES.md](LICENSES.md) pour distinguer les licences des moteurs et les droits des références vocales.

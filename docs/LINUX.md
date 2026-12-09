# Installer sous Linux

Le support Linux est disponible dans la branche `main`. La dernière archive publiée, 1.0.0-rc.3, conserve son contenu Windows/Mac ; pour Linux, cloner le dépôt ou télécharger **Code → Download ZIP** sur `main`.

## Machine et prérequis

Linux **x86_64** avec **glibc 2.28 ou ultérieur**, par exemple une distribution Ubuntu récente. Les dépendances, le démarrage et une génération réelle avec les six voix ont été vérifiés sur **Ubuntu 24.04 / CPU**, le 9 décembre 2026. Linux ARM, Linux 32 bits et Alpine/musl sont arrêtés avant téléchargement. Prévoir au moins **16 Go de RAM** et **35 Go libres** ; 32 Go de RAM sont conseillés. Le diagnostic tient compte des limites mémoire usuelles des conteneurs.

Le lanceur nécessite Bash, curl, tar et les outils GNU usuels : getconf, realpath, df, awk, sort, head, grep, find, cat et sha256sum. Une Ubuntu minimale doit disposer aussi de `git` pour le clonage et de `ca-certificates` pour HTTPS. Le lanceur signale les outils manquants ; il ne lance aucune installation système avec sudo. Python et uv sont gérés dans le dossier propre à cette instance.

Deux modes sont proposés après diagnostic :

- **CUDA** : NVIDIA détecté par `nvidia-smi`, au moins environ 6 Go de mémoire vidéo, architecture compatible avec les roues CUDA 12.4 retenues et pilote au moins 550.54.14 selon le seuil conservateur de cette distribution.
- **CPU** : proposé si cette configuration NVIDIA n’est pas détectée ; le calcul est annoncé comme nettement plus lent. L’accélération ROCm/AMD n’est pas configurée par cette édition.

Le pilote NVIDIA n’est jamais installé ni modifié par le lanceur. La synthèse **CPU** a produit trois MP3 réels avec John - eng, Lucy - eng, Luis - esp, Alicia - esp, Violetta - it et Marco - it ; les [audios, mesures et conditions du test](../validation/linux-cpu-20261209/README.md) sont conservés. Une installation complète et trois générations avec les mêmes voix ont ensuite réussi sous **Ubuntu 24.04 / CUDA 12.4, dans un conteneur Linux sous WSL2**, avec un GPU NVIDIA 6 Go : [preuves GPU et portée précise](../validation/linux-cuda-wsl2-20261209/README.md). Ce test utilise le pilote Windows exposé par WSL2 ; il ne remplace pas un essai du pilote NVIDIA sur un ordinateur démarrant directement sous Linux. Les prises peuvent différer entre matériels ; l’accent, le timbre et la prosodie restent des critères d’écoute.

Sur le petit serveur de test à deux processeurs logiques, les trois demandes ont pris environ **6 min 18 s pour 26,49 s d’audio**, avec le premier chargement du modèle, hors installation et téléchargement. Le mode CPU fonctionne pour une production différée et peut être lent ; ces temps ne constituent pas une promesse pour un autre ordinateur. Le workflow manuel `Linux — generation audio reelle` télécharge les modèles et produit ces audios ; le workflow de contrôle courant garde ses tests légers sans synthèse.

## Installation

Depuis le dépôt public, sans invitation GitHub :

```bash
git clone https://github.com/RemiDev-cell/VoiceStudio-partage.git
cd VoiceStudio-partage
bash Installer-Linux.sh
```

Le diagnostic précède toute création de données et tout téléchargement. Lire les adaptations annoncées, choisir `cpu` ou `cuda` parmi les modes proposés, puis saisir `INSTALLER`. Pour un diagnostic seul :

```bash
bash Installer-Linux.sh --diagnostic-only
```

Le premier téléchargement fournit uv, avec une version et une empreinte SHA-256 fixées. Le Python géré, les environnements backend/moteur et les modèles sont ensuite préparés dans le dossier séparé. Aucun Python global n’est modifié. Les six voix validées et leurs 48 références sont importées, avec les corrections de Violetta et Marco et la recette des dialogues Luis–Alicia. Les modèles demandent plusieurs gigaoctets au premier passage.

Le dossier par défaut est `$XDG_DATA_HOME/VoiceStudio-partage`, ou `~/.local/share/VoiceStudio-partage` si cette variable est absente. Pour choisir un autre dossier, définir `VOICE_SHARED_HOME` avec le même chemin à l’installation et au démarrage. Choisir un emplacement hors du dépôt et distinct des données d’une autre instance. Les transferts de modèles interrompus sont retentés jusqu’à quatre fois ; le `.part` est repris si le serveur fournit une plage HTTP cohérente, sinon le transfert repart depuis le début. Taille et SHA-256 restent obligatoirement validés avant utilisation. Une interruption persistante peut être reprise en relançant le même installateur dans le même dossier.

## Démarrage

Pour une qualification autonome à transmettre plutôt qu’un usage courant, utiliser [Tester-Linux-NVIDIA.sh](TEST_LINUX_NVIDIA.md). Il crée une nouvelle instance, exige Linux natif et CUDA, puis regroupe les trois audios et le rapport dans une archive. Il conserve les installations existantes.

```bash
bash Demarrer-Linux.sh
```

Le lanceur ouvre le navigateur sur l’interface locale, port 3916 par défaut, et garde sa fenêtre ouverte. Ctrl+C arrête uniquement cette instance. Si le port est occupé, un port libre est choisi et affiché. Pour un serveur sans interface graphique :

```bash
bash Demarrer-Linux.sh --no-browser
```

L’application écoute sur `127.0.0.1`. Les journaux sont dans `logs/server.log` du dossier de données. Le démarrage utilise les outils déjà installés, en mode hors ligne.

L’ajout de nouvelles voix et langues reste disponible dans l’espace partagé. Les nouveaux profils locaux sont préservés lors d’un réimport du catalogue livré. Consulter [AJOUTER_UNE_VOIX.md](AJOUTER_UNE_VOIX.md).

## Références techniques

Le choix explicite des index PyTorch CPU/CUDA reprend les [instructions officielles des versions PyTorch](https://pytorch.org/get-started/previous-versions/). La roue CPU PyTorch 2.8 pour Python 3.11/x86_64 du backend utilise le format `manylinux_2_28`, visible dans l’[index officiel des roues CPU](https://download.pytorch.org/whl/cpu/torch/), ce qui fixe la limite glibc de cette distribution. Le seuil de pilote NVIDIA retenu correspond au pilote associé à CUDA 12.4 GA dans les [notes NVIDIA](https://docs.nvidia.com/cuda/archive/12.4.0/cuda-toolkit-release-notes/index.html) ; l’installateur ne suppose pas qu’un mode de compatibilité avec un pilote plus ancien suffise. Le binaire uv Linux est publié par [Astral](https://docs.astral.sh/uv/reference/platforms/) et vérifié par empreinte avant exécution.

# Test autonome sur un PC Linux/NVIDIA natif

Ce test crée une instance de qualification distincte, utilise CUDA avec les six voix partagées et prépare une archive à transmettre à Rémi. Il n’importe pas les profils personnels d’une installation existante et ne change ni son dossier de données, ni ses réglages, ni ses projets. Aucun envoi de fichier n’est automatique.

## Lancer le test

Depuis un **nouveau clone** du dépôt, sur le PC Linux/NVIDIA à tester :

```bash
git clone https://github.com/RemiDev-cell/VoiceStudio-partage.git VoiceStudio-test-linux-nvidia
cd VoiceStudio-test-linux-nvidia
bash Tester-Linux-NVIDIA.sh
```

Lire le diagnostic, puis saisir **TESTER** pour autoriser l’installation isolée et les téléchargements. Le script s’occupe ensuite de l’installation et de la génération ; aucune configuration Python manuelle n’est nécessaire. Garder le terminal ouvert. Prévoir environ 6 à 12 Go de téléchargements au premier passage, puis plusieurs minutes d’installation et de test selon le matériel et la connexion.

Pour obtenir uniquement un diagnostic transmissible, sans installation ni téléchargement :

```bash
bash Tester-Linux-NVIDIA.sh --diagnostic-only
```

## Machine attendue

Linux x86_64/glibc 2.28 ou plus, environ 16 Go de RAM au minimum (32 conseillés), 35 Go disponibles et GPU NVIDIA compatible avec les roues PyTorch/CUDA 12.4 retenues : environ 6 Go de VRAM, architecture 7 à 9, pilote Linux au moins 550.54.14 selon le seuil conservateur du dépôt. Le diagnostic reste l’autorité pour choisir le matériel pris en charge.

Git, Bash, curl, tar/gzip, les certificats HTTPS et les outils GNU usuels doivent être disponibles. Sur une Ubuntu minimale, les paquets `git`, `curl` et `ca-certificates` sont notamment nécessaires. Le lanceur ne lance pas `sudo`, n’installe aucun pilote, ne modifie pas le Python global et ne configure pas Docker.

**WSL et les conteneurs sont refusés pour cet essai natif.** Un GPU indisponible ou incompatible bloque le test avant les téléchargements ; le script ne se rabat pas sur CPU. Les outils de base indispensables à la création de l’archive doivent être présents, sinon le script indique d’abord ceux à installer.

## Ce qui est testé

L’installateur est lancé en mode CUDA obligatoire, dans une nouvelle instance. Les six profils et leurs références expressives sont importés avec les réglages approuvés. Le banc démarre son propre serveur sur un port libre, sans réutiliser ni arrêter un serveur déjà ouvert.

Trois textes distincts produisent trois MP3 distincts :

| Fichier audio | Voix |
|---|---|
| `validation_linux_cuda_anglais.mp3` | John - eng / Lucy - eng |
| `validation_linux_cuda_espagnol.mp3` | Luis - esp / Alicia - esp |
| `validation_linux_cuda_italien.mp3` | Violetta - it / Marco - it |

Le test contrôle le calcul effectif sur CUDA, l’allocation GPU pendant la synthèse, la présence des six voix, le décodage des MP3, les niveaux non silencieux et les réglages du dialogue Luis–Alicia. Les répliques italiennes utilisent les exceptions par texte/référence déjà validées. Les réglages vocaux restent inchangés. Le serveur de qualification est arrêté à la fin.

Une réussite indique une **validation technique** de ces courtes générations. Elle ne constitue pas une appréciation automatique de l’accent ou du naturel et ne garantit pas la vitesse de tous les textes longs. Écouter les trois fichiers et signaler les anomalies éventuelles.

## Fichier à nous transmettre

À la fin, le terminal affiche le chemin d’une archive :

```text
~/VoiceStudio-validations/VoiceStudio-Linux-NVIDIA-<identifiant>.tar.gz
```

**Transmettre cette archive**, accompagnée si possible de remarques d’écoute. Elle contient :

- les MP3 terminés et leurs textes ;
- `rapport_validation.md`, lisible directement, et `rapport_validation.json` pour l’analyse technique ;
- le diagnostic, les versions et caractéristiques techniques utiles, les temps de calcul et les empreintes des fichiers ;
- un aide-mémoire facultatif `avis_ecoute.md` ;
- `SHA256SUMS.txt` pour vérifier l’intégrité du contenu reçu.

Le rapport JSON indique explicitement si la validation audio est complète. Un diagnostic seul, un refus de matériel, un échec ou une interruption ne sont pas présentés comme une réussite. Une archive de diagnostic ou d’échec est aussi produite lorsque les outils nécessaires sont disponibles ; les résultats déjà terminés sont conservés. Une annulation avant la confirmation ne lance aucune installation.

L’archive ne comprend pas les journaux bruts, la base de données, les poids des modèles, les fichiers `.env`, les préférences personnelles ou les variables d’environnement. Le rapport se limite aux informations techniques utiles ; relire son contenu avant transmission. Aucun nom d’hôte, numéro de série ou UUID GPU n’est collecté par le rapport.

Les journaux détaillés et l’instance restent localement dans :

```text
~/VoiceStudio-tests-nvidia/<identifiant>/
```

Le terminal indique le sous-dossier `journaux` si une analyse complémentaire est nécessaire. Ne pas transmettre ce dossier brut sans l’avoir examiné. Une nouvelle exécution complète crée une nouvelle instance et conserve les essais antérieurs ; ne pas effacer l’archive d’un premier essai pour relancer le suivant.

## État de vérification du lanceur

Le format du rapport, l’exclusion des fichiers privés et l’échec explicite sur un résultat WSL/conteneur ou un audio corrompu sont testés automatiquement. La CI Ubuntu teste le parcours de création d’archive, l’isolation d’une instance existante, le diagnostic seul, l’annulation et les échecs d’installation avec des fixtures sans synthèse réelle. Ces tests d’orchestration ne constituent pas une validation GPU native.

Les générations précédentes sur [Ubuntu/CPU](../validation/linux-cpu-20261209/README.md) et [Ubuntu/CUDA sous WSL2](../validation/linux-cuda-wsl2-20261209/README.md) restent conservées. **La qualification Linux/NVIDIA native sera établie à partir des résultats produits sur le PC du collègue.**

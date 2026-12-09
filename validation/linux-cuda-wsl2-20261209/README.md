# Génération réelle Linux/CUDA sous WSL2 — 9 décembre 2026

**Les six voix ont produit leurs MP3 avec CUDA 12.4 dans Ubuntu 24.04, en conteneur Linux sous Docker Desktop/WSL2.** Ce test exécute Python et PyTorch Linux ; il ne lance aucun moteur vocal Windows. Il utilise toutefois le pilote NVIDIA de l’hôte Windows exposé par WSL2. Un ordinateur démarrant directement sous Linux, avec son pilote NVIDIA Linux, n’a pas été testé ici.

Docker a servi uniquement à isoler le banc d’essai sur la machine Windows disponible. Le parcours d’installation proposé aux collègues Linux reste `Installer-Linux.sh` puis `Demarrer-Linux.sh`, sans Docker.

## Installation et GPU réellement vérifiés

- Ubuntu 24.04 x86_64/glibc 2.39 ; noyau `6.18.58.1-microsoft-standard-WSL2`.
- Image officielle `ubuntu@sha256:168a88cc61bdd95c8f871e3903d4e0a525e340c2b28a70dadd6d1503ecc7c391`.
- NVIDIA RTX 1000 Ada Generation Laptop GPU, 6 Go VRAM, architecture 8.9 ; pilote hôte rapporté 597.16.
- Environ 16 Go de RAM attribués à Linux (15,35 Gio mesurés), CPU Intel Core Ultra 7 155H ; calcul limité à quatre threads CPU pour le test.
- Installateur Linux complet exécuté dans un dossier neuf et séparé, diagnostic sans erreur bloquante, CUDA sélectionné, environnements backend/moteur créés, modèles vérifiés par SHA-256, six profils et 48 références importés.
- Python Linux 3.11.16, backend PyTorch CPU 2.8.0, moteur PyTorch/Torchaudio `2.6.0+cu124`, CUDA 12.4 et cuDNN 9.1.
- Calcul de tenseur réellement exécuté sur `cuda:0` avant la synthèse. Pendant la génération : **4 131 Mio de mémoire GPU observés** et **95 % d’activité GPU au maximum échantillonné**. Aucun repli sur CPU n’est accepté par le banc.

Le commit testé est `829cbc18740ac3e329b5d7431fdf4421f1188c42`. `environnement_linux.json` donne notamment le chemin de l’extension PyTorch `.so` pour Linux. `resultat_cuda.json` conserve les échantillons GPU, empreintes des modèles, métriques des MP3 et temps de calcul. `sources_testees.json` conserve les empreintes exactes du code exécuté.

## Trois demandes de génération réelles

Le serveur a été lancé par `Demarrer-Linux.sh`, puis les demandes sont passées par l’import TXT et les routes HTTP de l’espace partagé. Les MP3 ont été téléchargés par la route de l’application et décodés sur Linux : mono 24 kHz, signal non silencieux, valeurs finies et absence de saturation numérique dans ces fichiers. Les textes et repères temporels sont joints avec les mêmes noms de base.

| Voix | Audio réel | Durée audio | Temps de demande |
|---|---|---:|---:|
| John - eng / Lucy - eng | [Anglais](validation_linux_cuda_anglais.mp3) | 4,73 s | 41,49 s |
| Luis - esp / Alicia - esp | [Espagnol](validation_linux_cuda_espagnol.mp3) | 6,46 s | 11,00 s |
| Violetta - it / Marco - it | [Italien](validation_linux_cuda_italien.mp3) | 15,04 s | 23,86 s |

Total des demandes : **76,35 s pour 26,23 s d’audio**, premier chargement du modèle compris, hors téléchargement et installation. Le lancement et les demandes ont pris 85,46 s au total. Ces mesures décrivent cette machine et ces textes ; elles ne garantissent pas la vitesse d’une autre carte et ne constituent pas une comparaison contrôlée avec le serveur CPU précédent.

La recette Luis–Alicia est appliquée : gain recalculé de −0,68 dB pour Luis et 0 dB pour Alicia, avec les pauses et raccords approuvés. Ces valeurs ne deviennent pas un réglage fixe des profils. Les deux répliques italiennes utilisent les exceptions par texte/référence déjà acceptées ; leurs paramètres sont conservés.

Le contrôle de parole hors ligne avec Whisper Small retrouve intégralement les répliques de John, Lucy, Luis, Alicia et Violetta. Pour Marco, la similarité de mots est de 87,5 %, avec les mêmes erreurs de transcription que sur la phrase Windows déjà acceptée. Ce contrôle ne remplace pas une écoute pour l’accent, le timbre ou la prosodie. Les résultats détaillés sont dans `verification_parole.json`.

## Correctif apporté pendant l’essai

Une coupure TLS a interrompu le téléchargement du gros fichier T3. Le téléchargement des modèles prend maintenant en charge jusqu’à quatre tentatives et la reprise d’un `.part` via HTTP Range. Si le serveur ignore Range, le transfert recommence proprement ; une plage incohérente est rejetée. Taille et SHA-256 sont vérifiés avant tout renommage en fichier utilisable. TLS et ses certificats restent vérifiés ; un fichier final différent n’est pas écrasé automatiquement.

La reprise a fonctionné sur le transfert réel interrompu, dont les poids ont ensuite passé la vérification d’empreinte et servi à cette synthèse. Cinq tests HTTP locaux couvrent une coupure, la reprise exacte, un serveur ignorant Range, le refus d’une plage incohérente et la protection des contenus invalides. Aucun réglage vocal, poids de modèle ou paramètre de génération n’a été modifié.

Les 46 contrôles de logique et de catalogue ont passé sur Linux. Le serveur du test a été arrêté après génération et la mémoire GPU utilisée est revenue à zéro dans le relevé suivant. Les données de l’installation personnelle n’étaient pas montées dans le conteneur ; leurs empreintes, celles des voix acceptées, des preuves CPU et des archives antérieures ont été vérifiées inchangées.

## Reproduire sur une machine Linux/NVIDIA

Depuis un clone du dépôt, avec les prérequis et un pilote NVIDIA compatible déjà installés, choisir un dossier de qualification distinct de toute instance existante :

```bash
export VOICE_SHARED_HOME="$HOME/.local/share/VoiceStudio-qualification-cuda"
bash Installer-Linux.sh
# Lire le diagnostic, sélectionner cuda et confirmer INSTALLER.
"$VOICE_SHARED_HOME/envs/backend/bin/python" installer/qualify_linux_audio.py \
  --root "$VOICE_SHARED_HOME" --device cuda \
  --output "$HOME/VoiceStudio-resultats-cuda-01"
```

Le banc lance et arrête sa propre instance ; ne pas lancer simultanément `Demarrer-Linux.sh` pour ce dossier. Choisir un nouveau répertoire de résultats pour chaque essai, afin de conserver les précédents. Il exige CUDA effectif et une allocation GPU de taille compatible avec le modèle ; il ne remplace pas discrètement le mode choisi par CPU.

Cette commande permet à un collègue disposant d’un poste Linux/NVIDIA de compléter la qualification sur son pilote Linux natif, sans installer Docker. Les longs dialogues et les autres cartes restent à mesurer séparément. Les anciennes archives publiées conservent leur contenu.

Le mécanisme d’accès GPU du présent banc WSL2 est décrit dans la [documentation officielle Docker](https://docs.docker.com/desktop/features/gpu/).

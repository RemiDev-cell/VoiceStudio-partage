# VoiceStudio partagé — 1.0.0-rc.5

> **Mise à jour rc.5 — 11 décembre 2026 :** Hans - all et Livia - all, méthode V5 et dialogue accepté de 35,64 s, portent le catalogue à dix voix et cinq langues. Les versions rc.1 à rc.4 et les voix précédemment validées sont conservées.

> **Mise à jour rc.4 — 10 décembre 2026 :** Pierre - fr et Sophie - fr, réglages V5, portent le catalogue à huit voix acceptées. Leur dialogue de validation est conservé sous [`dialogues/Pierre_Sophie_V5_v1`](dialogues/Pierre_Sophie_V5_v1/README.md). Les archives rc.1 à rc.3 sont conservées intactes.

Une instance locale de VoiceStudio avec **John - eng**, **Lucy - eng**, **Luis - esp**, **Alicia - esp**, **Violetta - it**, **Marco - it**, **Pierre - fr**, **Sophie - fr**, **Hans - all** et **Livia - all**. Ces dix voix validées couvrent l’anglais, l’espagnol d’Amérique latine, l’italien, le français et l’allemand. Leurs huit références respectives, les prises corrigées et les réglages approuvés sont livrés. Cette distribution possède ses propres données, son moteur et ses environnements Python. Elle ouvre une interface dans le navigateur ; aucun abonnement ni clé API n’est nécessaire.

[Télécharger la version installable 1.0.0-rc.5](https://github.com/RemiDev-cell/VoiceStudio-partage/releases/tag/partage-v1.0.0-rc.5) : archive commune avec lanceurs Windows x64, Mac Apple Silicon et Linux x86_64/glibc, diagnostic matériel et réglages automatiques. Les [archives précédentes](https://github.com/RemiDev-cell/VoiceStudio-partage/releases/tag/partage-v1.0.0-rc.2) restent disponibles.

Les corrections italiennes validées sont reprises pour les textes et références concernés ; les autres prises et profils gardent leurs réglages. Les dialogues Luis–Alicia conservent leur équilibrage recalculé et leurs raccords validés. Ajouter d’autres voix et langues reste possible. L’installation utilise un dossier distinct et ne modifie pas une autre instance de VoiceStudio.

Dans `main`, les profils espagnols sont nommés **Luis - esp** et **Alicia - esp**. Leurs identifiants, références et réglages restent identiques. Les anciens noms `Luis` et `Alicia` restent acceptés à l’import des textes. Après `git pull`, le prochain démarrage actualise les noms d’origine dans l’instance partagée ; un nom personnalisé dans l’interface complète est conservé. Les archives déjà publiées restent inchangées.

Les profils anglais sont nommés **John - eng** et **Lucy - eng**. Les anciens noms `John (eng)`, `Lucy (eng)`, `John` et `Lucy` restent acceptés dans les textes importés ; seuls les noms affichés changent.

## Linux — main et archive rc.4

Linux x86_64/glibc dispose de ses propres lanceurs et d’un diagnostic CPU/NVIDIA CUDA. Depuis un clone de la branche `main`, lancer `bash Installer-Linux.sh`, puis `bash Demarrer-Linux.sh`. Consulter [les instructions Linux](docs/LINUX.md) pour les prérequis et le mode sans navigateur. L’archive historique rc.3 conserve son contenu Windows/Mac ; la rc.4 inclut les lanceurs Linux déjà qualifiés dans main.

La génération réelle sur **Ubuntu 24.04 / CPU** a réussi avec les six voix : trois MP3 et l’équilibrage Luis–Alicia sont [conservés avec leurs mesures](validation/linux-cpu-20261209/README.md). Le calcul CPU est lent sur une petite machine. Un second essai a réussi avec **CUDA 12.4 dans un conteneur Ubuntu sous WSL2**, sur NVIDIA 6 Go : [audios et mesures GPU](validation/linux-cuda-wsl2-20261209/README.md). Le logiciel et les bibliothèques exécutés sont Linux ; Docker a servi uniquement au banc d’essai, pas à l’installation proposée aux collègues. Un ordinateur démarrant directement sous Linux/NVIDIA reste à qualifier séparément.

## Installer

Pour nous retourner une validation sur un PC **Linux/NVIDIA natif**, lancer `bash Tester-Linux-NVIDIA.sh` depuis un nouveau clone. Ce test autonome utilise une instance séparée et prépare les trois MP3 ainsi qu’un rapport dans une archive à transmettre : [mode d’emploi](docs/TEST_LINUX_NVIDIA.md).

1. Cloner ce dépôt public ou télécharger **Code → Download ZIP**, puis extraire l’archive dans un dossier permanent. Aucune invitation GitHub n’est nécessaire pour le consulter ou le cloner.
2. Sous **Windows x64**, double-cliquer sur `Installer-Windows.cmd`.
3. Sous **Mac Apple Silicon**, ouvrir `Installer-Mac.command`. Avec un téléchargement ZIP, si le fichier n’est pas exécutable, lancer dans Terminal, depuis le dossier extrait : `bash Installer-Mac.command`.
4. Lire le diagnostic et les adaptations annoncées, choisir le mode proposé, puis saisir `INSTALLER` pour engager les téléchargements.
5. Ensuite, utiliser `Demarrer-Windows.cmd` ou `Demarrer-Mac.command`. Garder sa fenêtre ouverte pendant l’utilisation ; Ctrl+C arrête cette instance.

**Windows/CUDA a été testé par une installation neuve et une génération avec les deux voix. Le parcours Mac Apple Silicon reste à qualifier en synthèse sur une machine réelle.** Le diagnostic le dit avant tout téléchargement. Les contrôles automatisés de dépendances et d’imports sont suivis dans [Actions](https://github.com/RemiDev-cell/VoiceStudio-partage/actions) ; ils ne valent pas validation audio sur Mac. Voir [VALIDATION.md](VALIDATION.md).

Si macOS bloque l’ouverture d’un fichier téléchargé, examiner son origine et utiliser la procédure d’ouverture ponctuelle proposée par macOS. Ne pas désactiver globalement les protections du système. Aucun lanceur ne modifie la politique d’exécution PowerShell globale.

### Matériel et téléchargements

| Machine | Choix annoncé avant installation |
|---|---|
| Windows x64, NVIDIA compatible PyTorch CUDA 12.4, au moins 6 Go de VRAM | CUDA recommandé ; CPU disponible au choix |
| Windows x64 sans GPU correspondant | CPU, annoncé comme nettement plus lent ; confirmation requise |
| Mac Apple Silicon, macOS 13.3 ou ultérieur | MPS ou CPU ; qualification audio Mac encore requise |
| Mac Intel, moins de 16 Go de RAM ou moins de 35 Go libres | Arrêt avant téléchargement |

32 Go de RAM sont conseillés pour se rapprocher de la machine de référence. Une machine de 16 Go reçoit un avertissement. L’installation télécharge environ 6 à 12 Go selon le mode, dont environ 3,2 Go de modèles vérifiés par SHA-256. Internet est nécessaire pendant l’installation ; la génération des voix livrées utilise ensuite les fichiers locaux. Les transferts de modèles interrompus sont retentés jusqu’à quatre fois, avec reprise HTTP si le serveur la permet ; relancer le même installateur permet aussi de réutiliser les données partielles. Les tailles, plages de reprise et empreintes restent contrôlées ; un fichier final différent n’est jamais écrasé automatiquement.

Les paramètres vocaux restent identiques sur les modes proposés. Les prises et les temps de calcul peuvent varier entre GPU, CPU et MPS : une graine fixe ne promet pas un MP3 identique bit pour bit. Si le mode choisi échoue, l’application signale l’erreur ; elle ne change pas silencieusement de moteur ou de voix.

## Produire un dialogue

Le lanceur ouvre l’**espace partagé**, avec une voix, une intention et un texte par réplique. Importer un `.txt` ou écrire directement dans les champs, puis cliquer sur **Générer le MP3**.

```text
John - eng [curieux]: How could we look at this question differently?
Lucy - eng [reflexion]: Perhaps we should start with a simple example.
John - eng [satisfaction]: Yes, that makes the explanation much clearer.
```

Chaque voix parle dans la langue de son profil. John et Lucy sont des profils anglais ; l’essai anglais-vers-espagnol n’est pas repris. Un texte sans étiquette utilise la première voix sélectionnée à l’import : vérifier les répliques avant génération.

Le nom du MP3 reprend celui du texte : `ex01_q3.txt` donne `ex01_q3.mp3`. Chaque génération occupe un dossier distinct ; les anciennes prises restent conservées. Les longs textes sont découpés avec prudence et les documents distincts ne sont pas automatiquement concaténés.

L’**interface complète** de VoiceStudio reste accessible par le lien en haut à droite. Pour le choix d’intention par réplique et les raccords validés, utiliser l’espace partagé. Les autres moteurs, la reconnaissance vocale et les fonctions optionnelles de VoiceStudio ne sont pas préinstallés ni qualifiés dans cette édition.

## Ajouter des voix et des langues

Dans l’espace partagé, ouvrir **Ajouter une voix dans une autre langue**. Donner un nom et une langue, puis fournir une référence neutre et, si disponibles, des références expressives de la même personne. Formats acceptés : WAV, FLAC et MP3 ; 3 à 180 secondes de parole propre par fichier. Une seule référence neutre suffit pour démarrer ; huit références ne sont pas obligatoires.

Les profils sont ajoutés sans remplacer John ou Lucy. Un nouvel import du catalogue livré conserve les voix locales. Le moteur reconnaît notamment français, anglais, espagnol, allemand, italien, japonais et chinois ; choisir des échantillons natifs de la langue concernée et valider un essai à l’écoute. Pour certaines langues, les traitements linguistiques optionnels du moteur peuvent demander une qualification complémentaire.

Les ajouts locaux ne sont pas publiés automatiquement. Pour les partager avec les collègues, suivre [AJOUTER_UNE_VOIX.md](docs/AJOUTER_UNE_VOIX.md) et enregistrer leur validation dans une nouvelle version du catalogue. Dans le catalogue préparé après validation des deux voix françaises, six emplacements restent en attente (allemand, japonais et chinois, homme et femme) ; le nombre total de profils n’est pas limité à quatorze.

## Dossiers et mises à jour

- Windows : données et environnements dans `%LOCALAPPDATA%\VoiceStudio-partage`.
- Mac : `~/Library/Application Support/VoiceStudio-partage`.
- Linux utilise `$XDG_DATA_HOME/VoiceStudio-partage`, ou `~/.local/share/VoiceStudio-partage`.
- Un autre emplacement peut être choisi avec la variable `VOICE_SHARED_HOME`, identique à l’installation et au démarrage.
- Le serveur écoute uniquement sur `127.0.0.1`, port 3916 par défaut ; si ce port appartient à un autre processus, un port libre est choisi.
- Exports : `data/outputs/shared/<identifiant>/`, sous le dossier de l’instance.
- Journal : `logs/server.log`. Fermer seulement la fenêtre du lanceur partagé pour arrêter cette instance.

Ne pas déplacer le dépôt après installation : les environnements utilisent ses adaptations. Pour une mise à jour, arrêter cette instance, sauvegarder son dossier de données, faire `git pull`, puis relancer l’installateur si les dépendances ont changé. Ne pas utiliser le dossier d’une autre installation comme `VOICE_SHARED_HOME`. Les modèles et environnements ne sont pas ajoutés à Git.

## Sources et vérifications

Les sources VoiceStudio 0.5.6, Chatterbox et Perth sont archivées sous `vendor/`, avec leurs révisions et empreintes dans `distribution.json`. L’interface originale est fournie déjà compilée. Les adaptations sont dans `partage/` ; elles ne modifient pas les archives sources. L’ancienne adresse VoiceStudio ne répondant plus lors de la préparation, le commit original a été récupéré d’un miroir public, puis vérifié.

```sh
python scripts/verifier_catalogue.py
python -m unittest discover -s tests -v
```

Le catalogue et les tests généraux utilisent la bibliothèque standard de Python. Les tests de rejeu audio français sont ignorés si les dépendances natives manquent ; la CI les exécute ensuite dans le backend installé, sans télécharger de modèle TTS. Les versions principales des dépendances sont figées dans `installer/requirements-*.txt` ; leurs dépendances transitives restent résolues par plateforme. La CI teste aussi leurs imports natifs. Pour reconstruire l’interface : extraire les sources, utiliser Bun 1.4.2, puis dans `frontend`, `bun install --frozen-lockfile --ignore-scripts` et `bun run build`.

Voir [AGENTS.md](AGENTS.md) pour la reprise par un agent, [LICENSES.md](LICENSES.md) pour les licences et droits, et les [réglages Lucy](voix/Lucy_v1/reglages_valides.json) / [John](voix/John_v1/reglages_valides.json) pour les rendus approuvés.

## Luis validé

Luis, profil masculin espagnol d’Amérique latine (`es-419`), a été accepté le 7 décembre 2026. Ses huit références, ses réglages et son [essai accepté de 68,47 secondes](voix/Luis_v1/essai/Luis_essai.mp3) sont conservés sous `voix/Luis_v1/`. Le catalogue courant contient quatre profils acceptés. Luis est inclus dans la version 1.0.0-rc.2 ; l’archive précédente est conservée.

## Alicia validée

Alicia, profil féminin espagnol d’Amérique latine (`es-419`), a été acceptée le 7 décembre 2026. Ses huit références, ses réglages et son [essai accepté de 77,37 secondes](voix/Alicia_v1/essai/Alicia_essai.mp3) sont conservés sous `voix/Alicia_v1/`. Le catalogue comprend Lucy - eng, John - eng, Luis et Alicia. Alicia est incluse dans la version 1.0.0-rc.2 ; l’archive précédente est conservée.

## Dialogues Luis–Alicia

L’équilibre des volumes et les raccords du [dialogue accepté](dialogues/Luis_Alicia_v1/README.md) sont validés. L’espace partagé sélectionne automatiquement cette recette lorsque les deux profils Luis et Alicia participent à un dialogue espagnol. Le gain est recalculé pour chaque texte ; les profils et les prises antérieures sont conservés. Cette adaptation est incluse dans la version 1.0.0-rc.2.

## Violetta - it — V2 validée, incluse dans rc.3

Le profil italien féminin `96d03129`, ses huit références, son [essai corrigé de 57,35 secondes](voix/Violetta_v2/essai/Violetta_essai_v2.mp3) et ses paramètres sont conservés dans `voix/Violetta_v2/`. La version 1.0.0-rc.3 comprend les six voix acceptées. L’exception validée de la quatrième réplique est reprise automatiquement pour ce texte avec sa référence de curiosité ; les réglages des autres prises et profils sont préservés. L’installation personnelle et l’archive déjà publiée ne sont pas modifiées.

## Marco - it — version corrigée acceptée

Le profil italien masculin `8d449edc`, ses huit références, son [essai accepté de 57,31 secondes](voix/Marco_v2/essai/Marco_essai_v2.mp3) et ses paramètres sont conservés dans `voix/Marco_v2/`. L’ouverture corrigée est reprise automatiquement pour ce texte et sa référence de curiosité ; les autres prises et profils sont préservés. L’installation personnelle et l’archive publiée 1.0.0-rc.2 restent inchangées.

## Français — Pierre et Sophie V5

Les profils **Pierre - fr** (`51a5f653`) et **Sophie - fr** (`806f8426`) ont été acceptés à l’écoute le 10 décembre 2026, après un dialogue de 42,3 secondes. Les huit références par personnage, les cinq sources intégrales, les prises brutes, les essais et les paramètres sont conservés sous `voix/Pierre_v5` et `voix/Sophie_v5`. Curiosité, réflexion et satisfaction ont été éprouvées en dialogue ; les cinq autres références sont préservées.

Le traitement V5 utilise les références expressives originales, une égalisation légère par intention et un calibrage à −20 LUFS par réplique avec contrôle des crêtes. Les gains sont recalculés pour chaque nouveau texte. Aucun conditionnement neutre fixe de la V4, changement de hauteur, transformation de formants, étirement temporel, débruitage ou fond sonore n’est appliqué. Les six voix précédentes conservent leur traitement antérieur.

La recette de dialogue française sélectionne les deux identifiants en français et reprend les raccords acceptés. Elle est distincte de Luis–Alicia. Les enregistrements n’acquièrent pas la licence du logiciel : leur provenance et les droits restant à documenter figurent dans les dossiers des voix et dans [LICENSES.md](LICENSES.md). La mise à jour de la distribution ne modifie pas une autre installation personnelle ; un import local reste une action distincte.

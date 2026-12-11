# Qualification de la distribution

État au 10 décembre 2026 ; les preuves historiques datées restent inchangées.

## Voix françaises V5 — mise à jour rc.4

Rémi a accepté Pierre - fr, Sophie - fr, les réglages V5 et le dialogue de 42,3 secondes le 10 décembre 2026. Les identifiants `51a5f653` et `806f8426`, les huit références par voix, les sources intégrales, les prises brutes et les MP3/TXT de référence sont conservés. Les trois intentions éprouvées sont curiosité, réflexion et satisfaction. La V4 à identité neutre fixe est écartée pour manque d’expressivité.

Le traitement V5 est préparé pour le rendu de l’application : corrections spectrales légères par voix/intention et niveau recalculé par réplique. Les tests locaux vérifient ce chemin sur les huit prises du dialogue accepté et préservent les branches audio des six profils antérieurs. La recette française reste indépendante de Luis–Alicia. Les droits non documentés des enregistrements sont décrits dans `LICENSES.md`.

Le propriétaire a ensuite demandé explicitement leur ajout à son instance locale et la publication GitHub. La rc.4 ajoute ces profils et conserve les versions précédentes. Les notes de publication identifient le commit exact et sa CI ; une configuration de workflow seule ne prouve pas sa réussite. Les qualifications Mac/MPS, Linux/CPU et Linux/NVIDIA historiques ne sont pas étendues par les nouveaux tests de traitement local.

## Dialogues Luis–Alicia

Le dialogue de 58,38 secondes, son équilibre des volumes et ses raccords ont été acceptés par l’utilisateur. La recette figure dans `dialogues/Luis_Alicia_v1/` et s’applique automatiquement aux dialogues de ces deux profils dans l’espace partagé. Le gain relatif est recalculé pour chaque texte ; les profils individuels sont préservés.

Le traitement automatique a été vérifié en réinjectant les dix segments bruts dans le chemin de génération de l’application : il reproduit exactement l’empreinte du MP3 accepté sur l’environnement Windows de référence. Un essai avec un niveau d’entrée modifié vérifie que le gain est effectivement recalculé. Les contrôles couvrent également la sélection par identifiants, les pauses et l’absence d’application aux autres voix ou à une voix seule. Les 20 tests de logique et de catalogue passent. Ce contrôle de traitement ne constitue pas un nouvel essai du moteur TTS sur Mac.

## Windows réel

- Installation neuve dans un dossier distinct, Python 3.11.16 géré localement, environnements backend et moteur séparés.
- Windows x64, 32 Go RAM, NVIDIA 6 Go VRAM, mode CUDA 12.4 / PyTorch 2.6.0 pour le moteur ; backend PyTorch CPU 2.8.0.
- Import automatique de John (eng) et Lucy (eng), leurs huit références respectives, et conservation des paramètres approuvés.
- Serveur et interface VoiceStudio originale accessibles ; espace partagé testé sur affichage large et étroit, import TXT et édition des répliques, sans erreur JavaScript.
- Génération HTTP réelle avec John en curiosité et Lucy en satisfaction ; retrait prudent des silences, gain, raccord et export `validation_installation.mp3`, 9,58 secondes. Décodage MP3 vérifié. Cet essai technique ne remplace pas les prises d’écoute précédemment acceptées.
- Tests de diagnostic, isolation des chemins, archives, extensions du catalogue, réimport sans perte d’une troisième voix, noms de fichiers et texte Unicode.
- Ajout HTTP réel d’un troisième profil français avec une référence neutre de test, puis retrait de cette seule fixture. Les deux profils livrés restent intacts.
- Réinstallation dans le même dossier de test, téléchargement et empreinte d’un fichier de modèle, démarrage par `Demarrer-Windows.cmd` et contrôle de suppression du serveur quand son lanceur s’arrête.
- Fichiers protégés de l’installation personnelle et audios acceptés vérifiés par empreinte ; aucune modification demandée à l’installation personnelle.

## Mac et CPU

Lanceurs Mac et syntaxe Bash préparés ; résolution de dépendances pour Apple Silicon contrôlée. L’installation des dépendances, l’import des deux profils et le démarrage effectif des interfaces ont passé un contrôle GitHub Actions sur Mac Apple Silicon. La CI `validation.yml` poursuit ces contrôles sur Windows et Mac, sans télécharger les modèles ni synthétiser de voix. Consulter le résultat du commit utilisé dans Actions : une configuration de workflow ne prouve pas sa réussite.

**La génération complète sur Mac/MPS et sur Windows/CPU n’a pas encore été qualifiée.** La qualification Linux/CPU du 9 décembre figure plus bas. Le diagnostic annonce la limite Mac avant installation. Un Mac Intel est arrêté avant téléchargement. Sur Windows sans GPU correspondant, l’alternative CPU et sa lenteur sont annoncées avant la confirmation du destinataire.

Ni une même graine ni des paramètres identiques ne garantissent un rendu binaire identique entre plateformes. La ressemblance, la prosodie et l’accent restent des critères d’écoute. L’édition ne revendique pas la qualification des moteurs optionnels, de la transcription ou de toutes les fonctions VoiceStudio natives.

## Voix italiennes acceptées

Violetta - it (`96d03129`, 57,35 secondes) et Marco - it (`8d449edc`, 57,31 secondes) sont acceptés par l’utilisateur. Leurs huit références respectives et les prises corrigées ont été produites sur Windows/CUDA dans l’environnement isolé. Les exceptions de génération sont conservées par profil, texte exact et référence expressive ; la graine et les paramètres sont transmis au worker. Les autres textes et les quatre profils antérieurs gardent leurs réglages. Cette validation ne qualifie pas encore une synthèse italienne sur Mac/MPS ou une autre machine CPU. Les anciennes archives publiées restent inchangées.

## Version installable 1.0.0-rc.3

La nouvelle archive reprend les six profils validés, leurs 48 références expressives, les réglages corrigés de Violetta et Marco et la recette de dialogue Luis–Alicia. Les dépendances et les moteurs sont inchangés. Le contrôle CI de l’API vérifie désormais chaque profil livré, sa langue, ses intentions, ses paramètres et ses exceptions de génération après import. Les résultats du commit exact livré et le contrôle de l’archive figurent dans les notes de publication. Les versions antérieures et l’installation personnelle sont conservées.

## Linux — branche main

Un job Ubuntu 24.04 contrôle les lanceurs Linux, le diagnostic (dont les refus sans téléchargement), le binaire uv Linux vérifié, l’installation des dépendances natives dans des environnements neufs, l’import des six voix et de leurs exceptions, les interfaces et l’arrêt du serveur par le lanceur Linux. Consulter Actions pour le résultat du commit utilisé. Les tests de diagnostic couvrent CPU/CUDA, glibc, architectures et limites mémoire de conteneur. Ce job léger ne télécharge aucun modèle TTS ; un workflow manuel distinct vérifie la synthèse Linux/CPU réelle ci-dessous. Le test CUDA en Ubuntu/WSL2 figure également plus bas ; Linux/NVIDIA en démarrage natif reste à qualifier. L’installation Windows personnelle et les archives publiées restent inchangées.

## Synthèse Linux CPU réelle — 9 décembre 2026

Le [workflow de qualification](https://github.com/RemiDev-cell/VoiceStudio-partage/actions/runs/48256515568), commit `db1e5411cb141fc10242b6761478b1a2d4671fb8`, a téléchargé et vérifié les modèles figés, chargé Chatterbox V3 sur CPU, démarré le lanceur Linux et généré trois MP3 par les routes HTTP utilisées par l’espace partagé. Les six voix, les deux corrections italiennes par texte/référence et la recette de dialogue Luis–Alicia ont été exercées. Les MP3 décodent en mono 24 kHz avec un signal non silencieux et sans valeurs invalides ; le serveur a été arrêté après le test. Les [résultats et audios](validation/linux-cpu-20261209/README.md) donnent les empreintes, textes et temps réels.

Ce contrôle complète les tests légers ci-dessus : le workflow de synthèse est manuel et télécharge les poids ; le workflow courant `validation.yml` continue de ne pas produire d’audio. Le premier essai avait uniquement révélé un défaut du banc de test : il supposait qu’un port tout juste fermé serait immédiatement réutilisable. Le banc réserve maintenant un port libre ; le moteur et les paramètres vocaux n’ont pas nécessité de modification.

Machine GitHub indépendante : Ubuntu 24.04 x86_64/glibc 2.39, deux processeurs logiques Intel Xeon Platinum 8573C, 7,75 Gio de RAM, aucun GPU. Le banc technique prépare les environnements directement ; l’installateur interactif aurait refusé cette machine, inférieure aux seuils utilisateur de 16 Go RAM et 35 Go libres. Ces seuils conservateurs restent inchangés. Le test ne certifie pas un usage général sur une machine de 8 Go, ni l’intégralité du parcours interactif sur ce runner. Il vérifie les composants réellement installés, le téléchargement des modèles, le lancement et la synthèse HTTP.

Les trois demandes ont pris 377,44 secondes pour 26,49 secondes d’audio, premier chargement du modèle compris, hors téléchargement et installation. La synthèse CPU est fonctionnelle pour des productions différées ; les performances sur un autre matériel restent à mesurer. La validation subjective de l’accent et de la prosodie ne se déduit pas d’un contrôle automatique. Le test CUDA sous WSL2 figure ci-dessous. Les longs dialogues, les fonctions VoiceStudio optionnelles et les autres distributions ne sont pas qualifiés par ce seul essai CPU. Les voix, recettes approuvées, fichiers personnels et archives antérieures restent inchangés.

## Synthèse Linux/CUDA réelle sous WSL2 — 9 décembre 2026

Une installation complète par `Installer-Linux.sh`, puis une génération HTTP réelle des six voix, ont réussi dans un conteneur Ubuntu 24.04 x86_64 sous Docker Desktop/WSL2, avec le commit `829cbc18740ac3e329b5d7431fdf4421f1188c42`. Les [trois MP3 et preuves GPU](validation/linux-cuda-wsl2-20261209/README.md) sont conservés. Le code exécuté est Linux (Python et extension PyTorch `.so`), avec PyTorch 2.6.0+cu124, CUDA 12.4, une NVIDIA RTX 1000 Ada 6 Go et le pilote Windows 597.16 exposé par WSL2. Un tenseur a été calculé sur `cuda:0`, avec 4 131 Mio de mémoire GPU et 95 % d’activité observés pendant la synthèse. Le mode CPU n’a pas été utilisé en remplacement.

Les trois demandes ont pris 76,35 s pour 26,23 s d’audio, premier chargement compris, hors installation et téléchargement. Les MP3 sont décodables et les paroles contrôlées ; la recette Luis–Alicia et les exceptions italiennes sont appliquées. Les seuils de ressources et tous les réglages vocaux restent identiques. Une coupure TLS du transfert de poids a conduit au correctif de reprise HTTP, maintenant couvert par cinq tests et vérifié sur l’installation réelle interrompue ; aucun contournement de TLS ou de SHA-256 n’est introduit.

**Portée : Linux/CUDA sous WSL2, avec GPU réel.** Ce résultat ne remplace pas un test du pilote NVIDIA sur un ordinateur démarrant directement sous Linux. Docker est uniquement le banc isolé de cette qualification ; il n’est pas requis pour installer la distribution Linux partagée. Les données de l’installation personnelle n’ont pas été montées dans le banc et leurs empreintes restent inchangées.

## Test autonome destiné à un collègue Linux/NVIDIA natif

Le lanceur `Tester-Linux-NVIDIA.sh` orchestre une installation distincte et un test CUDA sans configuration Python manuelle, puis produit une archive contenant les audios et un rapport technique lisible. Il exige un Linux natif et un GPU compatible ; il conserve les résultats partiels et fournit un diagnostic transmissible en cas de refus ou d’échec. La procédure est dans [TEST_LINUX_NVIDIA.md](docs/TEST_LINUX_NVIDIA.md).

La construction du rapport, la confidentialité du contenu empaqueté, les échecs et l’orchestration Bash sont couverts par des tests sans GPU. Le refus Windows et la production d’une archive de diagnostic ont aussi été exécutés dans un HOME de test séparé. La CI vérifie les branches Linux avec des fixtures explicitement synthétiques ; aucune nouvelle validation GPU native n’est revendiquée avant réception des audios réels du collègue.

## Allemand — préparation locale du 11 décembre 2026

Hans - all et Livia - all : essais CUDA réels de 52,55 s et 54,63 s, dialogue de 35,64 s accepté par Rémi. Huit références expressives par voix, traitement V5 calculé pour ces identités, gains par réplique. Intégration préparée hors release ; aucune qualification supplémentaire Mac ou Linux ne résulte de ces essais Windows.

## Publication allemande rc.5 — 11 décembre 2026

Le propriétaire demande la publication des dix voix et l’ajout ciblé de Hans et Livia dans son installation personnelle, avec sauvegarde des données et conservation des dix profils précédents. Les preuves de l’ajout et de la CI du commit exact sont conservées dans le dossier privé de publication. Les qualifications physiques Mac/MPS et Linux/NVIDIA historiques ne sont pas étendues par les nouveaux tests Windows.

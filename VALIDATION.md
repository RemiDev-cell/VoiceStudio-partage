# Qualification de la distribution

État au 8 décembre 2026.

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

**La génération complète sur Mac/MPS et sur une machine CPU destinataire n’a pas encore été qualifiée.** Le diagnostic l’annonce pour Mac avant installation. Un Mac Intel est arrêté avant téléchargement. Sur Windows sans GPU correspondant, l’alternative CPU et sa lenteur sont annoncées avant la confirmation du destinataire.

Ni une même graine ni des paramètres identiques ne garantissent un rendu binaire identique entre plateformes. La ressemblance, la prosodie et l’accent restent des critères d’écoute. L’édition ne revendique pas la qualification des moteurs optionnels, de la transcription ou de toutes les fonctions VoiceStudio natives.

## Voix italiennes acceptées

Violetta - it (`96d03129`, 57,35 secondes) et Marco - it (`8d449edc`, 57,31 secondes) sont acceptés par l’utilisateur. Leurs huit références respectives et les prises corrigées ont été produites sur Windows/CUDA dans l’environnement isolé. Les exceptions de génération sont conservées par profil, texte exact et référence expressive ; la graine et les paramètres sont transmis au worker. Les autres textes et les quatre profils antérieurs gardent leurs réglages. Cette validation ne qualifie pas encore une synthèse italienne sur Mac/MPS ou une autre machine CPU. Les anciennes archives publiées restent inchangées.

## Version installable 1.0.0-rc.3

La nouvelle archive reprend les six profils validés, leurs 48 références expressives, les réglages corrigés de Violetta et Marco et la recette de dialogue Luis–Alicia. Les dépendances et les moteurs sont inchangés. Le contrôle CI de l’API vérifie désormais chaque profil livré, sa langue, ses intentions, ses paramètres et ses exceptions de génération après import. Les résultats du commit exact livré et le contrôle de l’archive figurent dans les notes de publication. Les versions antérieures et l’installation personnelle sont conservées.

## Linux — branche main

Un job Ubuntu 24.04 contrôle les nouveaux lanceurs Linux, le diagnostic (dont les refus sans téléchargement), le binaire uv Linux vérifié, l’installation des dépendances natives dans des environnements neufs, l’import des six voix et de leurs exceptions, les interfaces et l’arrêt du serveur par le lanceur Linux. Consulter Actions pour le résultat du commit utilisé. Les tests de diagnostic couvrent CPU/CUDA, glibc, architectures et limites mémoire de conteneur. La synthèse complète Linux sur CPU ou NVIDIA reste à qualifier sur une machine destinataire ; aucun modèle TTS n’est téléchargé par la CI. L’installation Windows personnelle et les archives publiées restent inchangées.

# Qualification de la distribution

État au 7 décembre 2026.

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

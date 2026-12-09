# Génération réelle Linux CPU — 9 décembre 2026

Le [workflow GitHub](https://github.com/RemiDev-cell/VoiceStudio-partage/actions/runs/48256515568) a réussi sur Ubuntu 24.04 x86_64/glibc 2.39, avec le commit `db1e5411cb141fc10242b6761478b1a2d4671fb8`. Les trois MP3 ci-dessous ont été fabriqués sur cette machine Linux indépendante, avec les modèles téléchargés et vérifiés par empreinte. Les prises Windows acceptées n’ont pas été réutilisées comme sortie audio.

Le serveur a été lancé par `Demarrer-Linux.sh`. Les textes sont passés par la route d’import de l’application, puis par les demandes de génération HTTP utilisées par l’espace partagé. Le moteur Chatterbox V3 a effectivement été chargé et a synthétisé les six voix. Les trois MP3 ont été téléchargés par la route de l’application et décodés sur Linux ; mono 24 kHz, niveaux non silencieux, valeurs finies et absence de saturation numérique dans ces fichiers. Le serveur a été arrêté après le test.

| Voix | Audio réel | Durée audio | Temps de demande |
|---|---|---:|---:|
| John - eng / Lucy - eng | [Anglais](validation_linux_anglais.mp3) | 4,81 s | 151,39 s |
| Luis - esp / Alicia - esp | [Espagnol](validation_linux_espagnol.mp3) | 5,79 s | 75,49 s |
| Violetta - it / Marco - it | [Italien](validation_linux_italien.mp3) | 15,89 s | 150,56 s |

Les `.txt` portant le même nom contiennent les répliques ; les `.json` correspondants conservent les réponses de l’application et les repères temporels. Le premier temps comprend le chargement à froid du modèle ; tous excluent l’installation et le téléchargement. Total des trois demandes : **377,44 s pour 26,49 s d’audio**. Ce sont des mesures sur ce serveur, pas des garanties de performance pour une autre machine.

La recette Luis–Alicia est bien appliquée : gain recalculé de −3,03 dB pour Luis et 0 dB pour Alicia, pauses et raccords de la recette acceptée. Ce gain est propre à ce texte ; il ne devient pas un réglage fixe des profils. Les deux répliques italiennes utilisent les textes et références des exceptions approuvées, avec leurs paramètres conservés.

La transcription automatique hors ligne retrouve intégralement les quatre répliques anglaises et espagnoles. Le modèle Tiny obtient 85,1 % de similarité de mots sur chacune des deux répliques italiennes ; le contrôle complémentaire avec Small obtient 100 % pour Violetta et 89,8 % pour Marco, contre 100 % et 87,5 % sur les phrases équivalentes des prises Windows acceptées. Ces scores comportent des erreurs de segmentation et de reconnaissance ; ils ne constituent pas une note d’accent ou de naturel. Les résultats détaillés figurent dans les deux rapports `verification_*.json`. L’écoute reste nécessaire pour juger la prosodie et la ressemblance.

## Conditions et portée

Machine GitHub : deux processeurs logiques Intel Xeon Platinum 8573C, 7,75 Gio de RAM, aucun GPU, calcul limité à deux threads. Le banc de qualification prépare les environnements directement après diagnostic ; l’installateur utilisateur aurait refusé cette machine, inférieure aux seuils conservateurs de 16 Go RAM et 35 Go disponibles. Ces seuils ne sont pas abaissés. Ce test n’établit pas une recommandation pour un poste utilisateur de 8 Go et ne valide pas toute l’installation interactive sur ce petit runner.

La préparation des dépendances natives, l’import des six profils et 48 références, le téléchargement des modèles, le lancement, la génération HTTP et l’export MP3 ont été exercés. Le CPU est fonctionnel pour une production différée, avec des temps de calcul importants sur cette petite machine. L’accélération Linux/NVIDIA CUDA, les longs dialogues, les autres distributions et les fonctions optionnelles de VoiceStudio restent à tester séparément.

Un premier essai avait échoué dans le banc de test avant la synthèse : après fermeture, le port initial n’était pas immédiatement réutilisable et l’application avait correctement choisi le suivant. Le contrôle réservait encore l’ancien. Le banc réserve désormais un port libre ; aucune correction du moteur, des voix ou des recettes audio n’a été nécessaire.

`resultat_linux.json` contient les empreintes des MP3, modèles et mesures. `sources_testees.json` conserve les empreintes du code testé. Les références, profils, recettes acceptées, installation personnelle et archives antérieures sont conservés sans changement.

Pour reproduire le test depuis GitHub : **Actions → Linux — generation audio reelle → Run workflow**, sur `main`. Ce workflow manuel télécharge les poids et conserve ses MP3 et journaux pendant sept jours. Le contrôle habituel Windows/Mac/Linux reste sans synthèse ; il vérifie les dépendances, imports, interfaces et lanceurs. Les présents fichiers de preuve restent dans le dépôt après expiration des artefacts temporaires.

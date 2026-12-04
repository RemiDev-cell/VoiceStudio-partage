# Plan d’intégration

## 1. Compléter le catalogue

Lucy (eng) et John (eng) sont acceptés pour l’anglais. Attendre les références homme/femme pour français, espagnol, allemand, italien, japonais et chinois mandarin. Pour chaque voix : préparer un profil séparé, conserver les originaux, créer un essai continu, puis enregistrer la validation de l’utilisateur. Privilégier des références parlant naturellement dans la langue et l’accent souhaités.

## 2. Relier les profils à VoiceStudio

Choisir une version de VoiceStudio après audit du code et des possibilités d’intégration. La version utilisée pour les essais était 0.5.6 avec un adaptateur local modifié ; ce dépôt n’est pas un export complet de cet adaptateur ni de l’installation personnelle.

Créer chaque profil à partir de son fichier `profil_*.json` et de la référence neutre. Conserver la bibliothèque expressive et ajouter le routage explicite d’une référence par réplique. Les champs du profil ne suffisent pas à eux seuls à activer ce routage dans l’interface native.

Rendre les réglages indépendants des anciens identifiants privés. Le traitement validé pour Lucy (eng) et John (eng) doit s’appliquer aux nouvelles générations de leur texte, tout en préservant les anciennes prises.

## 3. Préparer l’installation autonome

Créer un diagnostic préalable, puis des procédures adaptées à Windows et aux Mac réellement compatibles. Vérifier les dépendances du backend complet, les moyens de calcul et les performances avant de choisir CUDA, MPS ou CPU. Ne pas déclarer une compatibilité ou une vitesse sans essai représentatif.

Télécharger les modèles depuis les versions et empreintes retenues ; ne pas les ajouter à Git. Le diagnostic et les explications de toute adaptation doivent précéder l’installation. Une machine insuffisante ne doit pas recevoir silencieusement un autre moteur ou des voix dégradées.

## 4. Qualifier et diffuser

Comparer les nouveaux rendus aux passages acceptés. Vérifier les transitions, la prosodie et les accents avec des locuteurs des langues concernées. Tester les installations sur de vraies machines destinataires. Préserver les données de l’utilisateur lors des mises à jour.

Le dépôt reste privé pendant cette préparation. Aucune invitation, publication publique ou mise en ligne du logiciel n’est incluse dans la seule création du dépôt.

## Profils par langue

Les profils anglais portent les noms **Lucy (eng)** et **John (eng)**. L’essai de transfert anglais vers espagnol n’est pas retenu. Les futurs profils espagnols, comme ceux des autres langues, seront créés à partir de nouveaux échantillons fournis par l’utilisateur. Ne pas appliquer l’ajustement espagnol expérimental aux profils anglais validés. Les identifiants, fichiers et réglages audio de ces deux profils restent identiques.

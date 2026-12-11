# Reprise par un agent IA

## Objectif et état actuel

Maintenir une distribution isolée de VoiceStudio que les collègues puissent cloner et installer. Ce dépôt public contient les sources archivées, l’interface compilée, les lanceurs Windows x64, Mac Apple Silicon et Linux x86_64/glibc, le diagnostic et dix voix validées : Lucy - eng, John - eng, Luis - esp, Alicia - esp (espagnol d’Amérique latine), Violetta - it et Marco - it (italien, versions corrigées), Pierre - fr et Sophie - fr (français, V5), Hans - all et Livia - all (allemand, méthode V5). Les quatre autres emplacements attendent des échantillons fournis par l’utilisateur. Consulter `VALIDATION.md` pour distinguer les plateformes réellement testées des parcours restant à qualifier.

## Sources de référence

1. `catalogue_voix.json` : noms, identifiants stables, statuts et emplacements en attente.
2. `voix/*/reglages_valides.json` : paramètres et traitement acceptés par l’utilisateur.
3. Les MP3 acceptés et leurs textes : référence de rendu à conserver.
4. `voix/*/reference_validee/plan.json` et les segments bruts : prises exactes, graines et ordre des intentions.
5. `provenance_moteur.json` et `projet.json` : modèles, empreintes et versions sources.

## Préserver la validation

- Ne pas modifier une version validée silencieusement. Créer une nouvelle version pour tout changement de voix ou de recette, puis produire un essai d’écoute.
- Garder les identifiants `8fa0d721` (Lucy - eng), `f121b871` (John - eng), `6da72fc6` (Luis), `c867fcac` (Alicia), `96d03129` (Violetta - it) et `8d449edc` (Marco - it).
- Une seule identité vocale par profil, avec sélection explicite d’une référence expressive par réplique. Ne pas présenter les huit références comme huit voix indépendantes ou comme un entraînement effectué.
- Les trois intentions validées sur un passage continu sont curiosité, réflexion et satisfaction ; les cinq autres références sont conservées.
- Recalculer les gains pour les nouveaux textes. Conserver les pauses courtes, les petits fondus et l’absence de fond sonore ajouté.
- Exporter chaque audio avec le même nom de base que son texte, seule l’extension change. Préserver les exports précédents ; ne pas concaténer des documents distincts sans demande.
- Ne pas réintroduire l’ancienne sélection de voix de catalogue abandonnée par l’utilisateur.

## Installation destinataire

Avant toute installation ou tout téléchargement important : diagnostiquer système, architecture, RAM, GPU/mémoire vidéo et espace libre ; examiner les exigences réelles du moteur et de la version de VoiceStudio retenue. L’environnement source utilisait Windows/CUDA ; ne pas recopier ses dépendances CUDA telles quelles sur macOS ou sur CPU.

Si une reproduction satisfaisante est impossible sur la machine, présenter les limites et les adaptations envisageables au collègue **avant** l’installation et attendre son choix. Un moteur pouvant fonctionner sur CPU ne prouve pas à lui seul que toute l’application est compatible avec la machine.

Réaliser les travaux dans une instance et un dossier séparés. Ne pas toucher à l’installation personnelle d’origine, à ses profils, à ses projets ou à ses données. Ne pas importer une base de données ou un ancien paquet de transfert personnel dans ce dépôt.

## Dépôt et diffusion

Maintenir le dépôt public. L’utilisateur a confirmé le 9 décembre 2026 que le passage en public est volontaire et a demandé de conserver cette visibilité. Cette décision remplace l’ancienne consigne de dépôt privé : ne pas rétablir la confidentialité sans nouvelle demande explicite et ne pas redemander confirmation du seul fait que les mises à jour demandées sont publiées dans ce dépôt public. Cela n’autorise ni invitation automatique de collaborateurs ni ajout de profils personnels. Ne jamais ajouter de secret, fichier `.env`, identifiant de connexion, chemin privé, cache ou poids de modèle volumineux au dépôt. Les modèles doivent être référencés par version et empreinte.

Conserver les notices des logiciels utilisés et la documentation de provenance et de droits de chaque référence vocale. La visibilité publique du dépôt et la licence du moteur ne valent pas attribution d’une licence libre aux références ; ne pas inventer d’autorisation ou de licence absente des sources.

## Vérification

Exécuter `python scripts/verifier_catalogue.py` après toute modification du catalogue ou de ses fichiers. Les contrôles techniques ne remplacent pas une validation d’écoute pour la ressemblance, l’accent ou la prosodie.

Exécuter aussi `python -m unittest discover -s tests -v`. Préserver l’extensibilité du catalogue : aucun contrôle ne doit limiter le nombre de profils à deux ni exiger huit intentions pour une nouvelle voix. Les profils livrés et validés, eux, conservent leurs huit références. Toute voix ajoutée localement doit survivre au réimport des profils livrés.

Les archives `vendor/` sont des sources immuables vérifiées par empreinte. Les adaptations se font dans `partage/`, sans modifier les sources personnelles ni celles archivées. Régénérer `SHA256SUMS.txt` après toute modification de fichier livré, avec des fins de ligne LF. Aucun téléchargement de modèle, import de profil ou écriture de données avant le diagnostic et le choix du destinataire.

## Dialogues Luis–Alicia validés

Conserver `dialogues/Luis_Alicia_v1/reglages_valides.json` et son essai accepté. La recette est déclarée dans `projet.json` et appliquée par `partage/dialogue.py` puis `partage/jobs.py` pour ces deux identifiants en espagnol. Recalculer le gain relatif sur chaque nouveau texte ; ne pas figer l’atténuation de 1,47 dB de l’essai de référence. Préserver les profils individuels et ne pas appliquer cette recette aux autres couples sans validation.

## Violetta V2 validée

La V2 de 57,35 secondes est acceptée. Préserver son exception par texte/référence dans `generation_overrides`, transmise par `partage/catalogue.py` puis appliquée par `partage/generation.py` dans le worker. Le guidage 0,55 et la température 0,5 concernent la seule phrase corrigée de curiosité ; ne pas les imposer aux autres prises ou aux autres profils. Violetta est incluse dans l’archive 1.0.0-rc.3 ; l’archive précédente 1.0.0-rc.2 est conservée. Marco - it est également validé et conservé dans `voix/Marco_v2/`.

## Marco - it validé

La prise corrigée de 57,31 secondes est acceptée. Préserver son exception par texte/référence dans `generation_overrides` : guidage 0,55, température 0,5, graine 20261204 pour son ouverture de curiosité. Les cinq autres prises gardent leurs réglages. Les deux profils italiens sont inclus dans 1.0.0-rc.3 ; conserver les archives antérieures et ne pas les remplacer.

## Publication 1.0.0-rc.3

Archive commune Windows x64 / Mac Apple Silicon avec six profils acceptés. Les contrôles CI vérifient la présence de chaque profil dans l’API ainsi que la conservation de ses références, paramètres et exceptions de génération. Vérifier la CI du commit exact livré avant publication. Préserver les versions rc.1 et rc.2. La génération complète sur Mac/MPS physique reste à qualifier.

## Linux dans la branche main

Préserver `Installer-Linux.sh` et `Demarrer-Linux.sh` (LF, exécutables). Le diagnostic bloque glibc trop ancienne, musl, ARM/32 bits et ressources insuffisantes avant tout téléchargement. CPU explicite ou CUDA 12.4 selon le matériel ; backend PyTorch CPU, index moteur choisi par mode. Ne pas modifier les pilotes ni le Python global. Le job Ubuntu 24.04 contrôle le bootstrap uv officiel, les dépendances natives, l’import des six profils et le lanceur Linux. La synthèse Linux/CPU a réussi avec les six voix le 9 décembre 2026 ; conserver les preuves dans `validation/linux-cpu-20261209/`. Le workflow manuel `qualification-linux-audio.yml` reproduit le test avec modèles réels et MP3 ; le contrôle courant reste léger. L’installation complète et la synthèse CUDA ont aussi réussi dans Ubuntu/Docker/WSL2 : conserver `validation/linux-cuda-wsl2-20261209/` et distinguer ce test du pilote NVIDIA d’un poste démarrant directement sous Linux, encore non testé. Docker n’est pas une dépendance de l’installation Linux proposée. Le banc CPU CI utilise une machine inférieure aux seuils utilisateur ; ne pas en déduire une baisse des minimums RAM/disque. Les archives publiées rc.1/rc.2/rc.3 restent inchangées ; Linux est disponible par clonage de main.

La reprise des modèles dans `partage/install.py` conserve les fragments `.part`, vérifie les plages HTTP et valide la taille et SHA-256 avant utilisation. Ne jamais relâcher TLS ou les empreintes pour contourner une coupure de transfert. Un fichier final existant différent n’est pas remplacé automatiquement. Conserver les tests de reprise réelle et de refus de contenu incohérent.

## Qualification autonome Linux/NVIDIA native

`Tester-Linux-NVIDIA.sh` est le point d’entrée pour un collègue : diagnostic natif, CUDA obligatoire, confirmation avant téléchargement, instance neuve distincte, trois MP3 et archive de retour. Conserver le refus WSL/conteneur et l’absence de repli sur CPU. Les rapports partagés sont construits par liste autorisée dans `installer/native_validation_report.py` ; les journaux bruts, configurations et bases restent locaux. Conserver l’archive d’échec et les résultats partiels, sans les déclarer validés. Voir `docs/TEST_LINUX_NVIDIA.md`. Une réussite des tests de fixtures n’est pas une preuve de synthèse NVIDIA native ; attendre le rapport réel du collègue avant d’élargir la qualification.

## Noms des profils espagnols

`6da72fc6` porte le nom `Luis - esp` et `c867fcac` le nom `Alicia - esp`. Conserver les anciens noms comme alias d’import TXT, les identifiants et les chemins historiques. Le réimport actualise uniquement le champ `name` des profils livrés portant encore l’ancien nom ; il préserve les noms personnalisés et les autres données. La recette Luis–Alicia reste sélectionnée par identifiants. Ne pas modifier les paramètres ou audios lors d’un renommage.

## Noms des profils anglais

`f121b871` porte le nom `John - eng` et `8fa0d721` le nom `Lucy - eng`. Conserver les anciens noms avec `(eng)` et les prénoms seuls comme alias d’import, les identifiants, les fichiers et tous les réglages validés. La migration des anciens noms suit le même mécanisme que pour les profils espagnols.

## Français V5 — rc.4 du 10 décembre 2026

Pierre - fr (`51a5f653`) et Sophie - fr (`806f8426`) sont acceptés par Rémi avec les réglages V5 et leur dialogue de 42,3 secondes. Conserver `voix/Pierre_v5`, `voix/Sophie_v5` et `dialogues/Pierre_Sophie_V5_v1`. La publication de la rc.4 avec huit voix est explicitement demandée le 10 décembre 2026, ainsi que l’ajout ciblé des deux profils dans l’instance locale du propriétaire. Conserver les archives rc.1 à rc.3 ; les autres profils locaux restent inchangés.

Préserver les références expressives originales et le post-traitement V5 dans `partage/voice_processing.py`, relayé par le catalogue, les jobs et le backend. Les gains sont recalculés pour les nouveaux textes ; les égalisations légères par intention sont conservées. Ne pas reprendre le conditionnement neutre fixe de la V4, rejetée pour manque d’expressivité. Le guidage 0,5 de Sophie concerne une seule phrase et sa référence exacte, pas les autres textes. La recette française est sélectionnée par les deux identifiants en français ; ne pas modifier la recette espagnole.

Les tests `test_french_processing.py` vérifient le catalogue, le réimport, les exceptions et le rejeu réel du dialogue accepté dans le chemin de rendu partagé, à partir de ses prises brutes. Sans dépendances audio, seuls les tests DSP sont ignorés ; `installer/ci_smoke.py` les exécute après installation du backend. Une preuve locale de traitement ne qualifie pas de nouvelles synthèses sur Mac ou Linux. La demande explicite de publication publique est enregistrée dans les provenances des sources. Le service de création et la licence d’origine restent non communiqués ; aucune licence libre des enregistrements n’est inventée.

## Allemand accepté — préparation du 11 décembre 2026

Hans - all (`b56ff438`) et Livia - all (`74c4a3a0`) sont acceptés avec leur dialogue de 35,64 s. Préserver `voix/Hans_v1`, `voix/Livia_v1`, `dialogues/Hans_Livia_v1`, les graines exactes par texte/référence et les courbes propres aux deux voix. Réglages V5, gains recalculés. Préparation locale uniquement : aucune publication ni commit demandé à cette étape. L’ajout personnel est préparé et testé sur une copie isolée ; ne pas le considérer appliqué.

## Autorisation de publication allemande — 11 décembre 2026

Rémi demande explicitement l’ajout personnel de Hans - all et Livia - all et la publication de la distribution GitHub. Cette autorisation remplace les restrictions de préparation ci-dessus. La rc.5 comporte dix voix et cinq langues ; conserver rc.1–rc.4, les profils antérieurs, les exceptions italiennes et les dialogues validés espagnol/français. Les références et les prises allemandes acceptées restent identiques.

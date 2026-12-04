# Reprise par un agent IA

## Objectif et état actuel

Préparer une distribution de VoiceStudio que les collègues puissent cloner et configurer de manière autonome. Ce dépôt privé conserve actuellement deux voix anglaises validées : Lucy (eng) et John (eng). Les douze autres emplacements attendent des échantillons fournis par l’utilisateur. Le dépôt ne contient pas encore le logiciel complet ni un installateur terminé.

## Sources de référence

1. `catalogue_voix.json` : noms, identifiants stables, statuts et emplacements en attente.
2. `voix/*/reglages_valides.json` : paramètres et traitement acceptés par l’utilisateur.
3. Les MP3 acceptés et leurs textes : référence de rendu à conserver.
4. `voix/*/reference_validee/plan.json` et les segments bruts : prises exactes, graines et ordre des intentions.
5. `provenance_moteur.json` et `projet.json` : modèles, empreintes et versions sources.

## Préserver la validation

- Ne pas modifier une version validée silencieusement. Créer une nouvelle version pour tout changement de voix ou de recette, puis produire un essai d’écoute.
- Garder les identifiants `8fa0d721` (Lucy (eng)) et `f121b871` (John (eng)).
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

Maintenir le dépôt privé. La création de ce dépôt privé a été autorisée ; cela ne vaut pas demande de publication publique ni invitation automatique de collaborateurs. Ne jamais ajouter de secret, fichier `.env`, identifiant de connexion, chemin privé, cache ou poids de modèle volumineux au dépôt. Les modèles doivent être référencés par version et empreinte.

Conserver les notices des logiciels utilisés et documenter les droits de chaque référence vocale avant une éventuelle diffusion publique. La licence du moteur ne vaut pas licence des références.

## Vérification

Exécuter `python scripts/verifier_catalogue.py` après toute modification du catalogue ou de ses fichiers. Les contrôles techniques ne remplacent pas une validation d’écoute pour la ressemblance, l’accent ou la prosodie.

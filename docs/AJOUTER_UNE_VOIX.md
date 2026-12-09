# Ajouter une voix sans remplacer les profils validés

## Dans une instance installée

Le formulaire de l’espace partagé crée un identifiant neuf, conserve les originaux dans `data/voice-sources/<id>/`, prépare les références mono 24 kHz dans `data/voices/`, puis ajoute le profil à `data/shared-catalogue.json` et à la base VoiceStudio propre à cette instance. Aucun fichier du dépôt ni profil livré n’est remplacé. Les profils supplémentaires sont conservés au démarrage et après réimport du catalogue.

Choisir un nom explicite avec la langue, par exemple `Sofia (esp)`. Une référence neutre est obligatoire ; les autres intentions sont optionnelles et apparaissent seulement si un échantillon a été fourni. Chaque personne et chaque langue possède son propre profil. Les paramètres initiaux sont ceux du moteur partagé, mais leur pertinence pour la nouvelle voix doit être validée à l’écoute. Tester curiosité, réflexion et satisfaction sur un passage continu avant de déclarer ce profil accepté.

## Intégrer une nouvelle voix au dépôt public

Un agent doit préparer une nouvelle bibliothèque sous `voix/<Nom>_v1/`, sur le schéma des voix existantes, sans modifier leurs fichiers :

1. Garder les références originales et les copies préparées, avec les SHA-256 et la langue native.
2. Créer un `profil_<Nom>.json` avec un identifiant unique, puis un fichier d’expressions indiquant `language_id`, `default_style`, `styles` et `generation`. Ne conserver que les intentions réellement fournies ; une seule suffit techniquement.
3. Produire un essai, son texte et le plan des segments bruts, puis obtenir la validation d’écoute. Conserver la recette dans `reglages_valides.json`.
4. Ajouter une entrée à `catalogue_voix.json` avec les chemins `path`, `profile_file`, `expressions_file`, `settings`, le nom, l’identifiant, la langue et `status: accepted`. Retirer l’emplacement correspondant de `pending` uniquement lorsque la voix est acceptée. Ne pas limiter le nombre de profils à la grille initiale.
5. Recalculer `SHA256SUMS.txt` avec `python scripts/actualiser_empreintes.py`, exécuter le vérificateur et les tests, puis tester l’import dans une instance séparée. Vérifier les droits des échantillons avant leur diffusion.

Le vérificateur accepte un nombre variable de voix et d’intentions. Le moteur conserve la langue du profil ; il ne transforme pas automatiquement les deux profils anglais en profils espagnols. Les langues hors des 23 identifiants Chatterbox exigent un adaptateur ou un moteur supplémentaire et une qualification dédiée.

Les adaptations appartiennent à `partage/`, séparément des sources VoiceStudio archivées. Les nouvelles voix acceptées sont importées au prochain démarrage ; les profils locaux existants restent présents. Si une référence validée a changé localement, l’import s’arrête au lieu de l’écraser.

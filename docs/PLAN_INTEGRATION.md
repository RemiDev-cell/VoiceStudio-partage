# État de l’intégration

Les lanceurs Windows x64 et Mac Apple Silicon, le diagnostic préalable, les environnements séparés, l’import des profils et l’espace de dialogue expressif sont livrés. Les sources exactes et l’interface compilée sont dans `vendor/` ; les adaptations sont dans `partage/`.

Voir `../VALIDATION.md` pour les essais réalisés et les limites, notamment la qualification audio Mac encore nécessaire. Le mode CPU n’est pas présenté comme équivalent en vitesse à CUDA.

Lucy (eng), John (eng), Luis, Alicia, Violetta - it et Marco - it (versions corrigées) sont les six voix acceptées ; Luis et Alicia sont les profils masculin et féminin espagnols d’Amérique latine. L’essai de transfert anglais-vers-espagnol est abandonné. Les prochains profils seront préparés à partir d’échantillons natifs distincts, selon `AJOUTER_UNE_VOIX.md`. Les huit emplacements encore en attente ne constituent pas une limite au nombre de voix ou de langues.

Prochaines qualifications : écoute sur Mac Apple Silicon réel, essais sur une machine CPU destinataire, puis validation des futurs profils avec des locuteurs de chaque langue. Ne pas retoucher les références ou recettes acceptées sans créer une nouvelle version et obtenir une nouvelle validation.

Violetta V2 est conservée pour la prochaine archive publiée, avec l’exception de génération de sa phrase corrigée. Marco - it est également accepté ; les deux voix italiennes sont incluses dans le catalogue courant et préparent la prochaine archive publiée.

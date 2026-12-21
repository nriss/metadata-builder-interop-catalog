### Objectif

Générer le **catalogue des spécifications d'interopérabilité** (le fichier d'agrégation `SpecificationMetadataList`) à partir de la documentation des métadonnées publiée dans l'IG [Catalogue de métadonnées d'interopérabilité](https://nriss.github.io/metadata-interop-catalog/main/ig/).

Cet IG est en cours d'initialisation : il ne contient pour l'instant que le plan de travail ci-dessous.

### Plan

#### 1. Un script de collecte et de génération

Un script qui interroge les flux `package-feed.xml` et en extrait **l'ensemble des informations utiles** pour produire le catalogue :

* [https://interop.esante.gouv.fr/package-feed.xml](https://interop.esante.gouv.fr/package-feed.xml)
* [https://interop.esante.gouv.fr/ig/package-feed.xml](https://interop.esante.gouv.fr/ig/package-feed.xml)
* [https://interop.esante.gouv.fr/ig/fhir/package-feed.xml](https://interop.esante.gouv.fr/ig/fhir/package-feed.xml)
* [https://interop.esante.gouv.fr/ig/cda/package-feed.xml](https://interop.esante.gouv.fr/ig/cda/package-feed.xml)
* [https://interop.esante.gouv.fr/ig/hl7v2/package-feed.xml](https://interop.esante.gouv.fr/ig/hl7v2/package-feed.xml)

Pour chaque spécification, le script alimente les éléments du modèle logique `SpecificationMetadata` qui peuvent l'être depuis les flux (titre, description, identifiant, version, date de dernière publication, liens, etc.), puis fusionne le résultat avec le fichier annexe ci-dessous. Il produit un fichier JSON unique conforme à `SpecificationMetadataList`.

#### 2. Un fichier annexe des informations manquantes

Un fichier annexe (par exemple YAML ou JSON, versionné dans ce dépôt) qui contient **toutes les informations absentes des `package-feed.xml`**, par exemple :

* les éléments non disponibles dans les flux : `categorie`, `tag`, `domaine`, `porteur`, `masque`, descriptions rédigées ;
* les spécifications qui ne sont pas encore au format IG (donc sans `package-feed.xml`), ajoutées « en dur » ;
* les corrections ou surcharges ponctuelles de valeurs issues des flux.

#### Étapes prévues

| Étape | Contenu | Statut |
| --- | --- | --- |
| 0 | Initialisation de l'IG à partir de [IG-modele](https://github.com/ansforge/IG-modele), workflow CI, plan | Fait |
| 1 | Inventaire des champs disponibles dans les `package-feed.xml` et mapping vers `SpecificationMetadata` | À faire |
| 2 | Écriture du script de collecte | À faire |
| 3 | Définition du format et constitution du fichier annexe | À faire |
| 4 | Intégration du script dans la CI et publication du fichier d'agrégation | À faire |

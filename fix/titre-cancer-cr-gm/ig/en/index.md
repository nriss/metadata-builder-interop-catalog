# Accueil - Générateur du catalogue de spécifications d'interopérabilité v0.1.0

## Accueil

 
There is no translation page available for the current page, so it has been rendered in the default language 

### Objectif

Générer le **catalogue des spécifications d'interopérabilité** (le fichier d'agrégation `SpecificationMetadataList`) à partir de la documentation des métadonnées publiée dans l'IG [Catalogue de métadonnées d'interopérabilité](https://nriss.github.io/metadata-interop-catalog/main/ig/).

Cet IG est en cours de construction : le script de collecte existe, le fichier annexe reste à constituer.

### Plan

#### 1. Un script de collecte et de génération

Un script qui interroge les flux `package-feed.xml` et en extrait **l'ensemble des informations utiles** pour produire le catalogue :

* [https://interop.esante.gouv.fr/package-feed.xml](https://interop.esante.gouv.fr/package-feed.xml)
* [https://interop.esante.gouv.fr/ig/package-feed.xml](https://interop.esante.gouv.fr/ig/package-feed.xml)
* [https://interop.esante.gouv.fr/ig/fhir/package-feed.xml](https://interop.esante.gouv.fr/ig/fhir/package-feed.xml)
* [https://interop.esante.gouv.fr/ig/cda/package-feed.xml](https://interop.esante.gouv.fr/ig/cda/package-feed.xml)
* [https://interop.esante.gouv.fr/ig/hl7v2/package-feed.xml](https://interop.esante.gouv.fr/ig/hl7v2/package-feed.xml)

Pour chaque spécification, il lit aussi la ressource `ImplementationGuide` de l'IG (par exemple [celle de MSSanté](https://interop.esante.gouv.fr/ig/fhir/mss/ImplementationGuide-ans.fhir.fr.mss.json)) pour le titre, la description et le contact, et son `package-list.json` pour le ci-build. Le script alimente les éléments du modèle logique `SpecificationMetadata` qui peuvent l'être depuis les flux (titre, description, identifiant, version, date de dernière publication, liens, etc.), puis fusionne le résultat avec le fichier annexe ci-dessous. Il produit un fichier JSON unique conforme à `SpecificationMetadataList`.

#### 2. Un fichier annexe des informations manquantes

Un fichier annexe (par exemple YAML ou JSON, versionné dans ce dépôt) qui contient **toutes les informations absentes des `package-feed.xml`**, par exemple :

* les éléments non disponibles dans les flux : `categorie`, `tag`, `domaine`, `porteur`, `masque`, descriptions rédigées ;
* les spécifications qui ne sont pas encore au format IG (donc sans `package-feed.xml`), ajoutées « en dur » ;
* les corrections ou surcharges ponctuelles de valeurs issues des flux.

#### Étapes prévues

| | | |
| :--- | :--- | :--- |
| 0 | Initialisation de l'IG à partir de[IG-modele](https://github.com/ansforge/IG-modele), workflow CI, plan | Fait |
| 1 | Inventaire des champs disponibles dans les`package-feed.xml`et mapping vers`SpecificationMetadata`: voir[Données manquantes dans les package-feed](donnees-manquantes.md) | Fait |
| 2 | Écriture du script de collecte ([`scripts/generate_catalog.py`](https://github.com/nriss/metadata-builder-interop-catalog/blob/main/scripts/generate_catalog.py)) | Fait |
| 3 | Définition du format et constitution du fichier annexe :[`catalogue-supplement.yml`](https://github.com/nriss/metadata-builder-interop-catalog/blob/main/input/data/catalogue-supplement.yml)(`tag`,`categorie`,`domaine`; le reste est à compléter), fusionné par le script ; section`ajouts`pour les volets CDA hors IG | En cours |
| 4 | Intégration du script dans un workflow GitHub qui publie`specifications.json`sur la branche[`catalog-data`](https://github.com/nriss/metadata-builder-interop-catalog/tree/catalog-data) | Fait |
| 5 | Validation de`specifications.json`avec le validateur FHIR contre le modèle logique (workflow, non bloquant) | Fait |


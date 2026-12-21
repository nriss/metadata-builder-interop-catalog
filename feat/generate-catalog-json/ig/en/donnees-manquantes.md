# Données manquantes dans les package-feed - Générateur du catalogue de spécifications d'interopérabilité v0.1.0

## Données manquantes dans les package-feed

 
There is no translation page available for the current page, so it has been rendered in the default language 

**⚙️ Contenu technique**: cette page s'adresse aux développeurs et aux mainteneurs du catalogue.

### Données manquantes dans les package-feed

Cette page recense, pour chaque élément du modèle logique [`SpecificationMetadata`](https://nriss.github.io/metadata-interop-catalog/main/ig/StructureDefinition-specification-metadata.html), ce que le [script de génération](https://github.com/nriss/metadata-builder-interop-catalog/blob/main/scripts/generate_catalog.py) obtient des `package-feed.xml` et ce qui doit être ajouté ailleurs, dans le fichier annexe prévu à l'étape suivante.

Le fichier généré, `specifications.json`, est publié par le workflow [Génération du catalogue](https://github.com/nriss/metadata-builder-interop-catalog/actions/workflows/generate-catalog.yml) sur la branche [`catalog-data`](https://github.com/nriss/metadata-builder-interop-catalog/tree/catalog-data). Les éléments absents des flux y sont laissés vides : `null` pour une valeur, `[]` pour une liste.

#### Ce que contient un item de package-feed.xml

Chaque `<item>` fournit uniquement : `title` (`<identifiant du package>#<version>`), `description`, `link` (vers `package.tgz`), `dc:creator`, `pubDate`, `fhir:version`, `fhir:kind` et `fhir:details`. Les flux listent **toutes les versions** de chaque package ; le script ne retient que la dernière version stable (à défaut, la dernière pré-version : ballot, snapshot…).

#### Correspondance et manques, élément par élément

| | | | | |
| :--- | :--- | :--- | :--- | :--- |
| `identifiant` | 1..1 | Renseigné | Partie du`title`avant`#` |   |
| `version` | 1..1 | Renseigné | Partie du`title`après`#` |   |
| `dateDernierePublication` | 1..1 | Renseigné | `pubDate`de l'item retenu, au format AAAA-MM-JJ |   |
| `description` | 1..1 | Renseigné, à vérifier | `description`de l'item retenu,**telle quelle**. C'est le texte de la version publiée (ex. « Publication 3.2.0 du guide d'implémentation… » ou « Version ballot pour mise en concertation… »), pas une présentation stable de la spécification | Descriptions rédigées, courtes et valables d'une version à l'autre |
| `liens.specification` | 1..1 | Renseigné | `link`sans`/<version>/package.tgz`, soit l'URL de la dernière version sans numéro de version |   |
| `standard` | 0..* | Partiel | Déduit du préfixe de l'identifiant :`ans.fhir.fr.`→ FHIR,`ans.cda.fr.`→ CDA,`ans.hl7v2.fr.`→ HL7v2 | Les identifiants`ans.fr.*`(modèles métier, terminologies, documentation, doctrine, NOS, MOS, PDLGC, sécurisation du transport) ne permettent pas de déduire le standard |
| `porteur[].name` | 1..* | Partiel | `dc:creator`(aujourd'hui « ANS » pour tous les items) | Vérifier le porteur réel de chaque spécification (InteropSanté, HL7 Europe, etc.) |
| `porteur[].type` | 1..* | **Manquant** | Aucune information dans les flux | Rôle(s) : mainteneur, auteur, point de contact |
| `porteur[].contact` | 0..1 | **Manquant** | Aucune information dans les flux | E-mail ou page de contact |
| `titre` | 1..1 | **Manquant** | Le`title`d'un item ne contient que l'identifiant du package, pas le titre lisible | Titre de chaque spécification (ex. « Service d'accès aux soins »). Il figure dans le`package.json`de l'archive`package.tgz`: piste pour automatiser |
| `liens.historique` | 0..1 | **Manquant** | Aucune information dans les flux | Page`change-log.html`de l'IG ou page du volet sur esante.gouv.fr |
| `liens.ciBuild` | 0..1 | **Manquant** | Aucune information dans les flux | URL de la version ci-build. Le`publication-request.json`de chaque IG la porte (`ci-build`) |
| `liens.source` | 0..1 | **Manquant** | Aucune information dans les flux | URL du dépôt GitHub de la spécification |
| `tag` | 0..* | **Manquant** | Aucune information dans les flux | Rattachement à un ensemble de référence (ex. CI-SIS) |
| `categorie` | 0..* | **Manquant** | Aucune information dans les flux | Catégories métier (Biologie, Imagerie, Vaccination, etc.) |
| `domaine` | 0..* | **Manquant** | Aucune information dans les flux | Domaines HL7 ou IHE |
| `masque` | 0..1 | Non généré | Élément optionnel, absent du JSON : la spécification est affichée par défaut | Masquer les packages qui ne sont pas des spécifications (voir ci-dessous) |

#### Points d'attention constatés

* **Packages qui ne sont pas des spécifications** : les flux contiennent aussi des IGs de documentation ou de ressources (par exemple `ans.fr.documentation`, `ans.fr.doctrine`, `ans.fr.terminologies`, `ans.fr.nos`, `ans.fr.mos`). Le script les reprend tous ; le fichier annexe devra indiquer ceux à masquer (`masque = true`).
* **Versions en pré-publication** : quand un package n'a jamais été publié en version stable, c'est sa dernière pré-version qui est retenue (par exemple `ans.fhir.fr.document-core`, `ans.fhir.fr.eprescription`, `ans.fhir.fr.tdmi`, `ans.fr.mos`). À confirmer : afficher ou non ces spécifications.
* **Un package, plusieurs entrées possibles** : le même IG peut exister sous plusieurs identifiants (par exemple `ans.fhir.fr.document-core`, `ans.cda.fr.document-core` et `ans.fr.document-core`). Chacun donne une entrée distincte ; le fichier annexe devra préciser comment les regrouper ou les distinguer par le titre.
* **Incohérences dans les flux** : le script signale les items dont la version du `title` diffère de celle du `link` (par exemple `ans.fr.nos#1.2.0` dont le lien pointe vers `1.1.0`) ; le message est visible dans les logs du workflow.
* **Spécifications non IG** : celles qui n'ont pas de `package-feed.xml` (voir la [liste](https://nriss.github.io/metadata-interop-catalog/main/ig/specs-non-ig.html)) n'apparaissent pas du tout dans le fichier généré ; elles seront ajoutées via le fichier annexe.


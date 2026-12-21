# Données manquantes dans les package-feed - Générateur du catalogue de spécifications d'interopérabilité v0.1.0

## Données manquantes dans les package-feed

 
There is no translation page available for the current page, so it has been rendered in the default language 

**⚙️ Contenu technique**: cette page s'adresse aux développeurs et aux mainteneurs du catalogue.

### Données manquantes dans les package-feed

Cette page recense, pour chaque élément du modèle logique [`SpecificationMetadata`](https://nriss.github.io/metadata-interop-catalog/main/ig/StructureDefinition-specification-metadata.html), ce que le [script de génération](https://github.com/nriss/metadata-builder-interop-catalog/blob/main/scripts/generate_catalog.py) obtient des `package-feed.xml` et ce qui doit être ajouté ailleurs, dans le fichier annexe prévu à l'étape suivante.

Le fichier généré, `specifications.json`, est publié par le workflow [Génération du catalogue](https://github.com/nriss/metadata-builder-interop-catalog/actions/workflows/generate-catalog.yml) sur la branche [`catalog-data`](https://github.com/nriss/metadata-builder-interop-catalog/tree/catalog-data). Le script y applique d'abord le fichier de supplément `input/data/catalogue-supplement.yml` (une valeur non vide du supplément remplace la valeur automatique ; `liens` est fusionné clé par clé). Les éléments absents des flux et du supplément sont **omis** du JSON (pas de `null` ni de tableau vide, que le JSON FHIR n'admet pas). La section `ajouts` du supplément permet en outre d'ajouter des spécifications qui n'ont pas de flux (voir plus bas).

#### Ce que contiennent les sources

Chaque IG publie la ressource FHIR `ImplementationGuide` ([exemple : mss](https://interop.esante.gouv.fr/ig/fhir/mss/ImplementationGuide-ans.fhir.fr.mss.json)) que le script lit pour `title`, `description` et `contact` (pour les IGs sans version stable, elle est lue dans le dossier de la version, ex. `…/0.1.0-ballot/`). Le `package-list.json` ([exemple](https://interop.esante.gouv.fr/ig/fhir/mss/package-list.json)) n'est lu que pour le ci-build, absent de l'`ImplementationGuide`. Son champ `category` (« Clinical Documents », « Care Planning »…) est la catégorie du registre HL7 : il ne correspond ni aux codes de `categorie` ni à ceux de `domaine` et n'est **pas repris**.

Chaque `<item>` du flux fournit uniquement : `title` (`<identifiant du package>#<version>`), `description`, `link` (vers `package.tgz`), `dc:creator`, `pubDate`, `fhir:version`, `fhir:kind` et `fhir:details`. Les flux listent **toutes les versions** de chaque package ; le script ne retient que la dernière version stable (à défaut, la dernière pré-version : ballot, snapshot…).

#### Correspondance et manques, élément par élément

| | | | | |
| :--- | :--- | :--- | :--- | :--- |
| `identifiant` | 1..1 | Renseigné | Partie du`title`avant`#` |   |
| `version` | 1..1 | Renseigné | Partie du`title`après`#` |   |
| `dateDernierePublication` | 1..1 | Renseigné | `pubDate`de l'item retenu, au format AAAA-MM-JJ |   |
| `description` | 1..1 | Renseigné, à vérifier | `description`de la ressource`ImplementationGuide`, à défaut`description`du flux. Texte technique de l'IG, pas toujours rédigé pour un lecteur non technique | Descriptions rédigées, courtes et valables d'une version à l'autre |
| `liens.specification` | 1..1 | Renseigné | `link`sans`/<version>/package.tgz`, soit l'URL de la dernière version sans numéro de version |   |
| `standard` | 0..* | Partiel | Déduit du préfixe de l'identifiant :`ans.fhir.fr.`→ FHIR,`ans.cda.fr.`→ CDA,`ans.hl7v2.fr.`→ HL7v2 | Les identifiants`ans.fr.*`(modèles métier, terminologies, documentation, doctrine, NOS, MOS, PDLGC, sécurisation du transport) ne permettent pas de déduire le standard |
| `porteur[].name` | 1..* | Partiel | `dc:creator`(aujourd'hui « ANS » pour tous les items), à défaut le porteur par défaut du supplément (ANS) | Vérifier le porteur réel de chaque spécification (InteropSanté, HL7 Europe, etc.) |
| `porteur[].type` | 1..* | Défaut (supplément) | Aucune information dans les flux. Section`defauts.porteur`du supplément : ANS est`Mainteneur`,`Auteur`et`PointDeContact`pour toutes les spécifications | Rôles réels de chaque spécification quand ils diffèrent (valeur saisie dans le supplément) |
| `porteur[].contact` | 0..1 | Partiel | E-mail s'il existe dans`contact[].telecom`de l'`ImplementationGuide`, sinon le premier lien. Au 21/12/2026, seul l'IG Annuaire a un e-mail ; les autres ont la page générique`https://esante.gouv.fr`. Le contact de l'IG ePrescription, qui liste aussi l'ANS et l'adresse du service client Annuaire, est remplacé dans le supplément par celui d'InteropSanté | E-mail ou page de contact propre à chaque spécification |
| `titre` | 1..1 | Renseigné | `title`de la ressource`ImplementationGuide` |   |
| `liens.historique` | 0..1 | Renseigné | `<liens.specification>history.html`: page d'historique standard de tout IG publié (ex.[mss](https://interop.esante.gouv.fr/ig/fhir/mss/history.html)) ; les 32 URLs répondaient en HTTP 200 au 21/12/2026 |   |
| `liens.ciBuild` | 0..1 | Renseigné | Absent de l'`ImplementationGuide`:`path`de l'entrée`current`du`package-list.json` |   |
| `liens.source` | 0..1 | Renseigné, à vérifier | **Déduit**de l'URL du ci-build (`package-list.json`)`https://<org>.github.io/<repo>/…`→`https://github.com/<org>/<repo>`. Faux si l'IG est un sous-dossier d'un dépôt (ex.`sas`: dépôt`IG-fhir`) | Confirmer l'URL du dépôt de chaque spécification |
| `tag` | 0..* | Partiel (supplément) | Aucune information dans les flux. Première proposition dans[`catalogue-supplement.yml`](https://github.com/nriss/metadata-builder-interop-catalog/blob/main/input/data/catalogue-supplement.yml), fusionnée par le script ; liste vide quand rien de vraisemblable | Validation par les porteurs et complétion : Rattachement à un ensemble de référence (ex. CI-SIS) |
| `categorie` | 0..* | Partiel (supplément) | Aucune information dans les flux. Première proposition dans[`catalogue-supplement.yml`](https://github.com/nriss/metadata-builder-interop-catalog/blob/main/input/data/catalogue-supplement.yml), fusionnée par le script ; liste vide quand rien de vraisemblable | Validation par les porteurs et complétion : Catégories métier (Biologie, Imagerie, Vaccination, etc.) |
| `domaine` | 0..* | Partiel (supplément) | Aucune information dans les flux. Première proposition dans[`catalogue-supplement.yml`](https://github.com/nriss/metadata-builder-interop-catalog/blob/main/input/data/catalogue-supplement.yml), fusionnée par le script ; liste vide quand rien de vraisemblable | Validation par les porteurs et complétion : Domaines HL7 ou IHE |
| `masque` | 0..1 | Partiel (supplément) | Élément optionnel, omis du JSON par défaut (spécification affichée). Renseigné à`true`dans le supplément pour`ans.fr.nos`(Nomenclatures des objets de santé, obsolète) | Masquer les autres packages qui ne sont pas des spécifications (voir ci-dessous) |

#### Points d'attention constatés

* **Packages qui ne sont pas des spécifications** : les flux contiennent aussi des IGs de documentation ou de ressources (par exemple `ans.fr.documentation`, `ans.fr.doctrine`, `ans.fr.terminologies`, `ans.fr.nos`, `ans.fr.mos`). Le script les reprend tous ; le supplément indique ceux à masquer (`masque: true`). Seul NOS (`ans.fr.nos`, obsolète) l'est pour l'instant ; les autres sont à décider.
* **Versions en pré-publication** : quand un package n'a jamais été publié en version stable, c'est sa dernière pré-version qui est retenue (par exemple `ans.fhir.fr.document-core`, `ans.fhir.fr.eprescription`, `ans.fhir.fr.tdmi`, `ans.fr.mos`). À confirmer : afficher ou non ces spécifications.
* **Un package, plusieurs entrées possibles** : le même IG peut exister sous plusieurs identifiants (par exemple `ans.fhir.fr.document-core`, `ans.cda.fr.document-core` et `ans.fr.document-core`). Chacun donne une entrée distincte ; le fichier annexe devra préciser comment les regrouper ou les distinguer par le titre.
* **Incohérences dans les flux** : le script signale les items dont la version du `title` diffère de celle du `link` (par exemple `ans.fr.nos#1.2.0` dont le lien pointe vers `1.1.0`) ; le message est visible dans les logs du workflow.
* **Spécifications non IG** : celles qui n'ont pas de `package-feed.xml` (voir la [liste](https://nriss.github.io/metadata-interop-catalog/main/ig/specs-non-ig.html)) ne sont pas dans les flux. 30 volets CDA du CI-SIS ont été ajoutés à la main (section `ajouts` du supplément, identifiants = code du volet, ex. `CSE-CS24`, `AVC`, vérifiés le 21/12/2026 contre l'[espace de publication](https://esante.gouv.fr/offres-services/ci-sis/espace-publication)) : leur description reprend le titre, leur contact et le rôle du porteur sont absents, et les trois certificats CSE-CS8/9/24 partagent le même lien. Les IGs publiés hors de `interop.esante.gouv.fr`, sans `package-feed.xml`, sont aussi ajoutés à la main : FR Core (`hl7.fhir.fr.core`, publié sur `hl7.fr`, porteur InteropSanté). Le porteur d'ePrescription est aussi InteropSanté, saisi dans le supplément. Les autres spécifications non IG (Arden, KOS, FHIR, HL7v2, annexes, transport) restent à ajouter. Quand un de ces volets passera au format IG, retirer son ajout pour éviter un doublon.

#### Validation du fichier généré

Le workflow valide `specifications.json` avec le [validateur FHIR](https://github.com/hapifhir/org.hl7.fhir.core) contre le modèle logique `SpecificationMetadataList` de l'IG des métadonnées (script `scripts/validate_catalog.sh`, lançable en local : `scripts/validate_catalog.sh specifications.json`). Le rapport est dans le résumé du job. Cette étape est **non bloquante** : le fichier est publié même s'il reste des erreurs.

Au 21/12/2026, le fichier généré (62 spécifications) est conforme au modèle logique : le validateur ne signale aucune erreur. C'est le porteur par défaut (ANS : mainteneur, auteur, point de contact) qui satisfait `porteur.type` (1..*) ; il reste à confirmer pour chaque spécification.


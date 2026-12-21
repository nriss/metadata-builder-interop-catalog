#!/usr/bin/env bash
# Valide specifications.json avec le validateur FHIR (HL7) contre le modèle logique SpecificationMetadataList
# publié dans l'IG https://nriss.github.io/metadata-interop-catalog/main/ig/
#
# Usage : scripts/validate_catalog.sh <specifications.json> [dossier de travail]
# Prérequis : java (17+), curl. Le validateur est téléchargé dans le dossier de travail s'il est absent.
set -euo pipefail

FILE="${1:?usage: validate_catalog.sh <specifications.json> [dossier de travail]}"
WORK="${2:-${TMPDIR:-/tmp}/catalog-validator}"
MODEL_PACKAGE="${MODEL_PACKAGE:-https://nriss.github.io/metadata-interop-catalog/main/ig/package.tgz}"

mkdir -p "$WORK"
if [ ! -f "$WORK/validator_cli.jar" ]; then
  curl -fsSL -o "$WORK/validator_cli.jar" \
    https://github.com/hapifhir/org.hl7.fhir.core/releases/latest/download/validator_cli.jar
fi
curl -fsSL -o "$WORK/model.tgz" "$MODEL_PACKAGE"

# -tx n/a : pas de serveur de terminologie ; les ValueSets du modèle sont locaux au package
java -jar "$WORK/validator_cli.jar" "$FILE" -version 4.0.1 -ig "$WORK/model.tgz" -tx n/a \
  -output-style compact 2>&1 | tee "$WORK/report.txt"
# code de sortie = celui du validateur (non nul s'il y a des erreurs), grâce à pipefail

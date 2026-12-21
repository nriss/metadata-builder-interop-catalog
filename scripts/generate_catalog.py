#!/usr/bin/env python3
"""Génère le fichier d'agrégation SpecificationMetadataList à partir des package-feed.xml.

Modèle : https://nriss.github.io/metadata-interop-catalog/main/ig/ (SpecificationMetadataList).

Règles :
- une entrée par package (identifiant) présent dans au moins un flux ;
- la version retenue est la plus haute version stable (semver, sans suffixe de pré-release) ;
  s'il n'existe que des pré-versions (ballot, ci-build...), la plus haute pré-version est retenue ;
- chaque IG est complété par sa ressource ImplementationGuide-<id>.json (titre, description, contact)
  et par son package-list.json (uniquement pour le ci-build, absent de l'ImplementationGuide, et le dépôt déduit) ;
- les champs encore absents sont omis du JSON (pas de null ni de tableau vide, comme l'exige le JSON FHIR) ;
- la section `ajouts` du supplément ajoute des spécifications sans flux (contrôle des champs obligatoires) ;
- les URL des package-feed.xml sont listées dans la section `flux` du supplément (input/data/catalogue-supplement.yml) ;
- le fichier de supplément (input/data/catalogue-supplement.yml) complète ou remplace les valeurs automatiques ;
- dépendance unique : PyYAML (pip install pyyaml), pour lire le supplément.

Usage : python3 scripts/generate_catalog.py [-o sortie.json] [-s supplement.yml]
"""
import argparse
import json
import re
import sys
import urllib.request
import os
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

RESOURCE_TYPE = (
    "https://interop.esante.gouv.fr/ig/fhir/metadata-interop-catalog/"
    "StructureDefinition/specification-metadata-list"
)
NS_DC = "{http://purl.org/dc/elements/1.1/}"
SEMVER = re.compile(r"^(\d+)\.(\d+)(?:\.(\d+))?(?:-([0-9A-Za-z.-]+))?(?:\+.*)?$")
# standard déduit du préfixe de l'identifiant de package ; ans.fr.* est ambigu (modèle métier, terminologies...)
STANDARD_BY_PREFIX = {"ans.fhir.fr.": "FHIR", "ans.cda.fr.": "CDA", "ans.hl7v2.fr.": "HL7v2"}


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "metadata-builder-interop-catalog"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def semver_key(version):
    """Clé de tri : une version stable l'emporte toujours sur une pré-release, puis semver."""
    m = SEMVER.match(version)
    if not m:
        return None
    major, minor, patch, pre = m.groups()
    nums = (int(major), int(minor), int(patch or 0))
    return (1 if pre is None else 0, nums, pre or "")


def parse_feed(url, xml_bytes):
    root = ET.fromstring(xml_bytes)
    for item in root.iter("item"):
        title = (item.findtext("title") or "").strip()
        if "#" not in title:
            continue
        pkg, version = title.split("#", 1)
        link = (item.findtext("link") or "").strip()
        pub = item.findtext("pubDate")
        yield {
            "id": pkg,
            "version": version,
            "description": (item.findtext("description") or "").strip() or None,
            "link": link,
            "creator": (item.findtext(NS_DC + "creator") or "").strip() or None,
            "date": parsedate_to_datetime(pub).date().isoformat() if pub else None,
            "feed": url,
        }


def spec_url(link, version):
    """https://…/mss/0.1.0/package.tgz -> https://…/mss/ (sans numéro de version)."""
    m = re.match(r"^(.*/)([^/]+)/package\.tgz$", link)
    if not m:
        return None
    if m.group(2) != version:
        print(f"AVERTISSEMENT: version du titre ({version}) différente de celle du lien ({link})", file=sys.stderr)
    return m.group(1)


def clean_url(url):
    """Normalise les doubles « / » (hors « https:// »)."""
    return re.sub(r"(?<!:)/{2,}", "/", url) if url else None


def fetch_package_list(base_url):
    """Télécharge <base>package-list.json ; retourne None (avec avertissement) en cas d'erreur."""
    url = base_url + "package-list.json"
    try:
        return json.loads(fetch(url))
    except Exception as e:  # réseau, HTTP, JSON invalide : on garde les valeurs du flux
        print(f"AVERTISSEMENT: package-list.json inaccessible ({url}) : {e}", file=sys.stderr)
        return None


def github_repo_url(ci_build):
    """https://<org>.github.io/<repo>/... -> https://github.com/<org>/<repo> (valeur déduite)."""
    m = re.match(r"^https://([^./]+)\.github\.io/([^/]+)/", (ci_build or "") + "/")
    return f"https://github.com/{m.group(1)}/{m.group(2)}" if m else None


def fetch_implementation_guide(spec):
    """Télécharge ImplementationGuide-<id>.json de la version retenue.

    Essaie d'abord la racine de l'IG (version courante), puis le dossier de la version
    (utile pour les IGs qui n'ont encore qu'une pré-version, ex. ballot)."""
    name = f"ImplementationGuide-{spec['identifiant']}.json"
    base = spec["liens"]["specification"]
    errors = []
    for url in (base + name, f"{base}{spec['version']}/{name}"):
        try:
            ig = json.loads(fetch(url))
        except Exception as e:  # HTTP 404, réseau, JSON invalide
            errors.append(f"{url} : {e}")
            continue
        if ig.get("version") != spec["version"]:
            errors.append(f"{url} : version {ig.get('version')} différente de {spec['version']}")
            continue
        return ig
    print(f"AVERTISSEMENT: ImplementationGuide introuvable pour {spec['identifiant']} ({'; '.join(errors)})",
          file=sys.stderr)
    return None


def contact_of(ig):
    """Meilleur contact de l'IG : e-mail si présent, sinon premier lien (ex. https://esante.gouv.fr)."""
    values = [t.get("value", "").strip() for c in ig.get("contact", []) for t in c.get("telecom", [])]
    values = [v for v in values if v]
    return next((v for v in values if "@" in v), values[0] if values else None)


def enrich_from_ig(spec, ig):
    """Complète une spécification avec la ressource ImplementationGuide publiée."""
    if ig.get("title"):
        spec["titre"] = ig["title"].strip()
    if ig.get("description"):
        spec["description"] = ig["description"].strip()
    if not spec["dateDernierePublication"] and ig.get("date"):
        spec["dateDernierePublication"] = ig["date"][:10]
    contact = contact_of(ig)
    if contact:
        if not spec["porteur"]:
            name = next((c.get("name") for c in ig.get("contact", []) if c.get("name")), ig.get("publisher"))
            spec["porteur"] = [{"name": name, "contact": None, "type": []}]
        for porteur in spec["porteur"]:
            porteur["contact"] = contact


def enrich_ci_build(spec, plist):
    """Le ci-build n'est pas dans l'ImplementationGuide : on le lit dans le package-list.json."""
    ci = next((e for e in plist.get("list", []) if e.get("version") == "current"), None)
    if ci and ci.get("path"):
        spec["liens"]["ciBuild"] = clean_url(ci["path"])
        spec["liens"]["source"] = github_repo_url(spec["liens"]["ciBuild"])


def build(items):
    best = {}
    for it in items:
        key = semver_key(it["version"])
        if key is None:
            print(f"AVERTISSEMENT: version non semver ignorée : {it['id']}#{it['version']}", file=sys.stderr)
            continue
        cur = best.get(it["id"])
        if cur is None or key > cur[0]:
            best[it["id"]] = (key, it)
    specs = []
    for pkg in sorted(best):
        it = best[pkg][1]
        base = spec_url(it["link"], it["version"])
        standard = next((s for p, s in STANDARD_BY_PREFIX.items() if pkg.startswith(p)), None)
        specs.append({
            "titre": None,
            "description": it["description"],
            "dateDernierePublication": it["date"],
            "identifiant": pkg,
            "version": it["version"],
            "liens": {
                "historique": base + "history.html" if base else None,  # page standard de tout IG publié
                "ciBuild": None,
                "source": None,
                "specification": base,
            },
            "standard": [standard] if standard else [],
            "tag": [],
            "categorie": [],
            "domaine": [],
            "porteur": [{"name": it["creator"], "contact": None, "type": []}] if it["creator"] else [],
        })
    for spec in specs:
        if spec["liens"]["specification"]:
            ig = fetch_implementation_guide(spec)
            if ig:
                enrich_from_ig(spec, ig)
            plist = fetch_package_list(spec["liens"]["specification"])
            if plist:
                enrich_ci_build(spec, plist)
    return {"resourceType": RESOURCE_TYPE, "specifications": specs}


DEFAULT_SUPPLEMENT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "input", "data", "catalogue-supplement.yml")
SUPPLEMENT_FIELDS = {"titre", "description", "dateDernierePublication", "version", "liens", "standard",
                     "tag", "categorie", "domaine", "porteur", "masque"}


def is_empty(value):
    return value is None or value == [] or value == ""


def load_yaml_strict(path):
    """Lit le YAML en refusant les clés dupliquées (yaml.safe_load garde silencieusement la dernière)."""
    import yaml  # PyYAML : importé ici pour que le reste du script n'en dépende pas

    class StrictLoader(yaml.SafeLoader):
        pass

    def construct_mapping(loader, node, deep=False):
        seen = set()
        for key_node, _ in node.value:
            key = loader.construct_object(key_node, deep=deep)
            if key in seen:
                sys.exit(f"ERREUR: clé dupliquée « {key} » dans {path} (ligne {key_node.start_mark.line + 1})")
            seen.add(key)
        return yaml.SafeLoader.construct_mapping(loader, node, deep)

    StrictLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, construct_mapping)
    with open(path, encoding="utf-8") as f:
        return yaml.load(f, Loader=StrictLoader) or {}


def apply_supplement(catalog, path):
    """Fusionne le supplément : une valeur non vide du supplément remplace la valeur automatique.

    `liens` est fusionné clé par clé. Les entrées vides ne modifient rien."""
    content = load_yaml_strict(path)
    supplement = content.get("specifications") or {}
    ajouts = content.get("ajouts") or {}
    by_id = {s["identifiant"]: s for s in catalog["specifications"]}
    for ident, extra in supplement.items():
        spec = by_id.get(ident)
        if spec is None:
            print(f"AVERTISSEMENT: supplément : identifiant inconnu des flux : {ident}", file=sys.stderr)
            continue
        for key, value in (extra or {}).items():
            if key not in SUPPLEMENT_FIELDS:
                print(f"AVERTISSEMENT: supplément : champ inconnu {key} pour {ident}", file=sys.stderr)
            elif key == "liens":
                spec["liens"].update({k: v for k, v in value.items() if not is_empty(v)})
            elif not is_empty(value):
                spec[key] = value
    print(f"Supplément appliqué : {len(supplement)} entrées ({path})", file=sys.stderr)

    apply_ajouts(catalog, by_id, ajouts)
    apply_defauts(catalog, (content.get("defauts") or {}).get("porteur") or [])


def apply_defauts(catalog, porteurs):
    """Porteurs par défaut (section `defauts.porteur` du supplément), appliqués à toutes les spécifications.

    Un porteur de même nom sans rôle reçoit les rôles par défaut (son contact est conservé) ;
    une spécification sans aucun porteur reçoit les porteurs par défaut. Les valeurs explicites priment."""
    for spec in catalog["specifications"]:
        for default in porteurs:
            existing = next((p for p in spec["porteur"] if p.get("name") == default.get("name")), None)
            if existing is not None:
                if is_empty(existing.get("type")):
                    existing["type"] = list(default.get("type") or [])
                if is_empty(existing.get("contact")):
                    existing["contact"] = default.get("contact")
            elif not spec["porteur"]:
                spec["porteur"].append({"name": default.get("name"), "contact": default.get("contact"),
                                        "type": list(default.get("type") or [])})
    print(f"Porteurs par défaut appliqués : {len(porteurs)}", file=sys.stderr)


REQUIRED_AJOUT_FIELDS = ("titre", "description", "version", "dateDernierePublication")


def apply_ajouts(catalog, by_id, ajouts):
    """Ajoute les spécifications absentes des flux (ex. volets CDA publiés en PDF), saisies à la main.

    Les champs obligatoires du modèle sont contrôlés : une erreur arrête la génération."""
    errors = []
    for ident, extra in ajouts.items():
        extra = extra or {}
        if ident in by_id:
            errors.append(f"ajout {ident} : identifiant déjà présent (flux ou autre ajout)")
            continue
        missing = [f for f in REQUIRED_AJOUT_FIELDS if is_empty(extra.get(f))]
        if is_empty((extra.get("liens") or {}).get("specification")):
            missing.append("liens.specification")
        if missing:
            errors.append(f"ajout {ident} : champ(s) obligatoire(s) manquant(s) : {', '.join(missing)}")
            continue
        spec = {
            "titre": None, "description": None, "dateDernierePublication": None,
            "identifiant": ident, "version": None,
            "liens": {"historique": None, "ciBuild": None, "source": None, "specification": None},
            "standard": [], "tag": [], "categorie": [], "domaine": [], "porteur": [],
        }
        for key, value in extra.items():
            if key not in SUPPLEMENT_FIELDS:
                print(f"AVERTISSEMENT: ajout : champ inconnu {key} pour {ident}", file=sys.stderr)
            elif key == "liens":
                spec["liens"].update(value)
            else:
                spec[key] = value
        catalog["specifications"].append(spec)
        by_id[ident] = spec
    if errors:
        sys.exit("ERREUR:\n  " + "\n  ".join(errors))
    print(f"Ajouts manuels : {len(ajouts)} entrées", file=sys.stderr)


def check_unique_ids(catalog):
    """Arrête la génération si un identifiant apparaît plusieurs fois dans le catalogue."""
    seen, dups = set(), []
    for sp in catalog["specifications"]:
        ident = sp["identifiant"]
        if ident in seen and ident not in dups:
            dups.append(ident)
        seen.add(ident)
    if dups:
        sys.exit("ERREUR: identifiant(s) en double dans le catalogue : " + ", ".join(dups))


def prune(value):
    """Supprime récursivement les null, listes et objets vides : en JSON FHIR, une valeur absente est omise."""
    if isinstance(value, dict):
        pruned = {k: prune(v) for k, v in value.items()}
        return {k: v for k, v in pruned.items() if not is_empty(v) and v != {}}
    if isinstance(value, list):
        return [v for v in (prune(i) for i in value) if not is_empty(v) and v != {}]
    return value


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("-o", "--output", default="specifications.json")
    ap.add_argument("-s", "--supplement", default=DEFAULT_SUPPLEMENT,
                    help="fichier de supplément YAML (ignoré s'il n'existe pas)")
    args = ap.parse_args()
    if not os.path.exists(args.supplement):
        sys.exit(f"ERREUR: fichier de supplément introuvable ({args.supplement}) : il contient la liste des flux")
    feeds = load_yaml_strict(args.supplement).get("flux") or []
    if not feeds:
        sys.exit(f"ERREUR: section `flux` absente ou vide dans {args.supplement}")
    items = []
    for url in feeds:
        found = list(parse_feed(url, fetch(url)))
        print(f"{url}: {len(found)} entrées", file=sys.stderr)
        items.extend(found)
    catalog = build(items)
    if os.path.exists(args.supplement):
        apply_supplement(catalog, args.supplement)
    else:
        print(f"Pas de supplément ({args.supplement})", file=sys.stderr)
    check_unique_ids(catalog)
    catalog["specifications"].sort(key=lambda sp: sp["identifiant"])
    catalog = prune(catalog)  # JSON FHIR : pas de null ni de tableau vide
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(catalog, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"{len(catalog['specifications'])} spécifications écrites dans {args.output}", file=sys.stderr)


if __name__ == "__main__":
    main()

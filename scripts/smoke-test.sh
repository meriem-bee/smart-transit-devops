#!/usr/bin/env bash
# Smoke test APRÈS déploiement — Étudiant 4 (appelé par le stage "Smoke Test" de Jenkins)
# Vérifie, DANS le cluster, que :
#  1) validation-service joint booking-service par son nom de Service (communication inter-services)
#  2) la version servie par booking-service est bien celle qui vient d'être construite
#  3) validation-service est prêt (/ready)
# Usage : ./scripts/smoke-test.sh <tag>   (KUBECONFIG doit pointer vers le cluster)
set -euo pipefail
TAG="${1:?Usage : $0 <tag>}"

kubectl exec -i deploy/validation-service -- python - <<PYTHON
import json, urllib.request as u
v = json.load(u.urlopen("http://booking-service:8000/health", timeout=5))["version"]
assert v == "${TAG}", "version servie " + v + " au lieu de ${TAG}"
print("OK : validation-service joint booking-service, version", v)
print("OK : /ready ->", u.urlopen("http://localhost:8000/ready", timeout=5).read().decode())
PYTHON

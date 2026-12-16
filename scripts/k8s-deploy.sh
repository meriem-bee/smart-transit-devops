#!/usr/bin/env bash
# Deploie toute l'application — Etudiante 5
# Usage : ./scripts/k8s-deploy.sh <registry> <tag>
set -euo pipefail
REGISTRY="${1:?Usage : $0 <registry> <tag>}"
TAG="${2:?Usage : $0 <registry> <tag>}"
echo "== Deploiement de la version $TAG (registry : $REGISTRY)"

kubectl get secret transit-secret >/dev/null 2>&1 || {
  echo "ERREUR : le Secret transit-secret n'existe pas" >&2
  exit 1
}

kubectl apply -f k8s/app/configmap.yaml
kubectl apply -f k8s/postgres/
kubectl rollout status deployment/postgres --timeout=180s

for svc in booking-service validation-service; do
  sed -e "s|__REGISTRY__|${REGISTRY}|g" -e "s|__TAG__|${TAG}|g" "k8s/app/${svc}.yaml" | kubectl apply -f -
done

kubectl rollout status deployment/booking-service --timeout=180s
kubectl rollout status deployment/validation-service --timeout=180s
kubectl get deployments,pods,services
echo "== Version $TAG deployee"
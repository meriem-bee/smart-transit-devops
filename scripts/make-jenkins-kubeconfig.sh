#!/usr/bin/env bash
# Fabrique le kubeconfig que Jenkins utilisera pour déployer — Étudiant 4
# Usage (à la racine du dépôt, minikube démarré) : ./scripts/make-jenkins-kubeconfig.sh
set -euo pipefail

IP=$(minikube ip)                # ex. 192.168.49.2
OUT=kubeconfig-jenkins.yaml

# --flatten : certificats copiés DANS le fichier
kubectl config view --flatten --minify --context=minikube > "$OUT"

# Depuis le conteneur Jenkins, il faut l'adresse interne de minikube
sed -i "s|server: https://.*|server: https://${IP}:8443|" "$OUT"

grep "server:" "$OUT"
echo "OK : $OUT créé. NE PAS le commiter."

# =====================================================================
# Image Jenkins de l'equipe - etudiant 4 (CI/CD Engineer)
# Jenkins officiel + les outils dont le pipeline a besoin :
# python3 (Build / Test), docker CLI (Build / Push Images), kubectl (Deploy)
# =====================================================================
FROM jenkins/jenkins:lts-jdk17
USER root
# Python pour installer les dependances et lancer pytest (stages Build et Test)
RUN apt-get update \
 && apt-get install -y --no-install-recommends python3 python3-venv python3-pip curl ca-certificates \
 && rm -rf /var/lib/apt/lists/*
# Client Docker seul (le "moteur" reste celui du PC, partagee via /var/run/docker.sock)
COPY --from=docker:27-cli /usr/local/bin/docker /usr/local/bin/docker
# kubectl pour le stage Deploy : derniere version stable, comme le cluster minikube recent
# (machine Intel/AMD ; sur Mac M1/M2 remplacer amd64 par arm64)
# kubectl pour le stage Deploy
# Version fixee + delais et nouvelles tentatives : le build ne reste plus bloqué indéfiniment
ARG KUBECTL_VERSION=v1.36.1
RUN curl -fSL --retry 5 --retry-delay 3 --connect-timeout 20 --max-time 600 \
      -o /usr/local/bin/kubectl \
      "https://dl.k8s.io/release/${KUBECTL_VERSION}/bin/linux/amd64/kubectl" \
 && chmod +x /usr/local/bin/kubectl
# Plugins Jenkins installes d'avance (pipeline, Git, credentials, resultats de tests, vue des stages)
RUN jenkins-plugin-cli --plugins git workflow-aggregator credentials-binding junit pipeline-stage-view
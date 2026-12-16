// =====================================================================
// Jenkinsfile — Smart Transit & QR Ticketing — Étudiant 4 (CI/CD Engineer)
// Les 7 stages exigés par le sujet (section 3.4) + un smoke test après le déploiement.
// Si un stage échoue, les suivants ne s'exécutent PAS : un test en échec empêche le déploiement.
// =====================================================================
pipeline {
    agent any

    options {
        disableConcurrentBuilds()                         // un seul déploiement à la fois
        buildDiscarder(logRotator(numToKeepStr: '15'))    // garder les 15 derniers builds
    }

    // Déclenchement AUTOMATIQUE : Jenkins interroge GitHub toutes les ~2 minutes
    // et lance le pipeline dès qu'un commit arrive sur main (push ou merge de PR).
    triggers {
        pollSCM('H/2 * * * *')
    }

    environment {
        REGISTRY = 'smarttransitteam'                     // compte Docker Hub de l'équipe (pas un secret)
        SERVICES = 'booking-service validation-service'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
                script {
                    env.GIT_SHORT = sh(script: 'git rev-parse --short HEAD', returnStdout: true).trim()
                    env.TAG = "${env.BUILD_NUMBER}-${env.GIT_SHORT}"   // ex. 12-2b70e0f
                }
                echo "Version construite : ${env.TAG}"
            }
        }

        stage('Build') {
            steps {
                sh '''
                    for svc in $SERVICES; do
                        python3 -m venv .venv-$svc
                        .venv-$svc/bin/pip install -q --upgrade pip
                        .venv-$svc/bin/pip install -q -r $svc/requirements-dev.txt
                        .venv-$svc/bin/python -m compileall -q $svc/app
                    done
                '''
            }
        }

        stage('Test') {
            steps {
                sh '''
                    for svc in $SERVICES; do
                        (cd $svc && ../.venv-$svc/bin/python -m pytest -q --junitxml=test-results.xml)
                    done
                '''
            }
            post {
                always {
                    junit allowEmptyResults: true, testResults: '**/test-results.xml'
                }
            }
        }

        stage('Build Docker Images') {
            steps {
                sh '''
                    for svc in $SERVICES; do
                        docker build --build-arg APP_VERSION=$TAG -t $REGISTRY/$svc:$TAG $svc
                    done
                '''
            }
        }

        stage('Tag Images') {
            steps {
                sh '''
                    for svc in $SERVICES; do
                        docker tag $REGISTRY/$svc:$TAG $REGISTRY/$svc:$GIT_SHORT   # identifiant du commit Git
                        docker tag $REGISTRY/$svc:$TAG $REGISTRY/$svc:latest       # pratique, mais jamais SEUL
                    done
                    docker images | grep -E "booking-service|validation-service" | head -6
                '''
            }
        }
        stage('Scan Images') {
            steps {
                sh '''
                    for svc in $SERVICES; do
                        docker run --rm \
                            -v /var/run/docker.sock:/var/run/docker.sock \
                            -v trivy-cache:/root/.cache/ \
                            aquasec/trivy:0.54.1 image --timeout 30m \
                            --db-repository public.ecr.aws/aquasecurity/trivy-db \
                            --scanners vuln --severity HIGH,CRITICAL --exit-code 0 --no-progress \
                            $REGISTRY/$svc:$TAG
                    done
                '''
            }
        }
        stage('Push Images') {
            steps {
                withCredentials([usernamePassword(credentialsId: 'dockerhub',
                                                  usernameVariable: 'DH_USER',
                                                  passwordVariable: 'DH_TOKEN')]) {
                                        sh '''
                        echo "$DH_TOKEN" | docker login -u "$DH_USER" --password-stdin
                        # 3 tentatives par push : une coupure reseau ne fait pas echouer tout le pipeline
                        push() {
                            for i in 1 2 3; do
                                docker push "$1" && return 0
                                echo "Push de $1 echoue (tentative $i/3), nouvel essai dans 15 s"
                                sleep 15
                            done
                            return 1
                        }
                        for svc in $SERVICES; do
                            push $REGISTRY/$svc:$TAG
                            push $REGISTRY/$svc:$GIT_SHORT
                            push $REGISTRY/$svc:latest
                        done
                    '''
                }
            }
        }

        stage('Deploy') {
            steps {
                withCredentials([file(credentialsId: 'kubeconfig', variable: 'KUBECONFIG')]) {
                    sh 'chmod +x scripts/k8s-deploy.sh && ./scripts/k8s-deploy.sh $REGISTRY $TAG'
                }
            }
        }

        stage('Smoke Test') {
            steps {
                withCredentials([file(credentialsId: 'kubeconfig', variable: 'KUBECONFIG')]) {
                    sh 'chmod +x scripts/smoke-test.sh && ./scripts/smoke-test.sh $TAG'
                }
            }
        }
    }

    post {
        always {
            sh 'docker logout || true'
            sh 'docker image prune -f || true'
        }
        success {
            echo "SUCCÈS : version ${env.TAG} testée, publiée et déployée dans Kubernetes."
        }
        failure {
            echo "ÉCHEC : les stages suivant l'erreur n'ont pas été exécutés ; la version en production est inchangée."
        }
    }
}

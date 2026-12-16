// Jenkinsfile — version 2 (CI + images versionnées) — Étudiant 4
pipeline {
    agent any

    options {
        disableConcurrentBuilds()
        buildDiscarder(logRotator(numToKeepStr: '15'))
    }

    environment {
        REGISTRY = 'smarttransitteam'                 // compte Docker Hub de l'équipe (pas un secret)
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

        stage('Push Images') {
            steps {
                withCredentials([usernamePassword(credentialsId: 'dockerhub',
                                                  usernameVariable: 'DH_USER',
                                                  passwordVariable: 'DH_TOKEN')]) {
                    sh '''
                        echo "$DH_TOKEN" | docker login -u "$DH_USER" --password-stdin
                        for svc in $SERVICES; do
                            docker push $REGISTRY/$svc:$TAG
                            docker push $REGISTRY/$svc:$GIT_SHORT
                            docker push $REGISTRY/$svc:latest
                        done
                    '''
                }
            }
        }
    }

    post {
        always {
            sh 'docker logout || true'
        }
    }
}

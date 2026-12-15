// Jenkinsfile — version 1 (CI) — Étudiant 4
pipeline {
    agent any

    options {
        disableConcurrentBuilds()
        buildDiscarder(logRotator(numToKeepStr: '15'))
    }

    environment {
        SERVICES = 'booking-service validation-service'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
                script {
                    env.GIT_SHORT = sh(script: 'git rev-parse --short HEAD', returnStdout: true).trim()
                    env.TAG = "${env.BUILD_NUMBER}-${env.GIT_SHORT}"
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
    }
}

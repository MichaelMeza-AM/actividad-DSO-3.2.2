pipeline {
    agent any

    stages {
        stage('Build') {
            steps {
                sh '''
                    python3 -m py_compile app.py
                    python3 -m venv .venv_ci
                    .venv_ci/bin/pip install -r requirements.txt
                '''
            }
        }

        stage('Test') {
            steps {
                sh '.venv_ci/bin/python -m unittest discover -v'
            }
        }

        stage('Analyze') {
            steps {
                script {
                    def scannerHome = tool 'SonarQube Scanner'
                    withSonarQubeEnv('SonarQubeLocal') {
                        sh "${scannerHome}/bin/sonar-scanner"
                    }
                }
            }
        }

        stage('Deploy') {
            steps {
                sh '''
                    JENKINS_NODE_COOKIE=dontKillMe nohup .venv_ci/bin/python -m flask --app app run --host=0.0.0.0 --port=5000 --no-reload > flask.log 2>&1 &
                    echo $! > flask.pid
                    sleep 3
                    .venv_ci/bin/python -c "import urllib.request; print(urllib.request.urlopen('http://127.0.0.1:5000/hello?name=TEST').read().decode())"
                '''
            }
        }

        stage('Security Test') {
            steps {
                sh '''
                    mkdir -p reports
                    curl -fsSL -o osv-scanner https://github.com/google/osv-scanner/releases/download/v2.7.1/osv-scanner_linux_amd64
                    chmod +x osv-scanner
                '''
                script {
                    def result = sh(
                        script: './osv-scanner scan source --format html --lockfile=requirements.txt > reports/osv-report.html',
                        returnStatus: true
                    )
                    if (result >= 127) {
                        error "OSV-Scanner falló con código ${result}"
                    }
                    sh 'test -s reports/osv-report.html'
                }
                sh '.venv_ci/bin/python zap_scan.py'
            }
        }
    }

    post {
        always {
            archiveArtifacts artifacts: 'reports/*.html', allowEmptyArchive: true
            sh '''
                if [ -f flask.pid ]; then
                    kill "$(cat flask.pid)" 2>/dev/null || true
                fi
            '''
        }
    }
}

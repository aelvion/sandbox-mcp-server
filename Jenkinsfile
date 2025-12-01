pipeline {
  agent any

  stages {
    stage('Setup') {
      steps {
        sh 'python -m venv .venv'
        sh '. .venv/bin/activate && pip install -r requirements-dev.txt'
      }
    }

    stage('Lint') {
      steps {
        sh '. .venv/bin/activate && make lint'
      }
    }

    stage('Test') {
      steps {
        sh '. .venv/bin/activate && make test'
      }
    }

    stage('Terraform Validate') {
      steps {
        sh '. .venv/bin/activate && make terraform-validate'
      }
    }

    stage('Terraform Plan') {
      when {
        expression { return env.BRANCH_NAME == 'main' }
      }
      steps {
        withCredentials([[$class: 'AmazonWebServicesCredentialsBinding', credentialsId: 'aws-creds']]) {
          sh '. .venv/bin/activate && make terraform-plan'
        }
      }
    }
  }
}

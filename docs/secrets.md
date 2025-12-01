# Secrets and credential strategy

- **AWS authentication**: prefer IAM Roles Anywhere or role assumption via CI (e.g., Jenkins with `aws-creds` binding) instead of long-lived access keys. Terraform backend uses the role to access S3/DynamoDB state.
- **ArgoCD access**: store an ArgoCD API token in the CI secret store; inject as environment variable (e.g., `ARGOCD_AUTH_TOKEN`) or Kubernetes secret referenced by the chart.
- **Container registry**: use ECR or a private registry with robot accounts. CI jobs should authenticate via OIDC or short-lived tokens, never commit credentials.
- **Jenkins pipeline secrets**: configure credentials in Jenkins credential store and reference them via bindings instead of environment variables in code.
- **Application configuration**: copy `.env.example` to `.env` for local development; production deployments should rely on Kubernetes secrets and config maps managed through Terraform/Helm.

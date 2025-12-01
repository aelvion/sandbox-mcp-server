.PHONY: install dev lint test format terraform-plan terraform-validate

install:
pip install -r requirements.txt

dev:
pip install -r requirements-dev.txt

lint:
ruff check mcp_server

test:
pytest

format:
ruff format mcp_server

terraform-validate:
cd infra/terraform/environments/dev && terraform init -backend=false && terraform validate

terraform-plan:
cd infra/terraform/environments/dev && terraform init && terraform plan

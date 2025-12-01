"""Application configuration settings."""

from pydantic import BaseSettings, Field


class Settings(BaseSettings):
    """Runtime settings loaded from environment variables."""

    app_name: str = Field(default="MCP Server")
    environment: str = Field(default="dev")
    broker_url: str = Field(default="redis://redis:6379/0")
    result_backend: str = Field(default="redis://redis:6379/1")
    jenkins_base_url: str = Field(default="http://jenkins:8080")
    argocd_server: str = Field(default="https://argocd.example.com")
    terraform_workdir: str = Field(default="infra/terraform/environments/dev")
    docker_registry: str = Field(default="registry.example.com")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


def get_settings() -> Settings:
    """Helper to provide settings instance."""

    return Settings()

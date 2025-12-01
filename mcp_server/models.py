"""Pydantic models for MCP server requests and responses."""

from datetime import datetime
from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field


class OperationStatus(str, Enum):
    """Job state enumeration."""

    pending = "pending"
    started = "started"
    success = "success"
    failure = "failure"


class BuildRequest(BaseModel):
    """Request to build a container image."""

    repository_url: str = Field(..., example="https://github.com/org/repo.git")
    branch: str = Field(default="main")
    dockerfile_path: str = Field(default="Dockerfile")


class DeployRequest(BaseModel):
    """Request to deploy or register a workload."""

    service_name: str = Field(..., example="payments")
    image_tag: str = Field(..., example="registry.example.com/payments:abc123")
    environment: str = Field(default="dev")
    replicas: int = Field(default=2, ge=1)


class JenkinsPipelineRequest(BaseModel):
    """Request to trigger a Jenkins pipeline."""

    job_name: str
    parameters: dict[str, str] = Field(default_factory=dict)


class ProvisionClusterRequest(BaseModel):
    """Request to provision infrastructure."""

    cluster_name: str
    kubernetes_version: str = Field(default="1.29")
    node_instance_type: str = Field(default="t3.medium")
    desired_capacity: int = Field(default=2, ge=1)


class DockerfileRequest(BaseModel):
    """Request details for generating a Dockerfile."""

    base_image: str = Field(default="python:3.11-slim")
    command: List[str] = Field(default_factory=lambda: ["uvicorn", "mcp_server.app:app", "--host", "0.0.0.0", "--port", "8000"])
    working_dir: str = Field(default="/app")
    exposed_ports: List[int] = Field(default_factory=lambda: [8000])
    copy_paths: List[str] = Field(default_factory=lambda: ["."])


class Route53Request(BaseModel):
    """DNS configuration request."""

    hostname: str
    hosted_zone_id: str
    target: str


class ArgoCDRegistrationRequest(BaseModel):
    """Request to register a service in ArgoCD."""

    application_name: str
    repository_url: str
    path: str = Field(default="infra/helm/charts/app")
    destination_namespace: str = Field(default="default")
    destination_cluster: str = Field(default="https://kubernetes.default.svc")


class OperationResponse(BaseModel):
    """Standard response containing job metadata."""

    task_id: str
    status: OperationStatus = OperationStatus.pending
    submitted_at: datetime
    detail: Optional[str] = None


class DockerfileResponse(BaseModel):
    """Generated Dockerfile content."""

    dockerfile: str
    base_image: str

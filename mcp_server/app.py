"""FastAPI application for the MCP server."""

from datetime import datetime
from typing import Any, Dict

from fastapi import Depends, FastAPI
from fastapi.responses import JSONResponse

from .config import Settings, get_settings
from .models import (
    ArgoCDRegistrationRequest,
    BuildRequest,
    DeployRequest,
    DockerfileRequest,
    DockerfileResponse,
    JenkinsPipelineRequest,
    OperationResponse,
    OperationStatus,
    ProvisionClusterRequest,
    Route53Request,
)
from .tasks import (
    build_image_task,
    celery_app,
    configure_dns_task,
    push_image_task,
    register_argocd_task,
    run_terraform_task,
    trigger_jenkins_task,
)

app = FastAPI(title="MCP Server")


@app.get("/healthz")
def health(settings: Settings = Depends(get_settings)) -> Dict[str, str]:
    """Lightweight health endpoint."""

    return {"status": "ok", "env": settings.environment}


@app.post("/build-image", response_model=OperationResponse)
def build_image(request: BuildRequest) -> OperationResponse:
    """Kick off an image build."""

    async_result = build_image_task.delay(request.dict())
    return OperationResponse(
        task_id=async_result.id,
        status=OperationStatus.pending,
        submitted_at=datetime.utcnow(),
    )


@app.post("/push-image", response_model=OperationResponse)
def push_image(request: DeployRequest) -> OperationResponse:
    """Push an already built image to the registry."""

    payload = {"image_tag": request.image_tag, "service_name": request.service_name}
    async_result = push_image_task.delay(payload)
    return OperationResponse(
        task_id=async_result.id,
        status=OperationStatus.pending,
        submitted_at=datetime.utcnow(),
    )


@app.post("/generate-dockerfile", response_model=DockerfileResponse)
def generate_dockerfile(request: DockerfileRequest) -> DockerfileResponse:
    """Generate a Dockerfile stub for the requested base image and commands."""

    lines = [f"FROM {request.base_image}", f"WORKDIR {request.working_dir}"]
    for path in request.copy_paths:
        lines.append(f"COPY {path} {request.working_dir}/")
    lines.append(f"CMD {' '.join(request.command)}")
    for port in request.exposed_ports:
        lines.append(f"EXPOSE {port}")
    dockerfile = "\n".join(lines)
    return DockerfileResponse(dockerfile=dockerfile, base_image=request.base_image)


@app.post("/trigger-jenkins", response_model=OperationResponse)
def trigger_jenkins(request: JenkinsPipelineRequest) -> OperationResponse:
    """Trigger a Jenkins pipeline asynchronously."""

    async_result = trigger_jenkins_task.delay(request.job_name, request.parameters)
    return OperationResponse(
        task_id=async_result.id,
        status=OperationStatus.pending,
        submitted_at=datetime.utcnow(),
    )


@app.post("/provision-cluster", response_model=OperationResponse)
def provision_cluster(request: ProvisionClusterRequest) -> OperationResponse:
    """Start Terraform provisioning for an EKS cluster."""

    async_result = run_terraform_task.delay(False)
    return OperationResponse(
        task_id=async_result.id,
        status=OperationStatus.pending,
        submitted_at=datetime.utcnow(),
        detail=f"Provisioning cluster {request.cluster_name}",
    )


@app.post("/register-argocd", response_model=OperationResponse)
def register_argocd(request: ArgoCDRegistrationRequest) -> OperationResponse:
    """Register an ArgoCD Application."""

    async_result = register_argocd_task.delay(request.dict())
    return OperationResponse(
        task_id=async_result.id,
        status=OperationStatus.pending,
        submitted_at=datetime.utcnow(),
    )


@app.post("/configure-dns", response_model=OperationResponse)
def configure_dns(request: Route53Request) -> OperationResponse:
    """Configure a Route53 DNS record."""

    async_result = configure_dns_task.delay(request.dict())
    return OperationResponse(
        task_id=async_result.id,
        status=OperationStatus.pending,
        submitted_at=datetime.utcnow(),
    )


@app.get("/operations/{task_id}")
def get_operation_status(task_id: str) -> JSONResponse:
    """Return Celery task state and result."""

    async_result = celery_app.AsyncResult(task_id)
    state = OperationStatus(async_result.state.lower()) if async_result.state else OperationStatus.pending
    response: Dict[str, Any] = {
        "task_id": task_id,
        "status": state,
        "submitted_at": async_result.date_created.isoformat() if async_result.date_created else None,
        "result": async_result.result if async_result.ready() else None,
    }
    return JSONResponse(response)

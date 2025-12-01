"""Celery tasks to offload long-running work."""

from datetime import datetime
from pathlib import Path
from typing import Any, Dict

from celery import Celery

from .config import get_settings

settings = get_settings()

celery_app = Celery(
    "mcp_server",
    broker=settings.broker_url,
    backend=settings.result_backend,
)


@celery_app.task(name="mcp_server.build_image")
def build_image_task(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Simulate building a container image."""

    return {
        "status": "success",
        "message": f"Image build queued for {payload.get('repository_url')}",
        "completed_at": datetime.utcnow().isoformat(),
    }


@celery_app.task(name="mcp_server.push_image")
def push_image_task(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Simulate pushing an image to a registry."""

    return {
        "status": "success",
        "message": f"Pushed image {payload.get('image_tag')}",
        "completed_at": datetime.utcnow().isoformat(),
    }


@celery_app.task(name="mcp_server.run_terraform")
def run_terraform_task(plan_only: bool = False) -> Dict[str, Any]:
    """Stub task to run Terraform operations."""

    action = "plan" if plan_only else "apply"
    return {
        "status": "started",
        "message": f"Terraform {action} started in {settings.terraform_workdir}",
        "workdir": str(Path(settings.terraform_workdir).resolve()),
    }


@celery_app.task(name="mcp_server.trigger_jenkins")
def trigger_jenkins_task(job_name: str, parameters: Dict[str, str]) -> Dict[str, Any]:
    """Stub Jenkins trigger."""

    return {
        "status": "started",
        "message": f"Triggered Jenkins job {job_name}",
        "parameters": parameters,
    }


@celery_app.task(name="mcp_server.register_argocd")
def register_argocd_task(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Stub ArgoCD registration task."""

    return {
        "status": "started",
        "message": f"Registered {payload.get('application_name')} with ArgoCD",
    }


@celery_app.task(name="mcp_server.configure_dns")
def configure_dns_task(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Stub Route53 DNS configuration."""

    return {
        "status": "started",
        "message": f"Updating record for {payload.get('hostname')}",
    }

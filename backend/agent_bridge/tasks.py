"""Celery tasks: run AI employee and write results to BottleCRM."""

from __future__ import annotations

import logging
from typing import Any

from django.utils import timezone

from agent_bridge.bottle_client import BottleClient, BottleCRMError
from agent_bridge.claude_client import format_result_body, run_employee
from agent_bridge.conf import get_settings
from agent_bridge.models import AgentJob

logger = logging.getLogger(__name__)

try:
    from celery import shared_task
except ImportError:  # pragma: no cover — allow import without Celery in unit tests

    def shared_task(fn=None, **_kwargs):  # type: ignore
        if fn is None:
            return lambda f: f
        return fn


def _assignees_match(task: dict[str, Any], settings) -> bool:
    assignees = task.get("assignees") or task.get("assigned_to") or []
    if isinstance(assignees, dict):
        assignees = [assignees]
    for a in assignees:
        if isinstance(a, str):
            if a in settings.agent_profile_ids or a.lower() in settings.agent_emails:
                return True
            continue
        if not isinstance(a, dict):
            continue
        aid = str(a.get("id") or a.get("profile_id") or "")
        email = str(a.get("email") or "").lower()
        if aid and aid in settings.agent_profile_ids:
            return True
        if email and email in settings.agent_emails:
            return True
    return not settings.agent_profile_ids and not settings.agent_emails


def _load_context(client: BottleClient, task: dict[str, Any]) -> dict[str, Any] | None:
    # BottleCRM task shapes differ slightly; try common link keys.
    for key, getter in (
        ("account", client.get_account),
        ("account_id", client.get_account),
        ("opportunity", client.get_opportunity),
        ("deal", client.get_opportunity),
        ("lead", client.get_lead),
        ("lead_id", client.get_lead),
    ):
        val = task.get(key)
        if not val:
            linked = task.get("linked_record") or {}
            if isinstance(linked, dict) and linked.get("type") == key:
                val = linked.get("id")
        if isinstance(val, dict):
            val = val.get("id")
        if val:
            try:
                return getter(str(val))
            except BottleCRMError as e:
                logger.warning("context load failed %s: %s", key, e)
    return None


def process_agent_task_sync(envelope: dict[str, Any], job_id: int | None = None) -> str:
    settings = get_settings()
    if not settings.enabled:
        return "disabled"

    event = str(envelope.get("event") or "")
    data = envelope.get("data") or envelope.get("task") or envelope
    task_id = str(data.get("id") or envelope.get("task_id") or "")
    if not task_id:
        return "missing_task_id"

    job = None
    if job_id:
        job = AgentJob.objects.filter(pk=job_id).first()
    if job is None:
        job = AgentJob.objects.create(
            task_id=task_id,
            event_id=str(envelope.get("id") or ""),
            status=AgentJob.Status.RUNNING,
        )
    else:
        job.status = AgentJob.Status.RUNNING
        job.save(update_fields=["status"])

    try:
        client = BottleClient(settings.bottlecrm_api_base, settings.bottlecrm_token)
        task = client.get_task(task_id)
        if not _assignees_match(task, settings):
            job.status = AgentJob.Status.SKIPPED
            job.error = "assignee_not_agent"
            job.finished_at = timezone.now()
            job.save(update_fields=["status", "error", "finished_at"])
            return "skipped_assignee"

        status = str(task.get("status") or "").lower()
        if status in {"completed", "done", "closed"}:
            job.status = AgentJob.Status.SKIPPED
            job.error = "already_completed"
            job.finished_at = timezone.now()
            job.save(update_fields=["status", "error", "finished_at"])
            return "skipped_completed"

        description = str(task.get("description") or "")[: settings.max_description_chars]
        slim_task = {
            "id": task.get("id"),
            "title": task.get("title"),
            "description": description,
            "status": task.get("status"),
            "priority": task.get("priority"),
        }
        context = _load_context(client, task)
        agent_out = run_employee(
            api_key=settings.anthropic_api_key,
            model=settings.anthropic_model,
            task=slim_task,
            context=context,
        )
        body = format_result_body(agent_out)

        patch: dict[str, Any] = {}
        existing_desc = str(task.get("description") or "")
        marker = "\n\n---\n## Agent result\n"
        if marker not in existing_desc:
            patch["description"] = existing_desc + marker + body
        if settings.auto_complete:
            suggested = agent_out.get("suggested_task_status") or "Completed"
            patch["status"] = suggested

        if patch:
            client.patch_task(task_id, patch)

        if context and context.get("id"):
            client.create_comment(
                {
                    "content": agent_out.get("internal_note") or body,
                    "account": context.get("id"),
                    "text": agent_out.get("internal_note") or body,
                }
            )

        job.status = AgentJob.Status.SUCCEEDED
        job.engine = str(agent_out.get("_engine") or "")
        job.result_preview = body[:500]
        job.finished_at = timezone.now()
        job.save(update_fields=["status", "engine", "result_preview", "finished_at"])
        logger.info("agent job ok task=%s engine=%s event=%s", task_id, job.engine, event)
        return "ok"
    except Exception as e:  # noqa: BLE001 — persist failure on job
        logger.exception("agent job failed task=%s", task_id)
        job.status = AgentJob.Status.FAILED
        job.error = str(e)[:2000]
        job.finished_at = timezone.now()
        job.save(update_fields=["status", "error", "finished_at"])
        return "failed"


@shared_task(name="agent_bridge.process_agent_task")
def process_agent_task(envelope: dict[str, Any], job_id: int | None = None) -> str:
    return process_agent_task_sync(envelope, job_id=job_id)

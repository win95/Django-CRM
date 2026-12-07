from __future__ import annotations

from django.db import models
from django.utils import timezone


class ProcessedAgentEvent(models.Model):
    """Idempotency for inbound BottleCRM webhook deliveries."""

    event_id = models.CharField(max_length=128, unique=True)
    event_type = models.CharField(max_length=64, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        indexes = [models.Index(fields=["created_at"])]


class AgentJob(models.Model):
    """One execution of the AI employee against a CRM task."""

    class Status(models.TextChoices):
        QUEUED = "queued", "Queued"
        RUNNING = "running", "Running"
        SUCCEEDED = "succeeded", "Succeeded"
        FAILED = "failed", "Failed"
        SKIPPED = "skipped", "Skipped"

    task_id = models.CharField(max_length=64, db_index=True)
    event_id = models.CharField(max_length=128, blank=True, default="")
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.QUEUED)
    engine = models.CharField(max_length=64, blank=True, default="")
    error = models.TextField(blank=True, default="")
    result_preview = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(default=timezone.now)
    finished_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        indexes = [
            models.Index(fields=["task_id", "status"]),
            models.Index(fields=["-created_at"]),
        ]

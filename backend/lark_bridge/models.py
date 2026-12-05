from django.db import models


class ProcessedEvent(models.Model):
    """Dedup store for BottleCRM webhook delivery / event ids."""

    event_id = models.CharField(max_length=64, unique=True, db_index=True)
    event_type = models.CharField(max_length=64, blank=True, default="")
    org_id = models.CharField(max_length=64, blank=True, default="")
    received_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [models.Index(fields=["received_at"])]


class RecordMap(models.Model):
    """Maps BottleCRM entity id → Lark Base record id."""

    ENTITY_LEAD = "lead"
    ENTITY_OPPORTUNITY = "opportunity"
    ENTITY_CHOICES = (
        (ENTITY_LEAD, "Lead"),
        (ENTITY_OPPORTUNITY, "Opportunity"),
    )

    org_id = models.CharField(max_length=64, db_index=True)
    entity_type = models.CharField(max_length=32, choices=ENTITY_CHOICES)
    bottle_id = models.CharField(max_length=64)
    lark_record_id = models.CharField(max_length=128)
    crm_updated_at = models.CharField(max_length=64, blank=True, default="")
    synced_at = models.DateTimeField(auto_now=True)
    active = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["org_id", "entity_type", "bottle_id"],
                name="lark_bridge_unique_entity",
            )
        ]
        indexes = [
            models.Index(fields=["org_id", "entity_type", "bottle_id"]),
        ]

    def __str__(self):
        return f"{self.entity_type}:{self.bottle_id}→{self.lark_record_id}"

from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="ProcessedEvent",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("event_id", models.CharField(db_index=True, max_length=64, unique=True)),
                ("event_type", models.CharField(blank=True, default="", max_length=64)),
                ("org_id", models.CharField(blank=True, default="", max_length=64)),
                ("received_at", models.DateTimeField(auto_now_add=True)),
            ],
        ),
        migrations.CreateModel(
            name="RecordMap",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("org_id", models.CharField(db_index=True, max_length=64)),
                ("entity_type", models.CharField(choices=[("lead", "Lead"), ("opportunity", "Opportunity")], max_length=32)),
                ("bottle_id", models.CharField(max_length=64)),
                ("lark_record_id", models.CharField(max_length=128)),
                ("crm_updated_at", models.CharField(blank=True, default="", max_length=64)),
                ("synced_at", models.DateTimeField(auto_now=True)),
                ("active", models.BooleanField(default=True)),
            ],
        ),
        migrations.AddConstraint(
            model_name="recordmap",
            constraint=models.UniqueConstraint(
                fields=("org_id", "entity_type", "bottle_id"),
                name="lark_bridge_unique_entity",
            ),
        ),
        migrations.AddIndex(
            model_name="recordmap",
            index=models.Index(fields=["org_id", "entity_type", "bottle_id"], name="lark_bridge_org_id_7e2a1c_idx"),
        ),
        migrations.AddIndex(
            model_name="processedevent",
            index=models.Index(fields=["received_at"], name="lark_bridge_receive_0a1b2c_idx"),
        ),
    ]

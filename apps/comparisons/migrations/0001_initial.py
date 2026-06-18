import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        ("webstates", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="Comparison",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("similarity", models.FloatField()),
                (
                    "classification",
                    models.CharField(
                        choices=[
                            ("clone", "Clone"),
                            ("near_duplicate", "Near duplicate"),
                            ("distinct", "Distinct"),
                        ],
                        max_length=32,
                    ),
                ),
                ("metrics", models.JSONField(default=dict)),
                ("algorithm", models.CharField(default="structural_baseline_v1", max_length=128)),
                ("thresholds", models.JSONField(default=dict)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                (
                    "state_a",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="comparisons_as_a",
                        to="webstates.webstate",
                    ),
                ),
                (
                    "state_b",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="comparisons_as_b",
                        to="webstates.webstate",
                    ),
                ),
            ],
            options={
                "ordering": ["-created_at"],
            },
        ),
    ]

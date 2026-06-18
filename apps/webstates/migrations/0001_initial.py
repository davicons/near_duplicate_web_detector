from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="WebState",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("source_url", models.URLField(max_length=2048)),
                ("final_url", models.URLField(blank=True, max_length=2048)),
                ("title", models.CharField(blank=True, max_length=512)),
                ("http_status", models.PositiveSmallIntegerField(blank=True, null=True)),
                ("raw_html", models.TextField()),
                ("normalized_dom", models.TextField()),
                ("screenshot", models.ImageField(blank=True, upload_to="screenshots/")),
                ("load_time_ms", models.PositiveIntegerField(default=0)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
            options={
                "ordering": ["-created_at"],
            },
        ),
    ]

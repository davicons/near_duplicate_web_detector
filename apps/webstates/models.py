from django.db import models


class WebState(models.Model):
    source_url = models.URLField(max_length=2048)
    final_url = models.URLField(max_length=2048, blank=True)
    title = models.CharField(max_length=512, blank=True)
    http_status = models.PositiveSmallIntegerField(null=True, blank=True)
    raw_html = models.TextField()
    normalized_dom = models.TextField()
    screenshot = models.ImageField(upload_to="screenshots/", blank=True)
    load_time_ms = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.title or self.source_url} ({self.pk})"

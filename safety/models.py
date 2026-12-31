from django.conf import settings
from django.db import models


class Child(models.Model):
    parent = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="children",
    )
    name = models.CharField(max_length=100)
    age = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)


class Device(models.Model):
    child = models.ForeignKey(
        Child,
        on_delete=models.CASCADE,
        related_name="devices",
    )
    device_id = models.CharField(max_length=255, unique=True)
    device_name = models.CharField(max_length=150)
    is_active = models.BooleanField(default=True)
    token_hash = models.CharField(
        max_length=64,
        null=True,
        blank=True,
        unique=True,
        editable=False,
    )
    registered_at = models.DateTimeField(auto_now_add=True)


class AppUsage(models.Model):
    device = models.ForeignKey(
        Device,
        on_delete=models.CASCADE,
        related_name="usage_records",
    )
    app_name = models.CharField(max_length=150)
    package_name = models.CharField(max_length=255)
    duration_seconds = models.PositiveIntegerField()
    sync_id = models.UUIDField(null=True, blank=True)
    recorded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["device", "sync_id"],
                name="unique_usage_sync_per_device",
            )
        ]


class BlockedApp(models.Model):
    child = models.ForeignKey(
        Child,
        on_delete=models.CASCADE,
        related_name="blocked_apps",
    )
    package_name = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["child", "package_name"],
                name="unique_blocked_app_per_child",
            )
        ]
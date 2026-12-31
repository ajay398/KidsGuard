from django.contrib.auth import get_user_model
from rest_framework import serializers
from .models import Child, Device, AppUsage, BlockedApp

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ["id", "username", "email", "password"]

    def validate_password(self, value):
        from django.contrib.auth.password_validation import validate_password
        validate_password(value)
        return value

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class ChildSerializer(serializers.ModelSerializer):
    class Meta:
        model = Child
        fields = "__all__"
        read_only_fields = ["parent"]


class DeviceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Device
        fields = ["id", "child", "device_id", "device_name", "is_active", "registered_at"]

    def validate_child(self, child):
        if child.parent_id != self.context["request"].user.id:
            raise serializers.ValidationError("Invalid child.")
        return child


class AppUsageSerializer(serializers.ModelSerializer):
    class Meta:
        model = AppUsage
        fields = "__all__"

    def validate_device(self, device):
        if device.child.parent_id != self.context["request"].user.id:
            raise serializers.ValidationError("Invalid device.")
        return device


class BlockedAppSerializer(serializers.ModelSerializer):
    class Meta:
        model = BlockedApp
        fields = "__all__"

    def validate_child(self, child):
        if child.parent_id != self.context["request"].user.id:
            raise serializers.ValidationError("Invalid child.")
        return child

class DashboardSerializer(serializers.Serializer):
    total_children = serializers.IntegerField()
    total_devices = serializers.IntegerField()
    active_devices = serializers.IntegerField()
    total_usage_records = serializers.IntegerField()
    total_screen_time_seconds = serializers.IntegerField()
    total_blocked_apps = serializers.IntegerField()


class UsageSyncItemSerializer(serializers.Serializer):
    sync_id = serializers.UUIDField()
    app_name = serializers.CharField()
    package_name = serializers.CharField()
    duration_seconds = serializers.IntegerField(min_value=0)


class DeviceUsageSyncSerializer(serializers.Serializer):
    device_id = serializers.CharField()
    records = UsageSyncItemSerializer(
        many=True,
        allow_empty=True,
    )


class DeviceBlockedAppsSyncSerializer(serializers.Serializer):
    device_id = serializers.CharField()


class UsageSyncResponseSerializer(serializers.Serializer):
    message = serializers.CharField()
    total_records = serializers.IntegerField()


class BlockedAppsSyncResponseSerializer(serializers.Serializer):
    device_id = serializers.CharField()
    blocked_apps = serializers.ListField(
        child=serializers.CharField()
    )

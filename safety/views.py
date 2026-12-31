import hashlib
import secrets
from .authentication import DeviceTokenAuthentication
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.decorators import action
from drf_spectacular.utils import OpenApiExample
from rest_framework import generics, viewsets
from rest_framework.permissions import AllowAny, IsAuthenticated

from .models import Child, Device, AppUsage, BlockedApp
from .serializers import (
    RegisterSerializer,
    ChildSerializer,
    DeviceSerializer,
    AppUsageSerializer,
    BlockedAppSerializer,
)


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]


class ChildViewSet(viewsets.ModelViewSet):
    queryset = Child.objects.none()
    serializer_class = ChildSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Child.objects.filter(parent=self.request.user)

    def perform_create(self, serializer):
        serializer.save(parent=self.request.user)


class DeviceViewSet(viewsets.ModelViewSet):

    @action(detail=True, methods=["post"], url_path="generate-token")
    def generate_token(self, request, pk=None):
        device = self.get_object()

        if not device.is_active:
            return Response(
                {"detail": "Device is inactive."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        token = secrets.token_urlsafe(32)
        device.token_hash = hashlib.sha256(
            token.encode()
        ).hexdigest()
        device.save(update_fields=["token_hash"])

        return Response({
            "device_id": device.device_id,
            "device_token": token,
        })

    queryset = Device.objects.none()
    serializer_class = DeviceSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Device.objects.filter(
            child__parent=self.request.user
        )


class AppUsageViewSet(viewsets.ModelViewSet):
    queryset = AppUsage.objects.none()
    serializer_class = AppUsageSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return AppUsage.objects.filter(
            device__child__parent=self.request.user
        )


class BlockedAppViewSet(viewsets.ModelViewSet):
    queryset = BlockedApp.objects.none()
    serializer_class = BlockedAppSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return BlockedApp.objects.filter(
            child__parent=self.request.user
        )

from drf_spectacular.utils import extend_schema
from .serializers import (
    DeviceUsageSyncSerializer,
    DeviceBlockedAppsSyncSerializer,
    UsageSyncResponseSerializer,
    BlockedAppsSyncResponseSerializer,
)

from rest_framework.response import Response
from rest_framework import status
from django.db import transaction


class DeviceSyncViewSet(viewsets.ViewSet):
    authentication_classes = [
        DeviceTokenAuthentication,
        JWTAuthentication,
    ]
    permission_classes = [IsAuthenticated]

    def get_device(self, device_id):
        from django.shortcuts import get_object_or_404

        queryset = Device.objects.filter(
            device_id=device_id,
            child__parent=self.request.user,
            is_active=True,
        )

        if isinstance(self.request.auth, Device):
            queryset = queryset.filter(pk=self.request.auth.pk)

        return get_object_or_404(queryset)

    @extend_schema(
        request=DeviceUsageSyncSerializer,
        responses={201: UsageSyncResponseSerializer},
        examples=[
            OpenApiExample(
                "Android Usage Sync",
                value={
                    "device_id": "android-test-001",
                    "records": [
                        {
                            "sync_id": "550e8400-e29b-41d4-a716-446655440000",
                            "app_name": "YouTube",
                            "package_name": "com.google.android.youtube",
                            "duration_seconds": 1800,
                        }
                    ],
                },
                request_only=True,
            ),
        ],
    )
    @action(detail=False, methods=["post"])
    def usage(self, request):
        device_id = request.data.get("device_id")
        records = request.data.get("records", [])

        device = self.get_device(device_id)

        if not isinstance(records, list):
            return Response(
                {"detail": "Records must be a list."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        payload = [
            {**record, "device": device.id}
            for record in records
            if isinstance(record, dict)
        ]

        if len(payload) != len(records):
            return Response(
                {"detail": "Each record must be an object."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if any(not record.get("sync_id") for record in payload):
            return Response(
                {"detail": "sync_id is required for every record."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        from rest_framework import serializers

        class UsageSyncItemSerializer(serializers.Serializer):
            device = serializers.IntegerField()
            sync_id = serializers.UUIDField()
            app_name = serializers.CharField(max_length=150)
            package_name = serializers.CharField(max_length=255)
            duration_seconds = serializers.IntegerField(min_value=0)

        serializer = UsageSyncItemSerializer(
            data=payload,
            many=True,
            context={"request": request},
        )
        serializer.is_valid(raise_exception=True)

        with transaction.atomic():
            for record in serializer.validated_data:
                sync_id = record["sync_id"]

                usage, created = AppUsage.objects.get_or_create(
                    device=device,
                    sync_id=sync_id,
                    defaults={
                        "app_name": record["app_name"],
                        "package_name": record["package_name"],
                        "duration_seconds": record["duration_seconds"],
                    },
                )

                if not created and (
                    usage.app_name != record["app_name"]
                    or usage.package_name != record["package_name"]
                    or usage.duration_seconds != record["duration_seconds"]
                ):
                    transaction.set_rollback(True)
                    return Response(
                        {"detail": "Conflicting sync_id."},
                        status=status.HTTP_409_CONFLICT,
                    )

        return Response(
            {
                "message": "Usage synchronized successfully.",
                "total_records": len(records),
            },
            status=status.HTTP_201_CREATED,
        )

    @extend_schema(
        parameters=[DeviceBlockedAppsSyncSerializer],
        responses={200: BlockedAppsSyncResponseSerializer},
    )
    @action(
        detail=False,
        methods=["get"],
        url_path="blocked-apps",
    )
    def blocked_apps(self, request):
        device_id = request.query_params.get("device_id")
        device = self.get_device(device_id)

        packages = BlockedApp.objects.filter(
            child=device.child
        ).values_list("package_name", flat=True)

        return Response({
            "device_id": device.device_id,
            "blocked_apps": list(packages),
        })

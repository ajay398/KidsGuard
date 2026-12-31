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
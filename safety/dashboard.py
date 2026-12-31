from django.db.models import Sum
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema

from .models import Child, Device, AppUsage, BlockedApp
from .serializers import DashboardSerializer


class DashboardView(APIView):
    serializer_class = DashboardSerializer
    permission_classes = [IsAuthenticated]

    @extend_schema(responses=DashboardSerializer)
    def get(self, request):
        children = Child.objects.filter(parent=request.user)

        devices = Device.objects.filter(
            child__parent=request.user
        )

        usage = AppUsage.objects.filter(
            device__child__parent=request.user
        )

        blocked_apps = BlockedApp.objects.filter(
            child__parent=request.user
        )

        total_screen_time = usage.aggregate(
            total=Sum("duration_seconds")
        )["total"] or 0

        return Response({
            "total_children": children.count(),
            "total_devices": devices.count(),
            "active_devices": devices.filter(is_active=True).count(),
            "total_usage_records": usage.count(),
            "total_screen_time_seconds": total_screen_time,
            "total_blocked_apps": blocked_apps.count()
        })

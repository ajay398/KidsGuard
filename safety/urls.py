# cat > safety/urls.py <<'EOF'
from django.urls import path
from rest_framework.routers import DefaultRouter

from .dashboard import DashboardView
from .views import (
    ChildViewSet,
    DeviceViewSet,
    AppUsageViewSet,
    BlockedAppViewSet,
    DeviceSyncViewSet,
)

router = DefaultRouter()

router.register("device-sync", DeviceSyncViewSet, basename="device-sync")
router.register("children", ChildViewSet, basename="children")
router.register("devices", DeviceViewSet, basename="devices")
router.register("usage", AppUsageViewSet, basename="usage")
router.register("blocked-apps", BlockedAppViewSet, basename="blocked-apps")

urlpatterns = [
    path("dashboard/", DashboardView.as_view(), name="dashboard"),
] + router.urls

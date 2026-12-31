from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient
from .models import Child, Device, AppUsage, BlockedApp

User = get_user_model()


class KidsGuardAPITest(TestCase):

    def setUp(self):
        self.client = APIClient()

        self.parent = User.objects.create_user(
            username="parent1",
            password="StrongPass@123"
        )

        self.other_parent = User.objects.create_user(
            username="parent2",
            password="StrongPass@123"
        )

        self.child = Child.objects.create(
            parent=self.parent,
            name="Test Child",
            age=12
        )

        self.other_child = Child.objects.create(
            parent=self.other_parent,
            name="Other Child",
            age=10
        )

        self.device = Device.objects.create(
            child=self.child,
            device_id="device-001",
            device_name="Android Phone"
        )

        self.client.force_authenticate(user=self.parent)

    def test_registration(self):
        self.client.force_authenticate(user=None)

        response = self.client.post(
            "/api/register/",
            {
                "username": "newparent",
                "email": "new@example.com",
                "password": "StrongPass@123"
            },
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_login(self):
        self.client.force_authenticate(user=None)

        response = self.client.post(
            "/api/login/",
            {
                "username": "parent1",
                "password": "StrongPass@123"
            },
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

    def test_unauthorized_access(self):
        self.client.force_authenticate(user=None)

        response = self.client.get("/api/children/")

        self.assertIn(response.status_code, [401, 403])

    def test_create_child(self):
        response = self.client.post(
            "/api/children/",
            {"name": "New Child", "age": 11},
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["parent"], self.parent.id)

    def test_list_only_own_children(self):
        response = self.client.get("/api/children/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_cannot_access_other_parent_child(self):
        response = self.client.get(
            f"/api/children/{self.other_child.id}/"
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_create_device(self):
        response = self.client.post(
            "/api/devices/",
            {
                "child": self.child.id,
                "device_id": "device-002",
                "device_name": "Test Phone"
            },
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_cannot_register_other_parent_device(self):
        response = self.client.post(
            "/api/devices/",
            {
                "child": self.other_child.id,
                "device_id": "device-003",
                "device_name": "Unauthorized Phone"
            },
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_app_usage(self):
        response = self.client.post(
            "/api/usage/",
            {
                "device": self.device.id,
                "app_name": "YouTube",
                "package_name": "com.google.android.youtube",
                "duration_seconds": 3600
            },
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_block_app(self):
        response = self.client.post(
            "/api/blocked-apps/",
            {
                "child": self.child.id,
                "package_name": "com.example.game"
            },
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_duplicate_blocked_app(self):
        BlockedApp.objects.create(
            child=self.child,
            package_name="com.example.game"
        )

        response = self.client.post(
            "/api/blocked-apps/",
            {
                "child": self.child.id,
                "package_name": "com.example.game"
            },
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_dashboard_authenticated(self):
        self.client.force_authenticate(user=self.parent)
        response = self.client.get("/api/dashboard/")
        self.assertEqual(response.status_code, 200)

    def test_dashboard_unauthorized(self):
        self.client.force_authenticate(user=None)
        response = self.client.get("/api/dashboard/")
        self.assertEqual(response.status_code, 401)

    def test_dashboard_empty_usage(self):
        response = self.client.get("/api/dashboard/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data, {
            "total_children": 1,
            "total_devices": 1,
            "active_devices": 1,
            "total_usage_records": 0,
            "total_screen_time_seconds": 0,
            "total_blocked_apps": 0,
        })

    def test_dashboard_counts(self):
        Device.objects.create(
            child=self.child,
            device_id="device-002",
            device_name="Inactive Phone",
            is_active=False
        )

        AppUsage.objects.create(
            device=self.device,
            app_name="YouTube",
            package_name="com.youtube",
            duration_seconds=300
        )

        AppUsage.objects.create(
            device=self.device,
            app_name="Instagram",
            package_name="com.instagram",
            duration_seconds=200
        )

        BlockedApp.objects.create(
            child=self.child,
            package_name="com.game"
        )

        response = self.client.get("/api/dashboard/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data, {
            "total_children": 1,
            "total_devices": 2,
            "active_devices": 1,
            "total_usage_records": 2,
            "total_screen_time_seconds": 500,
            "total_blocked_apps": 1,
        })

    def test_dashboard_parent_isolation(self):
        other_device = Device.objects.create(
            child=self.other_child,
            device_id="other-device-001",
            device_name="Other Phone"
        )

        AppUsage.objects.create(
            device=other_device,
            app_name="Game",
            package_name="com.game",
            duration_seconds=9999
        )

        BlockedApp.objects.create(
            child=self.other_child,
            package_name="com.other.game"
        )

        response = self.client.get("/api/dashboard/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data, {
            "total_children": 1,
            "total_devices": 1,
            "active_devices": 1,
            "total_usage_records": 0,
            "total_screen_time_seconds": 0,
            "total_blocked_apps": 0,
        })

    def test_device_sync_usage(self):
        response = self.client.post(
            "/api/device-sync/usage/",
            {
                "device_id": self.device.device_id,
                "records": [
                    {
                        "sync_id": "123e4567-e89b-12d3-a456-426614174000",
                        "app_name": "Instagram",
                        "package_name": "com.instagram.android",
                        "duration_seconds": 1800,
                    },
                    {
                        "sync_id": "123e4567-e89b-12d3-a456-426614174001",
                        "app_name": "WhatsApp",
                        "package_name": "com.whatsapp",
                        "duration_seconds": 1200,
                    },
                ],
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["total_records"], 2)
        self.assertEqual(
            AppUsage.objects.filter(device=self.device).count(), 2
        )

    def test_device_sync_blocked_apps(self):
        BlockedApp.objects.create(
            child=self.child,
            package_name="com.example.game",
        )

        response = self.client.get(
            "/api/device-sync/blocked-apps/",
            {"device_id": self.device.device_id},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn(
            "com.example.game",
            response.data["blocked_apps"],
        )

    def test_device_sync_unauthorized(self):
        self.client.force_authenticate(user=None)

        response = self.client.post(
            "/api/device-sync/usage/",
            {"device_id": self.device.device_id, "records": []},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_device_sync_invalid_device(self):
        response = self.client.post(
            "/api/device-sync/usage/",
            {"device_id": "invalid-device-999", "records": []},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_device_sync_empty_usage(self):
        response = self.client.post(
            "/api/device-sync/usage/",
            {"device_id": self.device.device_id, "records": []},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["total_records"], 0)
        self.assertEqual(
            AppUsage.objects.filter(device=self.device).count(), 0
        )

    def test_device_sync_duplicate_usage(self):
        payload = {
            "device_id": self.device.device_id,
            "records": [{
                "sync_id": "123e4567-e89b-12d3-a456-426614174002",
                "app_name": "Instagram",
                "package_name": "com.instagram.android",
                "duration_seconds": 1800,
            }],
        }

        first = self.client.post(
            "/api/device-sync/usage/", payload, format="json"
        )
        second = self.client.post(
            "/api/device-sync/usage/", payload, format="json"
        )

        self.assertEqual(first.status_code, status.HTTP_201_CREATED)
        self.assertEqual(second.status_code, status.HTTP_201_CREATED)
        self.assertEqual(
            AppUsage.objects.filter(device=self.device).count(), 1
        )

    def test_device_sync_conflicting_usage(self):
        payload = {
            "device_id": self.device.device_id,
            "records": [{
                "sync_id": "123e4567-e89b-12d3-a456-426614174003",
                "app_name": "Instagram",
                "package_name": "com.instagram.android",
                "duration_seconds": 1800,
            }],
        }

        first = self.client.post(
            "/api/device-sync/usage/", payload, format="json"
        )

        payload["records"][0]["duration_seconds"] = 9999

        second = self.client.post(
            "/api/device-sync/usage/", payload, format="json"
        )

        self.assertEqual(first.status_code, status.HTTP_201_CREATED)
        self.assertEqual(second.status_code, status.HTTP_409_CONFLICT)
        self.assertEqual(
            AppUsage.objects.filter(device=self.device).count(), 1
        )

    def generate_device_token(self):
        response = self.client.post(
            f"/api/devices/{self.device.id}/generate-token/"
        )
        self.assertEqual(response.status_code, 200)
        return response.data["device_token"]

    def test_device_token_generation(self):
        token = self.generate_device_token()
        self.device.refresh_from_db()
        self.assertNotEqual(self.device.token_hash, token)
        self.assertEqual(len(self.device.token_hash), 64)

    def test_device_token_blocked_apps(self):
        token = self.generate_device_token()
        self.client.force_authenticate(user=None)
        self.client.credentials(HTTP_AUTHORIZATION=f"Device {token}")
        response = self.client.get(
            "/api/device-sync/blocked-apps/?device_id=device-001"
        )
        self.assertEqual(response.status_code, 200)

    def test_device_token_invalid(self):
        self.client.force_authenticate(user=None)
        self.client.credentials(HTTP_AUTHORIZATION="Device invalid-token")
        response = self.client.get(
            "/api/device-sync/blocked-apps/?device_id=device-001"
        )
        self.assertIn(response.status_code, [401, 403])

    def test_device_token_cross_device(self):
        token = self.generate_device_token()
        other_device = Device.objects.create(
            child=self.child,
            device_id="device-002",
            device_name="Other Phone"
        )
        self.client.force_authenticate(user=None)
        self.client.credentials(HTTP_AUTHORIZATION=f"Device {token}")
        response = self.client.get(
            f"/api/device-sync/blocked-apps/?device_id={other_device.device_id}"
        )
        self.assertEqual(response.status_code, 404)

    def test_device_token_rotation(self):
        old_token = self.generate_device_token()
        new_token = self.generate_device_token()
        self.assertNotEqual(old_token, new_token)
        self.client.force_authenticate(user=None)
        self.client.credentials(HTTP_AUTHORIZATION=f"Device {old_token}")
        response = self.client.get(
            "/api/device-sync/blocked-apps/?device_id=device-001"
        )
        self.assertIn(response.status_code, [401, 403])

    def test_device_token_cannot_access_dashboard(self):
        token = self.generate_device_token()
        self.client.force_authenticate(user=None)
        self.client.credentials(HTTP_AUTHORIZATION=f"Device {token}")
        response = self.client.get("/api/dashboard/")
        self.assertIn(response.status_code, [401, 403])

    def test_other_parent_cannot_generate_device_token(self):
        self.client.force_authenticate(user=self.other_parent)
        response = self.client.post(
            f"/api/devices/{self.device.id}/generate-token/"
        )
        self.assertEqual(response.status_code, 404)

    def test_device_serializer_hides_token_hash(self):
        self.generate_device_token()
        response = self.client.get(f"/api/devices/{self.device.id}/")
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("token_hash", response.data)
        self.assertNotIn("device_token", response.data)

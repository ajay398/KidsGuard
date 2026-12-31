import hashlib

from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed

from .models import Device


class DeviceTokenAuthentication(BaseAuthentication):

    def authenticate(self, request):
        authorization = request.headers.get("Authorization", "")

        if not authorization.startswith("Device "):
            return None

        token = authorization.split(" ", 1)[1].strip()

        if not token:
            raise AuthenticationFailed("Device token is required.")

        token_hash = hashlib.sha256(
            token.encode()
        ).hexdigest()

        device = Device.objects.select_related(
            "child__parent"
        ).filter(
            token_hash=token_hash,
            is_active=True,
        ).first()

        if not device:
            raise AuthenticationFailed(
                "Invalid or inactive device token."
            )

        return (device.child.parent, device)

    def authenticate_header(self, request):
        return "Device"

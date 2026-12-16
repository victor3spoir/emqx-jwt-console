import hashlib
import hmac
import time

import jwt

from data import DEVICES
from settings import settings

JWT_ALGORITHM = "HS256"


def authenticate_device(device_id: str, device_secret: str):
    device = DEVICES.get(device_id)

    if not device or not device["enabled"]:
        return False

    supplied_hash = hashlib.sha256(device_secret.encode()).hexdigest()

    return hmac.compare_digest(supplied_hash, device["secret_hash"])


def generate_mqtt_jwt(device_id: str):
    now = int(time.time())

    payload = {
        "username": device_id,
        "clientid": device_id,
        "iat": now,
        "exp": now + settings.jwt_expire_seconds,
    }

    return jwt.encode(payload, settings.mqtt_jwt_secret, algorithm=JWT_ALGORITHM)

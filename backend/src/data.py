import hashlib
from typing import TypedDict


class Device(TypedDict):
    secret_hash: str
    enabled: bool


DEVICES: dict[str, Device] = {
    "esp32-001": {
        "secret_hash": hashlib.sha256(b"device-secret-001").hexdigest(),
        "enabled": True,
    },
    "esp32-002": {
        "secret_hash": hashlib.sha256(b"device-secret-002").hexdigest(),
        "enabled": True,
    },
}

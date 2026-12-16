# JWT Backend for EMQX

Issue short-lived MQTT JWTs from a small FastAPI service, then use those tokens
to authenticate devices against EMQX over MQTT or TLS.

<p align="center">
	<a href="https://github.com/victor3spoir/jwt-backend-for-emqx"><img src="https://img.shields.io/github/last-commit/victor3spoir/jwt-backend-for-emqx?style=flat-square" alt="Last commit"></a>
	<a href="https://www.python.org/"><img src="https://img.shields.io/badge/python-3.12%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.12+"></a>
	<a href="https://fastapi.tiangolo.com/"><img src="https://img.shields.io/badge/FastAPI-0.162%2B-009688?style=flat-square&logo=fastapi&logoColor=white" alt="FastAPI"></a>
</p>

## What It Does

```text
device credentials -> POST /api/devices/token -> JWT
																							|
																							v
																MQTT password -> EMQX JWT authenticator
```

The service validates a device ID and secret, then issues an HS256 token with
`username`, `clientid`, `iat`, and `exp` claims. The token is passed to EMQX as
the MQTT password.

## Quick Start

### Requirements

- Python 3.12+
- [uv](https://docs.astral.sh/uv/)
- EMQX with its JWT authenticator configured

### Install

```bash
uv sync
cp example.env .env
```

Set a strong value for `MQTT_JWT_SECRET` in `.env` and use the same value in
EMQX. The repository's `.env` file is ignored by git.

Start the API from the repository root:

```bash
uv run --env-file .env uvicorn app:app --app-dir src --reload
```

The API is available at `http://localhost:8000`.

## Issue A Token

```bash
curl -X POST http://localhost:8000/api/devices/token \
	-H "Content-Type: application/json" \
	-d '{"device_id":"esp32-001","device_secret":"device-secret-001"}'
```

Example response shape:

```json
{
	"access_token": "<jwt>",
	"token_type": "Bearer",
	"expires_in": 3600000
}
```

Copy only `access_token`. Do not add `Bearer`, quotes, or whitespace.

## Connect with MQTTX

Use the token as the MQTT password:

| Field | Plain MQTT | TLS MQTT |
| --- | --- | --- |
| Host | `localhost` | `localhost` |
| Port | `1883` | `8883` |
| TLS | Disabled | Enabled |
| Client ID | `esp32-001` | `esp32-001` |
| Username | `esp32-001` | `esp32-001` |
| Password | Raw `access_token` | Raw `access_token` |

Port `18083` is the EMQX Dashboard/API port, not an MQTT port.

The EMQX JWT authenticator should use:

```text
mechanism: jwt
from: password
algorithm: hmac-based
secret_base64_encoded: false
precondition: is_jwt(password)
```

The EMQX secret must exactly match `MQTT_JWT_SECRET`.

## Health Checks

| Endpoint | Purpose | Success |
| --- | --- | --- |
| `GET /health` | Simple application check | `200` with `{"status":"ok"}` |
| `GET /health/liveness` | Process is alive | `204` |
| `GET /health/readiness` | JWT configuration is available | `204` |
| `GET /health/startup` | Application startup completed | `204` |

Interactive API documentation is available at `http://localhost:8000/docs`.

## Project Layout

```text
src/
	app.py       FastAPI application and routes
	data.py      Device registry used by the example
	models.py    Request and response models
	security.py  Device verification and JWT creation
	settings.py  Pydantic settings loaded from .env
```

## Security Notes

- Replace the example device registry before production use.
- Store device secrets in a database or secret manager, not source code.
- Use a long, random JWT secret and rotate it deliberately with EMQX.
- Never commit `.env` or paste access tokens into logs or issue trackers.
- Use TLS (`8883`) outside local development.

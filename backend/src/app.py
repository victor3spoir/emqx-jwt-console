from contextlib import asynccontextmanager

from fast_healthchecks.checks.function import FunctionHealthCheck
from fast_healthchecks.execution import Probe
from fast_healthchecks.integrations.base import build_probe_route_options
from fast_healthchecks.integrations.fastapi import HealthcheckRouter
from fastapi import FastAPI, HTTPException, status

from models import TokenRequest, TokenResponse
from security import authenticate_device, generate_mqtt_jwt
from settings import settings

healthcheck_router = HealthcheckRouter(
    Probe(name="liveness", checks=[]),
    Probe(
        name="readiness",
        checks=[
            FunctionHealthCheck(
                func=lambda: bool(settings.mqtt_jwt_secret),
                name="JWT configuration",
            )
        ],
    ),
    Probe(name="startup", checks=[]),
    options=build_probe_route_options(prefix="/health"),
)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    try:
        yield
    finally:
        await healthcheck_router.close()


app = FastAPI(
    title="IoT MQTT Authentication API",
    version="1.0.0",
    lifespan=lifespan,
)
app.include_router(healthcheck_router)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/devices/token", response_model=TokenResponse)
def issue_token(request: TokenRequest):
    valid = authenticate_device(request.device_id, request.device_secret)

    if not valid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid device credentials",
        )

    token = generate_mqtt_jwt(request.device_id)

    return TokenResponse(access_token=token)

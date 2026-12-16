# --------------------------------------------------
# REQUEST / RESPONSE MODELS
# --------------------------------------------------


from pydantic import BaseModel, Field

from settings import settings


class TokenRequest(BaseModel):
    device_id: str = Field(min_length=1, max_length=128)
    device_secret: str = Field(min_length=16, max_length=256)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "Bearer"
    expires_in: int = settings.jwt_expire_seconds

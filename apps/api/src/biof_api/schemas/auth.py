from pydantic import BaseModel


class TokenValidationResponse(BaseModel):
    valid: bool
    subject: str

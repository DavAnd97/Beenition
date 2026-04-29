from pydantic import BaseModel


class HealthCheckOutSchema(BaseModel):
    status: str = "ok"

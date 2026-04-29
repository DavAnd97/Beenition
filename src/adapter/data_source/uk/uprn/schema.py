from pydantic import BaseModel


class UPRNSchema(BaseModel):
    UPRN: str
    X_COORDINATE: float
    Y_COORDINATE: float
    LATITUDE: float
    LONGITUDE: float

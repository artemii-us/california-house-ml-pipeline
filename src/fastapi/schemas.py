from pydantic import BaseModel, ConfigDict, Field


class PredictionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    MedInc: float = Field(ge=0, le=20)
    HouseAge: float = Field(ge=1, le=52)
    AveRooms: float = Field(gt=0, le=150)
    AveBedrms: float = Field(gt=0, le=50)
    Population: float = Field(ge=1, le=40000)
    AveOccup: float = Field(gt=0, le=1000)
    Latitude: float = Field(ge=32, le=42)
    Longitude: float = Field(ge=-125, le=-114)


class PredictionResponse(BaseModel):
    prediction: float
    model_version: str
    request_id: str


class HealthResponse(BaseModel):
    status: str
    active_version: str | None


class ModelInfo(BaseModel):
    version: str
    path: str
    sha256: str
    metrics: dict
    status: str

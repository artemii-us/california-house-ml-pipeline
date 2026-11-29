from enum import StrEnum
from pathlib import Path

from pydantic import BaseModel, Field


class Regressor(StrEnum):
    Ridge = "Ridge"
    HubberRegressor = "HuberRegressor"


class ExperimentConfig(BaseModel):
    dataset_path: Path
    chunks: int = Field(gt=0)
    model: Regressor
    random_state: int = Field(ge=0)
    hyperparameters: dict

from pathlib import Path

import pytest
from pydantic import ValidationError

from src.config import ExperimentConfig, Regressor


def test_correct_config():
    config = ExperimentConfig(
        dataset_path=Path("data/raw/california_housing.csv"),
        chunks=1000,
        model=Regressor.Ridge,
        random_state=42,
        hyperparameters={},
    )

    assert config.chunks == 1000
    assert config.model == Regressor.Ridge
    assert config.random_state == 42


def test_negative_chunks():
    with pytest.raises(ValidationError):
        ExperimentConfig(
            dataset_path=Path("data/raw/california_housing.csv"),
            chunks=-1000,
            model=Regressor.Ridge,
            random_state=42,
            hyperparameters={},
        )


def test_unkwnown_model():
    with pytest.raises(ValidationError):
        ExperimentConfig(
            dataset_path=Path("data/raw/california_housing.csv"),
            chunks=1000,
            model="CHAT GPT ULTRA",
            random_state=42,
            hyperparameters={},
        )

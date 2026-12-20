import sys
from pathlib import Path

import pandas as pd
from sklearn.linear_model import HuberRegressor, Ridge
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path("..").resolve() / "src"))
from config import ExperimentConfig


class Regression:
    def __init__(self):
        self.best_model = None
        self.best_config = None
        self.best_score = float("inf")

    def predict(self, X: pd.DataFrame) -> pd.Series:
        if self.best_model is None:
            raise RuntimeError("Model has not been trained")

        return self.best_model.predict(X)

    def fit(self, configs: list[ExperimentConfig]) -> None:
        for config in configs:
            X_train, Y_train, X_test, Y_test, X_val, Y_val = self.split_data(config)

            pipeline = self.create_pipeline(config)
            pipeline.fit(X_train, Y_train)

            predictions = pipeline.predict(X_val)
            score = mean_absolute_error(Y_val, predictions)

            if score < self.best_score:
                self.best_score = score
                self.best_model = pipeline
                self.best_config = config

    def split_data(
        self,
        config: ExperimentConfig,
    ) -> tuple:
        dataset = pd.read_csv(config.dataset_path)

        X = dataset.drop(columns=["MedHouseVal"])
        Y = dataset["MedHouseVal"]

        X_train, x, Y_train, y = train_test_split(
            X,
            Y,
            test_size=0.3,
            random_state=config.random_state,
        )

        X_test, X_val, Y_test, Y_val = train_test_split(
            x,
            y,
            test_size=0.5,
            random_state=config.random_state,
        )

        return X_train, Y_train, X_test, Y_test, X_val, Y_val

    def create_pipeline(self, config: ExperimentConfig) -> Pipeline:
        alpha = config.hyperparameters.get("alpha", 1.0)
        epsilon = config.hyperparameters.get("epsilon", 0.001)

        if config.model == "Ridge":
            regressor = Ridge(alpha=alpha)
        elif config.model == "HuberRegressor":
            regressor = HuberRegressor(
                alpha=alpha,
                epsilon=epsilon,
            )
        else:
            raise ValueError(f"Unknown model: {config.model}")

        return Pipeline(
            [
                ("scaler", StandardScaler()),
                ("regressor", regressor),
            ]
        )

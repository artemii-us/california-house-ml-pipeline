from enum import Enum

import pandas as pd


class OutlierMethod(Enum):
    IQR = "iqr"
    STD = "std"


class ColumnStats:
    column: pd.Series

    def __init__(self, column: pd.Series):
        self.column = column

    def name(self) -> str:

        return str(self.column.name)

    def data_type(self) -> str:
        return str(self.column.dtype)

    def total_rows(self) -> int:

        return int(self.column.size)

    def missing_values(self) -> int:
        return int(self.column.isna().sum())

    def mean(self) -> float:
        return round(float(self.column.mean()), 3)

    def median(self) -> float:
        return round(float(self.column.median()), 3)

    def std(self) -> float:
        return round(float(self.column.std()), 3)

    def min(self) -> float:
        return round(float(self.column.min()), 3)

    def q1(self) -> float:
        return round(float(self.column.quantile(0.25)), 3)

    def q3(self) -> float:
        return round(float(self.column.quantile(0.75)), 3)

    def max(self) -> float:
        return round(float(self.column.max()), 3)

    def iqr(self) -> float:
        return round(float(self.column.quantile(0.75) - self.column.quantile(0.25)), 3)

    def skewness(self) -> float:
        return round(float(self.column.skew()), 3)

    def outlier(self, method: OutlierMethod) -> int:
        values = self.column.dropna()
        if values.empty:
            return 0

        if method == OutlierMethod.IQR:
            q1 = values.quantile(0.25)
            q3 = values.quantile(0.75)
            spread = q3 - q1
            lower_bound = q1 - 1.5 * spread
            upper_bound = q3 + 1.5 * spread
        else:
            mean = values.mean()
            std = values.std()
            lower_bound = mean - 3 * std
            upper_bound = mean + 3 * std

        return int(((values < lower_bound) | (values > upper_bound)).sum())

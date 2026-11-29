from abc import ABC, abstractmethod
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from stats import ColumnStats, OutlierMethod


class AbstractStatsRepresenter(ABC):
    @classmethod
    @abstractmethod
    def represent(cls, stat: ColumnStats) -> None:
        raise NotImplementedError


class TextStatsRepresenter(AbstractStatsRepresenter):
    @classmethod
    def represent(cls, stat: ColumnStats) -> None:
        print(f"\nSTATS FOR: {stat.name()}")
        print(f"Data type:          {stat.data_type()}")
        print(f"Total observations: {stat.total_rows()}")
        print(f"Missing values:     {stat.missing_values()}")
        print(f"Mean:               {stat.mean()}")
        print(f"Median:             {stat.median()}")
        print(f"Std:                {stat.std()}")
        print(f"Min:                {stat.min()}")
        print(f"Q1:                 {stat.q1()}")
        print(f"Q3:                 {stat.q3()}")
        print(f"Max:                {stat.max()}")
        print(f"IQR:                {stat.iqr()}")
        print(f"Skewness:           {stat.skewness()}")
        print(f"Outliers (IQR):     {stat.outlier(OutlierMethod.IQR)}")
        print(f"Outliers (STD):     {stat.outlier(OutlierMethod.STD)}")


class HistogramRepresenter(AbstractStatsRepresenter):
    @classmethod
    def represent(cls, stat: ColumnStats) -> None:
        values = stat.column.dropna()
        plt.figure(figsize=(10, 6))
        plt.hist(values, bins=30, edgecolor="black")
        plt.axvline(values.mean(), linestyle="--", label="Mean")
        plt.axvline(values.median(), linestyle="-", label="Median")
        plt.title(f"Distribution of {stat.name()}")
        plt.xlabel(stat.name())
        plt.ylabel("Frequency")
        plt.legend()
        plt.grid(axis="y", alpha=0.3)
        plt.tight_layout()
        plt.show()


class BoxplotRepresenter(AbstractStatsRepresenter):
    @classmethod
    def represent(cls, stat: ColumnStats) -> None:
        plt.figure(figsize=(10, 5))
        sns.boxplot(x=stat.column.dropna())
        plt.title(f"Boxplot of {stat.name()}")
        plt.xlabel(stat.name())
        plt.tight_layout()
        plt.show()


class OutlierComparisonRepresenter(AbstractStatsRepresenter):
    @classmethod
    def represent(cls, stat: ColumnStats) -> None:
        methods = ["IQR", "STD"]
        counts = [stat.outlier(OutlierMethod.IQR), stat.outlier(OutlierMethod.STD)]
        denominator = stat.total_rows() - stat.missing_values()
        percentages = [
            count / denominator * 100 if denominator else 0 for count in counts
        ]
        plt.figure(figsize=(8, 5))
        bars = plt.bar(methods, counts)
        for bar, count, percentage in zip(bars, counts, percentages, strict=False):
            plt.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height(),
                f"{count} ({percentage:.2f}%)",
                ha="center",
                va="bottom",
            )
        plt.title(f"Outlier Detection: {stat.name()}")
        plt.xlabel("Detection Method")
        plt.ylabel("Number of Outliers")
        plt.tight_layout()
        plt.show()


class CorrelationHeatmapRepresenter:
    @classmethod
    def represent(cls, stats: list[ColumnStats]) -> None:
        columns = {stat.name(): stat.column for stat in stats}
        correlation = pd.DataFrame(columns).corr(numeric_only=True)
        plt.figure(figsize=(12, 8))
        sns.heatmap(correlation, annot=True, cmap="coolwarm", fmt=".2f")
        plt.title("Correlation Heatmap")
        plt.tight_layout()
        plt.show()


class ScatterRepresenter:
    @classmethod
    def represent(cls, x_stat: ColumnStats, y_stat: ColumnStats) -> None:
        plt.figure(figsize=(10, 6))
        sns.scatterplot(x=x_stat.column, y=y_stat.column, alpha=0.3)
        plt.xlabel(x_stat.name())
        plt.ylabel(y_stat.name())
        plt.title(f"{x_stat.name()} vs {y_stat.name()}")
        plt.tight_layout()
        plt.show()


class CSVStatsRepresenter:
    @classmethod
    def represent(cls, stats: list[ColumnStats], path: Path) -> None:
        rows = []
        for stat in stats:
            rows.append(
                {
                    "column": stat.name(),
                    "data_type": stat.data_type(),
                    "total_rows": stat.total_rows(),
                    "missing_values": stat.missing_values(),
                    "mean": stat.mean(),
                    "median": stat.median(),
                    "std": stat.std(),
                    "min": stat.min(),
                    "q1": stat.q1(),
                    "q3": stat.q3(),
                    "max": stat.max(),
                    "iqr": stat.iqr(),
                    "skewness": stat.skewness(),
                    "outliers_iqr": stat.outlier(OutlierMethod.IQR),
                    "outliers_std": stat.outlier(OutlierMethod.STD),
                }
            )

        result = pd.DataFrame(rows)
        path.parent.mkdir(parents=True, exist_ok=True)
        result.to_csv(path, index=False, encoding="utf-8")

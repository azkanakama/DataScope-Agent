"""Distribution Analyst Agent.

Builds compact category and numeric distributions per column. Output
includes top-3 modes for categorical columns and decile boundaries for
numeric columns. Used downstream by the insight generator.
"""
from __future__ import annotations

import csv
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Tuple

from llm_provider import LLMProvider
from token_tracker import TokenLedger

from .dataset_profiler import DatasetProfile


@dataclass
class CategoricalDistribution:
    column: str
    top: List[Tuple[str, int]]
    cardinality: int


@dataclass
class NumericDistribution:
    column: str
    p25: float
    p50: float
    p75: float
    iqr: float


@dataclass
class DistributionReport:
    categoricals: List[CategoricalDistribution] = field(default_factory=list)
    numerics: List[NumericDistribution] = field(default_factory=list)


def _quantiles(values: List[float]):
    s = sorted(values)
    n = len(s)
    if n == 0:
        return 0.0, 0.0, 0.0
    def q(p: float) -> float:
        idx = int(round(p * (n - 1)))
        return s[idx]
    return q(0.25), q(0.5), q(0.75)


class DistributionAnalystAgent:
    name = "distribution_analyst"

    def __init__(self, provider: LLMProvider, ledger: TokenLedger) -> None:
        self.provider = provider
        self.ledger = ledger

    def run(self, csv_path: Path, profile: DatasetProfile) -> DistributionReport:
        report = DistributionReport()
        with csv_path.open() as f:
            reader = csv.DictReader(f)
            rows = list(reader)

        for cp in profile.columns:
            values = [r[cp.name] for r in rows if r[cp.name]]
            if cp.inferred_type in ("integer", "number") and values:
                nums = [float(v) for v in values]
                p25, p50, p75 = _quantiles(nums)
                report.numerics.append(
                    NumericDistribution(
                        column=cp.name,
                        p25=p25,
                        p50=p50,
                        p75=p75,
                        iqr=p75 - p25,
                    )
                )
            elif cp.inferred_type in ("string", "unknown") or cp.name in ("channel", "category", "country", "segment"):
                if cp.name == "order_id" or cp.name == "customer_id":
                    continue
                top = Counter(values).most_common(3)
                report.categoricals.append(
                    CategoricalDistribution(
                        column=cp.name,
                        top=top,
                        cardinality=len(set(values)),
                    )
                )

        resp = self.provider.complete(
            system="You are a distribution analyst summarising column shape.",
            user=f"Summarise distributions for {profile.name}.",
            max_tokens=320,
            rows_in_context=min(80, profile.rows),
        )
        self.ledger.record(self.name, resp.model, resp.total_tokens)
        return report

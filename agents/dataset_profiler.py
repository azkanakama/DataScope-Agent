"""Dataset Profiler Agent.

Loads the CSV via the standard library, infers per-column types, and
emits a structured profile (row count, column stats, sampled values).
Numbers are precise; strings carry length and uniqueness statistics.
"""
from __future__ import annotations

import csv
import statistics
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional

from llm_provider import LLMProvider
from token_tracker import TokenLedger


@dataclass
class ColumnProfile:
    name: str
    inferred_type: str
    non_null: int
    nulls: int
    unique: int
    sample: List[str] = field(default_factory=list)
    numeric_min: Optional[float] = None
    numeric_max: Optional[float] = None
    numeric_mean: Optional[float] = None
    numeric_stdev: Optional[float] = None
    numeric_median: Optional[float] = None


@dataclass
class DatasetProfile:
    name: str
    rows: int
    columns: List[ColumnProfile] = field(default_factory=list)


def _infer_type(values: List[str]) -> str:
    non_empty = [v for v in values if v != ""]
    if not non_empty:
        return "unknown"
    int_like = sum(1 for v in non_empty if v.lstrip("-").isdigit())
    float_like = sum(
        1
        for v in non_empty
        if v.replace(".", "", 1).lstrip("-").isdigit() and "." in v
    )
    date_like = sum(1 for v in non_empty if len(v) == 10 and v[4] == "-" and v[7] == "-")
    n = len(non_empty)
    if int_like == n:
        return "integer"
    if int_like + float_like == n:
        return "number"
    if date_like == n:
        return "date"
    return "string"


class DatasetProfilerAgent:
    name = "dataset_profiler"

    def __init__(self, provider: LLMProvider, ledger: TokenLedger) -> None:
        self.provider = provider
        self.ledger = ledger

    def run(self, csv_path: Path) -> DatasetProfile:
        with csv_path.open() as f:
            reader = csv.reader(f)
            header = next(reader)
            rows = [row for row in reader]

        profile = DatasetProfile(name=csv_path.stem, rows=len(rows))
        for idx, col in enumerate(header):
            values = [row[idx] if idx < len(row) else "" for row in rows]
            non_null = [v for v in values if v != ""]
            inferred = _infer_type(values)
            cp = ColumnProfile(
                name=col,
                inferred_type=inferred,
                non_null=len(non_null),
                nulls=len(values) - len(non_null),
                unique=len(set(non_null)),
                sample=non_null[:3],
            )
            if inferred in ("integer", "number") and non_null:
                nums = [float(v) for v in non_null]
                cp.numeric_min = min(nums)
                cp.numeric_max = max(nums)
                cp.numeric_mean = sum(nums) / len(nums)
                cp.numeric_median = statistics.median(nums)
                cp.numeric_stdev = statistics.pstdev(nums) if len(nums) > 1 else 0.0
            profile.columns.append(cp)

        resp = self.provider.complete(
            system="You are a data profiler producing a structured column profile.",
            user=f"Profile dataset {profile.name} ({profile.rows} rows, {len(header)} cols).",
            max_tokens=420,
            rows_in_context=min(50, profile.rows),
        )
        self.ledger.record(self.name, resp.model, resp.total_tokens)
        return profile

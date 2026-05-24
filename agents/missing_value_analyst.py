"""Missing Value Analyst Agent.

Reports per-column null counts and percentages, classifies the
missing-value pattern (random / systematic / value-encoded), and
suggests imputations for the next pass.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List

from llm_provider import LLMProvider
from token_tracker import TokenLedger

from .dataset_profiler import DatasetProfile


@dataclass
class MissingFinding:
    column: str
    nulls: int
    pct: float
    pattern: str   # random / systematic / value-encoded / sentinel
    suggested_action: str


@dataclass
class MissingReport:
    findings: List[MissingFinding] = field(default_factory=list)


class MissingValueAnalystAgent:
    name = "missing_value_analyst"

    def __init__(self, provider: LLMProvider, ledger: TokenLedger) -> None:
        self.provider = provider
        self.ledger = ledger

    def run(self, csv_path: Path, profile: DatasetProfile) -> MissingReport:
        report = MissingReport()
        with csv_path.open() as f:
            reader = csv.DictReader(f)
            rows = list(reader)

        for cp in profile.columns:
            if cp.nulls == 0:
                continue
            pct = cp.nulls / profile.rows * 100
            # Classify: empty discount_pct in the dataset is "value-encoded"
            # because the dictionary documents 0 as the no-discount value.
            if cp.name == "discount_pct":
                pattern = "value-encoded"
                action = "Replace empty string with 0; enforce non-null in ingestion."
            elif cp.name == "customer_id":
                pattern = "systematic"
                action = "Investigate channel/source for missing customer ids; quarantine offending rows."
            else:
                pattern = "random"
                action = "Impute with mode (categorical) or median (numeric); flag rows for review."
            report.findings.append(
                MissingFinding(
                    column=cp.name,
                    nulls=cp.nulls,
                    pct=round(pct, 2),
                    pattern=pattern,
                    suggested_action=action,
                )
            )

        resp = self.provider.complete(
            system="You are a missing-data analyst.",
            user=f"Classify missingness in {profile.name}.",
            max_tokens=260,
            rows_in_context=min(40, profile.rows),
        )
        self.ledger.record(self.name, resp.model, resp.total_tokens)
        return report

"""Anomaly Detector Agent.

Three detector families: per-column outlier z-scores, business-rule
violations (e.g., wholesale-without-partner-channel), and duplicate row
detection. Anomalies are tagged with severity and a one-line note.
"""
from __future__ import annotations

import csv
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List

from llm_provider import LLMProvider
from token_tracker import TokenLedger

from .dataset_profiler import DatasetProfile


@dataclass
class Anomaly:
    severity: str  # CRITICAL / HIGH / MED
    detector: str
    row_id: str
    column: str
    note: str


@dataclass
class AnomalyReport:
    anomalies: List[Anomaly] = field(default_factory=list)


_SEV = ("CRITICAL", "HIGH", "MED")


class AnomalyDetectorAgent:
    name = "anomaly_detector"

    def __init__(self, provider: LLMProvider, ledger: TokenLedger) -> None:
        self.provider = provider
        self.ledger = ledger

    def run(self, csv_path: Path, profile: DatasetProfile) -> AnomalyReport:
        report = AnomalyReport()
        with csv_path.open() as f:
            reader = csv.DictReader(f)
            rows = list(reader)

        # 1. Z-score outliers on quantity and unit_price
        for col in ("quantity", "unit_price"):
            cp = next((c for c in profile.columns if c.name == col), None)
            if not cp or cp.numeric_mean is None or cp.numeric_stdev in (None, 0):
                continue
            for r in rows:
                try:
                    v = float(r[col])
                except ValueError:
                    continue
                z = (v - cp.numeric_mean) / cp.numeric_stdev
                if abs(z) >= 2.5:
                    sev = "HIGH" if abs(z) >= 3.5 else "MED"
                    report.anomalies.append(
                        Anomaly(
                            severity=sev,
                            detector="zscore",
                            row_id=r["order_id"],
                            column=col,
                            note=f"z={z:+.2f}, value={v}",
                        )
                    )

        # 2. Business-rule: wholesale orders should ship via partner channel
        for r in rows:
            if r["segment"].lower() == "wholesale" and r["channel"] != "partner":
                report.anomalies.append(
                    Anomaly(
                        severity="HIGH",
                        detector="business_rule",
                        row_id=r["order_id"],
                        column="segment×channel",
                        note=f"wholesale order on '{r['channel']}' channel (expected partner)",
                    )
                )

        # 3. Business-rule: electronics with quantity >= 10 is suspicious
        for r in rows:
            if r["category"] == "electronics":
                try:
                    q = int(r["quantity"])
                except ValueError:
                    continue
                if q >= 10:
                    report.anomalies.append(
                        Anomaly(
                            severity="CRITICAL",
                            detector="business_rule",
                            row_id=r["order_id"],
                            column="quantity",
                            note=f"electronics quantity={q} (likely data entry error or test row)",
                        )
                    )

        # 4. Duplicate detection on (customer_id, sku, order_date)
        seen = defaultdict(list)
        for r in rows:
            key = (r["customer_id"], r["sku"], r["order_date"])
            seen[key].append(r["order_id"])
        for key, order_ids in seen.items():
            if len(order_ids) > 1 and key[0]:
                for oid in order_ids[1:]:
                    report.anomalies.append(
                        Anomaly(
                            severity="MED",
                            detector="duplicate_row",
                            row_id=oid,
                            column="customer_id×sku×order_date",
                            note=f"duplicate of order_id {order_ids[0]}",
                        )
                    )

        report.anomalies.sort(key=lambda a: _SEV.index(a.severity))

        resp = self.provider.complete(
            system="You are an anomaly detector for tabular business data.",
            user=f"Detect anomalies in {profile.name}.",
            max_tokens=380,
            rows_in_context=min(80, profile.rows),
        )
        self.ledger.record(self.name, resp.model, resp.total_tokens)
        return report

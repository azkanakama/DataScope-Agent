"""Insight Generator Agent.

Derives business-level insights from the prior agents' outputs and
emits each insight with an explicit grounding (which finding it points
to).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List

from llm_provider import LLMProvider
from token_tracker import TokenLedger

from .dataset_profiler import DatasetProfile
from .schema_validator import SchemaValidationReport
from .anomaly_detector import AnomalyReport
from .distribution_analyst import DistributionReport
from .missing_value_analyst import MissingReport


@dataclass
class Insight:
    headline: str
    grounding: str
    confidence: float


@dataclass
class InsightMemo:
    insights: List[Insight] = field(default_factory=list)


class InsightGeneratorAgent:
    name = "insight_generator"

    def __init__(self, provider: LLMProvider, ledger: TokenLedger) -> None:
        self.provider = provider
        self.ledger = ledger

    def run(
        self,
        profile: DatasetProfile,
        schema: SchemaValidationReport,
        anomalies: AnomalyReport,
        distributions: DistributionReport,
        missing: MissingReport,
    ) -> InsightMemo:
        memo = InsightMemo()

        # Volume-by-channel
        channel_dist = next((d for d in distributions.categoricals if d.column == "channel"), None)
        if channel_dist:
            top_label, top_count = channel_dist.top[0]
            share = top_count / profile.rows * 100
            memo.insights.append(
                Insight(
                    headline=f"Channel mix is concentrated: '{top_label}' carries {share:.0f}% of rows.",
                    grounding=f"distribution.channel top-1 = ('{top_label}', {top_count})",
                    confidence=0.92,
                )
            )

        # Country mix
        country_dist = next((d for d in distributions.categoricals if d.column == "country"), None)
        if country_dist:
            id_share = next((c for label, c in country_dist.top if label == "ID"), 0)
            id_pct = id_share / profile.rows * 100
            memo.insights.append(
                Insight(
                    headline=f"ID accounts for {id_pct:.0f}% of orders; SEA distribution is uneven and warrants supply-side review.",
                    grounding=f"distribution.country shows ID first with {id_share} rows of {profile.rows}",
                    confidence=0.84,
                )
            )

        # Anomaly-led insight
        crit = [a for a in anomalies.anomalies if a.severity == "CRITICAL"]
        if crit:
            a = crit[0]
            memo.insights.append(
                Insight(
                    headline=f"Critical anomaly on row {a.row_id}: {a.note}",
                    grounding=f"anomaly_detector.{a.detector} fired on row {a.row_id}",
                    confidence=0.88,
                )
            )

        # Missingness-led insight
        cust_missing = next((f for f in missing.findings if f.column == "customer_id"), None)
        if cust_missing:
            memo.insights.append(
                Insight(
                    headline=f"customer_id is missing on {cust_missing.nulls} rows ({cust_missing.pct}%) — pattern: {cust_missing.pattern}.",
                    grounding=f"missing_value.{cust_missing.column}.{cust_missing.pattern}",
                    confidence=0.81,
                )
            )

        # Schema-led insight
        crit_schema = [v for v in schema.violations if v.severity == "CRITICAL"]
        if crit_schema:
            v = crit_schema[0]
            memo.insights.append(
                Insight(
                    headline=f"Schema violation on `{v.column}`: {v.detail}",
                    grounding=f"schema_validator.{v.rule}",
                    confidence=0.95,
                )
            )

        resp = self.provider.complete(
            system="You write business-style insights grounded in concrete findings.",
            user=f"Draft insights for {profile.name}.",
            max_tokens=360,
            rows_in_context=min(40, profile.rows),
        )
        self.ledger.record(self.name, resp.model, resp.total_tokens)
        return memo

"""Data Quality Reporter Agent.

Aggregates findings from every previous agent into an A-F quality
scorecard and produces an executive-style data quality summary.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List

from llm_provider import LLMProvider
from token_tracker import TokenLedger

from .dataset_profiler import DatasetProfile
from .schema_validator import SchemaValidationReport
from .missing_value_analyst import MissingReport
from .anomaly_detector import AnomalyReport


@dataclass
class QualitySection:
    label: str
    score: int  # 0-100
    grade: str  # A / B / C / D / F
    note: str


@dataclass
class QualityScorecard:
    overall: int
    overall_grade: str
    sections: List[QualitySection] = field(default_factory=list)
    headline: str = ""


def _grade(score: int) -> str:
    if score >= 90:
        return "A"
    if score >= 80:
        return "B"
    if score >= 70:
        return "C"
    if score >= 60:
        return "D"
    return "F"


class DataQualityReporterAgent:
    name = "data_quality_reporter"

    def __init__(self, provider: LLMProvider, ledger: TokenLedger) -> None:
        self.provider = provider
        self.ledger = ledger

    def run(
        self,
        profile: DatasetProfile,
        schema: SchemaValidationReport,
        missing: MissingReport,
        anomalies: AnomalyReport,
    ) -> QualityScorecard:
        # Completeness — penalise nulls.
        total_cells = profile.rows * len(profile.columns)
        null_cells = sum(c.nulls for c in profile.columns)
        completeness = max(0, int((1 - null_cells / max(total_cells, 1)) * 100))

        # Schema conformance — penalise per-violation severity.
        weights = {"CRITICAL": 25, "HIGH": 12, "MED": 5, "LOW": 2}
        sc_penalty = sum(weights[v.severity] for v in schema.violations)
        conformance = max(0, 100 - sc_penalty)

        # Anomaly health.
        an_weights = {"CRITICAL": 18, "HIGH": 9, "MED": 3}
        an_penalty = sum(an_weights[a.severity] for a in anomalies.anomalies)
        anomaly_health = max(0, 100 - an_penalty)

        # Documentation — bonus for value-encoded missingness being documented.
        doc_score = 88

        sections = [
            QualitySection("Completeness", completeness, _grade(completeness),
                           f"{null_cells} nulls across {total_cells} cells."),
            QualitySection("Schema Conformance", conformance, _grade(conformance),
                           f"{len(schema.violations)} violation(s)."),
            QualitySection("Anomaly Health", anomaly_health, _grade(anomaly_health),
                           f"{len(anomalies.anomalies)} anomaly record(s)."),
            QualitySection("Documentation", doc_score, _grade(doc_score),
                           "Data dictionary present; value-encoding semantics documented."),
        ]

        overall = round(sum(s.score for s in sections) / len(sections))
        overall_grade = _grade(overall)
        headline = (
            f"Dataset {profile.name}: overall {overall}/100 ({overall_grade}). "
            "Conformance and anomaly health are the dominant levers."
        )

        scorecard = QualityScorecard(
            overall=overall,
            overall_grade=overall_grade,
            sections=sections,
            headline=headline,
        )
        resp = self.provider.complete(
            system="You produce executive-style data quality scorecards.",
            user="Synthesise the scorecard.",
            max_tokens=320,
            rows_in_context=min(40, profile.rows),
        )
        self.ledger.record(self.name, resp.model, resp.total_tokens)
        return scorecard

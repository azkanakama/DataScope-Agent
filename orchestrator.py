"""Orchestrator for DataScope Agent.

Runs the seven-agent profiling pipeline and renders an analyst-style
terminal output: ASCII tables, percentages, A-F quality scorecard.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import List

from agents import (
    AnomalyDetectorAgent,
    DataQualityReporterAgent,
    DatasetProfilerAgent,
    DistributionAnalystAgent,
    InsightGeneratorAgent,
    MissingValueAnalystAgent,
    SchemaValidatorAgent,
)
from llm_provider import LLMProvider
from token_tracker import TokenLedger


SEV_TAGS = {
    "CRITICAL": "\033[1;31mCRIT\033[0m",
    "HIGH": "\033[1;33mHIGH\033[0m",
    "MED": "\033[36mMED \033[0m",
    "LOW": "\033[37mLOW \033[0m",
}


@dataclass
class PipelineResult:
    profile: object
    schema: object
    missing: object
    anomalies: object
    distributions: object
    insights: object
    scorecard: object


def _table(headers: List[str], rows: List[List[str]]) -> str:
    widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            widths[i] = max(widths[i], len(str(cell)))
    sep = "+" + "+".join("-" * (w + 2) for w in widths) + "+"
    out = [sep, "| " + " | ".join(h.ljust(w) for h, w in zip(headers, widths)) + " |", sep]
    for row in rows:
        out.append("| " + " | ".join(str(c).ljust(w) for c, w in zip(row, widths)) + " |")
    out.append(sep)
    return "\n".join(out)


def _grade_block(grade: str) -> str:
    colour = {"A": "32", "B": "32", "C": "33", "D": "33", "F": "31"}[grade]
    return f"\033[1;{colour}m{grade}\033[0m"


class Orchestrator:
    def __init__(self, repo_root: Path) -> None:
        self.repo_root = repo_root
        self.provider = LLMProvider()
        self.ledger = TokenLedger()
        self.profiler = DatasetProfilerAgent(self.provider, self.ledger)
        self.schema_validator = SchemaValidatorAgent(self.provider, self.ledger)
        self.missing_analyst = MissingValueAnalystAgent(self.provider, self.ledger)
        self.anomaly_detector = AnomalyDetectorAgent(self.provider, self.ledger)
        self.distribution_analyst = DistributionAnalystAgent(self.provider, self.ledger)
        self.insight_generator = InsightGeneratorAgent(self.provider, self.ledger)
        self.quality_reporter = DataQualityReporterAgent(self.provider, self.ledger)

    def run(self) -> PipelineResult:
        csv_path = self.repo_root / "data" / "sample_dataset.csv"
        schema_path = self.repo_root / "data" / "sample_schema.json"

        print("┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓")
        print("┃ DataScope Agent · dataset intelligence pipeline                ┃")
        print(f"┃ mode: {self.provider.mode:<6}    dataset: {csv_path.name:<37} ┃")
        print("┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛")
        print()

        print("→ stage 1   dataset profiler")
        profile = self.profiler.run(csv_path)
        print(f"   rows: {profile.rows:,}    columns: {len(profile.columns)}")
        rows = []
        for cp in profile.columns:
            stats = ""
            if cp.numeric_mean is not None:
                stats = f"min={cp.numeric_min:g} max={cp.numeric_max:g} mean={cp.numeric_mean:.2f}"
            else:
                stats = f"unique={cp.unique}"
            rows.append([cp.name, cp.inferred_type, f"{cp.non_null}/{profile.rows}", str(cp.nulls), stats])
        print(_table(["column", "type", "non-null", "nulls", "stats"], rows))

        print("\n→ stage 2   schema validator")
        schema = self.schema_validator.run(csv_path, schema_path, profile)
        if not schema.violations:
            print("   ✓ no violations")
        for v in schema.violations:
            samples = (" · samples=" + ", ".join(v.sample_values)) if v.sample_values else ""
            print(f"   {SEV_TAGS[v.severity]} {v.rule:<24} column={v.column:<14} {v.detail}{samples}")

        print("\n→ stage 3   missing-value analyst")
        missing = self.missing_analyst.run(csv_path, profile)
        if not missing.findings:
            print("   ✓ no missing values")
        for f in missing.findings:
            print(f"   · {f.column:<14} nulls={f.nulls:<3} ({f.pct:>5.2f}%)  pattern={f.pattern:<14} → {f.suggested_action}")

        print("\n→ stage 4   anomaly detector")
        anomalies = self.anomaly_detector.run(csv_path, profile)
        if not anomalies.anomalies:
            print("   ✓ no anomalies")
        for a in anomalies.anomalies[:8]:
            print(f"   {SEV_TAGS[a.severity]} row={a.row_id:<6} {a.detector:<14} {a.column:<22} {a.note}")
        if len(anomalies.anomalies) > 8:
            print(f"   … {len(anomalies.anomalies) - 8} more anomalies omitted")

        print("\n→ stage 5   distribution analyst")
        distributions = self.distribution_analyst.run(csv_path, profile)
        for d in distributions.categoricals:
            top_str = ", ".join(f"{lbl}={cnt}" for lbl, cnt in d.top)
            print(f"   · {d.column:<10} cardinality={d.cardinality:<3} top={top_str}")
        for nd in distributions.numerics:
            print(f"   · {nd.column:<14} p25={nd.p25:>8.2f}  p50={nd.p50:>8.2f}  p75={nd.p75:>8.2f}  iqr={nd.iqr:>7.2f}")

        print("\n→ stage 6   insight generator")
        insights = self.insight_generator.run(profile, schema, anomalies, distributions, missing)
        for ins in insights.insights:
            print(f"   ★ ({ins.confidence:.2f})  {ins.headline}")
            print(f"        ↳ grounded in {ins.grounding}")

        print("\n→ stage 7   data quality reporter")
        scorecard = self.quality_reporter.run(profile, schema, missing, anomalies)
        rows = [
            [s.label, str(s.score), s.grade, s.note]
            for s in scorecard.sections
        ]
        rows.append(["OVERALL", str(scorecard.overall), scorecard.overall_grade, scorecard.headline])
        print(_table(["section", "score", "grade", "note"], rows))
        print(f"   overall grade: {_grade_block(scorecard.overall_grade)}")

        return PipelineResult(profile, schema, missing, anomalies, distributions, insights, scorecard)

"""Schema Validator Agent.

Validates the dataset profile against `sample_schema.json`. Each rule
maps to a concrete violation type; output is a list of typed
`SchemaViolation` records ordered by severity.
"""
from __future__ import annotations

import csv
import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List

from llm_provider import LLMProvider
from token_tracker import TokenLedger

from .dataset_profiler import DatasetProfile


@dataclass
class SchemaViolation:
    severity: str  # CRITICAL / HIGH / MED / LOW
    rule: str
    column: str
    detail: str
    sample_values: List[str] = field(default_factory=list)


@dataclass
class SchemaValidationReport:
    violations: List[SchemaViolation] = field(default_factory=list)


_SEV = ("CRITICAL", "HIGH", "MED", "LOW")


class SchemaValidatorAgent:
    name = "schema_validator"

    def __init__(self, provider: LLMProvider, ledger: TokenLedger) -> None:
        self.provider = provider
        self.ledger = ledger

    def run(
        self,
        csv_path: Path,
        schema_path: Path,
        profile: DatasetProfile,
    ) -> SchemaValidationReport:
        schema = json.loads(schema_path.read_text())
        report = SchemaValidationReport()
        col_specs = {c["name"]: c for c in schema["columns"]}

        # Re-read CSV row-by-row so we can capture sample violations.
        with csv_path.open() as f:
            reader = csv.DictReader(f)
            rows = list(reader)

        # Type and pattern checks.
        for cp in profile.columns:
            spec = col_specs.get(cp.name)
            if not spec:
                continue
            expected = spec["type"]
            if expected != cp.inferred_type and not (expected == "number" and cp.inferred_type == "integer"):
                if expected == "enum":
                    pass  # handled below
                else:
                    report.violations.append(
                        SchemaViolation(
                            severity="HIGH",
                            rule="type_mismatch",
                            column=cp.name,
                            detail=f"declared {expected}, inferred {cp.inferred_type}",
                            sample_values=cp.sample,
                        )
                    )
            if expected == "enum":
                allowed = set(spec["values"])
                bad = [r[cp.name] for r in rows if r[cp.name] and r[cp.name] not in allowed]
                if bad:
                    report.violations.append(
                        SchemaViolation(
                            severity="HIGH",
                            rule="enum_violation",
                            column=cp.name,
                            detail=f"{len(bad)} value(s) outside {sorted(allowed)}",
                            sample_values=bad[:3],
                        )
                    )
            if "pattern" in spec:
                pat = re.compile(spec["pattern"])
                bad = [r[cp.name] for r in rows if r[cp.name] and not pat.match(r[cp.name])]
                if bad:
                    report.violations.append(
                        SchemaViolation(
                            severity="MED",
                            rule="pattern_violation",
                            column=cp.name,
                            detail=f"{len(bad)} value(s) fail pattern {spec['pattern']}",
                            sample_values=bad[:3],
                        )
                    )
            if spec.get("nullable") is False and cp.nulls > 0:
                report.violations.append(
                    SchemaViolation(
                        severity="HIGH",
                        rule="unexpected_null",
                        column=cp.name,
                        detail=f"{cp.nulls} null(s) in non-nullable column",
                    )
                )
            if "min" in spec and cp.numeric_min is not None and cp.numeric_min < spec["min"]:
                report.violations.append(
                    SchemaViolation(
                        severity="MED",
                        rule="range_below_min",
                        column=cp.name,
                        detail=f"min={cp.numeric_min} < spec.min={spec['min']}",
                    )
                )
            if "max" in spec and cp.numeric_max is not None and cp.numeric_max > spec["max"]:
                report.violations.append(
                    SchemaViolation(
                        severity="MED",
                        rule="range_above_max",
                        column=cp.name,
                        detail=f"max={cp.numeric_max} > spec.max={spec['max']}",
                    )
                )

        # Primary-key uniqueness.
        pk = schema.get("primary_key")
        if pk:
            seen = set()
            dup = 0
            for r in rows:
                v = r.get(pk, "")
                if v in seen:
                    dup += 1
                seen.add(v)
            if dup > 0:
                report.violations.append(
                    SchemaViolation(
                        severity="CRITICAL",
                        rule="duplicate_primary_key",
                        column=pk,
                        detail=f"{dup} duplicate value(s) on declared primary key",
                    )
                )

        # Computed-column tolerance.
        tol = 0.02
        bad_total = 0
        for r in rows:
            try:
                qty = float(r["quantity"])
                price = float(r["unit_price"])
                disc = float(r["discount_pct"]) if r["discount_pct"] else 0.0
                expected = round(qty * price * (1 - disc / 100), 2)
                actual = float(r["total"])
                if abs(expected - actual) > tol:
                    bad_total += 1
            except (ValueError, KeyError):
                continue
        if bad_total > 0:
            report.violations.append(
                SchemaViolation(
                    severity="HIGH",
                    rule="computed_column_drift",
                    column="total",
                    detail=f"{bad_total} row(s) with total != quantity*unit_price*(1-discount_pct/100)",
                )
            )

        report.violations.sort(key=lambda v: _SEV.index(v.severity))
        resp = self.provider.complete(
            system="You validate dataset rows against a declarative schema.",
            user=f"Validate {profile.name} against the supplied schema.",
            max_tokens=320,
            rows_in_context=min(80, profile.rows),
        )
        self.ledger.record(self.name, resp.model, resp.total_tokens)
        return report

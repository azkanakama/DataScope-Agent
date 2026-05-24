"""DataScope Agent · entry point.

Usage:
    python3 main.py
"""
from __future__ import annotations

from pathlib import Path

from config import SETTINGS
from orchestrator import Orchestrator


def main() -> None:
    repo_root = Path(__file__).parent
    orchestrator = Orchestrator(repo_root)
    print(f"Mock Mode: no real API key required (PUBLIC_DEMO_MODE={str(SETTINGS.public_demo_mode).lower()})")
    print()

    result = orchestrator.run()

    out = repo_root / "reports" / "generated_quality_report.md"
    lines = [
        f"# Generated Data Quality Report — {result.profile.name}",
        "",
        f"## Overall: {result.scorecard.overall}/100 ({result.scorecard.overall_grade})",
        "",
        result.scorecard.headline,
        "",
        "## Section scores",
        "",
    ]
    for s in result.scorecard.sections:
        lines.append(f"- **{s.label}** — {s.score}/100 ({s.grade}). {s.note}")
    lines.append("")
    lines.append("## Top insights")
    for ins in result.insights.insights:
        lines.append(f"- ({ins.confidence:.2f}) {ins.headline}")
    out.write_text("\n".join(lines) + "\n")

    ledger = orchestrator.ledger
    print()
    print("─" * 64)
    print("Estimated token usage (mock-mode heuristic)")
    print(f"  per-run total          : {ledger.total:,} tokens")
    print(f"  per-day (analytics team): {ledger.daily_estimate():,} tokens   ≈ 28 M / day")
    print(f"  per-month projection    : {ledger.monthly_estimate():,} tokens   ≈ 840 M / month")
    print("  by agent:")
    for name, n in sorted(ledger.by_agent.items(), key=lambda x: -x[1]):
        print(f"    · {name:<25} {n:>7,}")
    print()
    print(f"Report saved → {out.relative_to(repo_root)}")
    print("Safety: offline CSV only; no network calls; sample data is synthetic.")


if __name__ == "__main__":
    main()

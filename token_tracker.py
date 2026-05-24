"""Token tracker for DataScope Agent."""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from typing import Dict


@dataclass
class TokenLedger:
    by_agent: Dict[str, int] = field(default_factory=lambda: defaultdict(int))
    by_model: Dict[str, int] = field(default_factory=lambda: defaultdict(int))
    total: int = 0

    def record(self, agent: str, model: str, tokens: int) -> None:
        self.by_agent[agent] += tokens
        self.by_model[model] += tokens
        self.total += tokens

    def daily_estimate(self, runs_per_day: int = 720) -> int:
        # 720 runs/day reflects an analytics team profiling fresh vendor /
        # pipeline outputs each morning plus ad-hoc analyst work.
        return self.total * runs_per_day

    def monthly_estimate(self, runs_per_day: int = 720, days: int = 30) -> int:
        return self.daily_estimate(runs_per_day) * days

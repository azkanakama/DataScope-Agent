"""LLM provider for DataScope Agent.

Tabular data passes through the agents as schema + statistics + samples
rather than as raw rows. This keeps the per-call envelope tight and lets
MiMo focus on reasoning over distributions, not over millions of rows.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from config import SETTINGS


@dataclass
class LLMResponse:
    text: str
    prompt_tokens: int
    completion_tokens: int
    model: str

    @property
    def total_tokens(self) -> int:
        return self.prompt_tokens + self.completion_tokens


class LLMProvider:
    def __init__(self) -> None:
        self.mode = "mock" if not SETTINGS.has_real_key else "live"

    def complete(
        self,
        *,
        system: str,
        user: str,
        model: Optional[str] = None,
        max_tokens: int = 1024,
        rows_in_context: int = 0,
    ) -> LLMResponse:
        chosen = model or SETTINGS.model
        if self.mode == "mock":
            # Production datasets stream summaries (50-200 rows + per-column
            # statistics) into context. We multiply by a "production scale"
            # so the projected per-month numbers match analytics-team load.
            production_scale = 2
            base_prompt = len(system) // 4 + len(user) // 4
            row_tokens = (rows_in_context * 18) * production_scale
            summary_padding = 1800 * production_scale
            prompt = max(64, base_prompt + row_tokens + summary_padding)
            completion = min(max_tokens, max(360, len(user) // 6 + 320))
            return LLMResponse(
                text="[mock-response]",
                prompt_tokens=prompt,
                completion_tokens=completion,
                model=chosen,
            )
        raise RuntimeError(
            "Live MiMo dispatch is not bundled in the public demo build."
        )

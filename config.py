"""Configuration loader for DataScope Agent."""
from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    api_key: str
    base_url: str
    model: str
    pro_model: str
    daily_budget: int
    public_demo_mode: bool

    @property
    def has_real_key(self) -> bool:
        return bool(self.api_key) and not self.public_demo_mode


def load_settings() -> Settings:
    return Settings(
        api_key=os.getenv("MIMO_API_KEY", "").strip(),
        base_url=os.getenv("MIMO_BASE_URL", "").strip(),
        model=os.getenv("MIMO_MODEL", "mimo-v2.5"),
        pro_model=os.getenv("MIMO_PRO_MODEL", "mimo-v2.5-pro"),
        daily_budget=int(os.getenv("TOKEN_DAILY_BUDGET", "28000000")),
        public_demo_mode=os.getenv("PUBLIC_DEMO_MODE", "true").lower() == "true",
    )


SETTINGS = load_settings()

"""Application configuration loaded from environment variables (.env)."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    """Immutable runtime settings for the Vendor Due Diligence MCP server."""

    sec_user_agent: str
    wiki_user_agent: str
    vendor_db_path: Path
    upstream_timeout_s: float
    sec_max_req_per_sec: int


def load_settings() -> Settings:
    """Load and validate environment settings, failing fast on bad config."""
    load_dotenv()  # Reads .env into os.environ if present

    sec_ua = os.getenv("SEC_USER_AGENT", "").strip()
    if not sec_ua or "@" not in sec_ua or "your-email@example.com" in sec_ua:
        raise RuntimeError(
            "SEC_USER_AGENT must be set in .env with an app name and real email "
            "(e.g., 'VendorDiligenceMCP/1.0 alice@domain.com'). "
            "SEC EDGAR rejects anonymous requests with HTTP 403."
        )

    wiki_ua = os.getenv(
        "WIKI_USER_AGENT",
        "VendorDiligenceMCP/1.0 (local-dev)",
    ).strip()

    db_path = Path(os.getenv("VENDOR_DB_PATH", "vendor_contracts.db"))
    timeout_s = float(os.getenv("UPSTREAM_TIMEOUT_S", "4.0"))
    sec_rps = int(os.getenv("SEC_MAX_REQ_PER_SEC", "8"))

    if not (1 <= sec_rps <= 10):
        raise RuntimeError("SEC_MAX_REQ_PER_SEC must be between 1 and 10 (SEC hard ceiling is 10 req/s).")

    return Settings(
        sec_user_agent=sec_ua,
        wiki_user_agent=wiki_ua,
        vendor_db_path=db_path,
        upstream_timeout_s=timeout_s,
        sec_max_req_per_sec=sec_rps,
    )
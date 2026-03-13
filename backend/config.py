import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent


class Config:
    """Application configuration loaded from environment variables."""

    # Paynow integration
    PAYNOW_API_KEY: str = os.getenv("PAYNOW_API_KEY", "")
    PAYNOW_API_URL: str = os.getenv("PAYNOW_API_URL", "https://api.paynow.co.zw/v1")

    # Matching thresholds
    FUZZY_MATCH_THRESHOLD: int = int(os.getenv("FUZZY_MATCH_THRESHOLD", "85"))
    AMOUNT_TOLERANCE: float = float(os.getenv("AMOUNT_TOLERANCE", "0.50"))

    # Recovery settings
    RETRY_MAX_ATTEMPTS: int = int(os.getenv("RETRY_MAX_ATTEMPTS", "3"))

    # Supported payment rails
    PAYMENT_RAILS: list[str] = ["ecocash", "innbucks", "card"]

    # Report output
    REPORT_OUTPUT_DIR: str = os.getenv(
        "REPORT_OUTPUT_DIR", str(BASE_DIR / "data" / "reports")
    )

    # Claude / Anthropic
    ANTHROPIC_API_KEY: str = os.getenv("ANTHROPIC_API_KEY", "")

    # Flask
    SECRET_KEY: str = os.getenv("SECRET_KEY", "dev-secret-change-in-production")
    DEBUG: bool = os.getenv("FLASK_DEBUG", "false").lower() == "true"

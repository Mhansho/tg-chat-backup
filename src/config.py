"""Load and validate environment configuration (Business-bot path)."""
import os
from dataclasses import dataclass


@dataclass
class Config:
    bot_token: str
    archive_group: int
    owner_id: int = 0
    poll_timeout: int = 50


def load_config(env_path: str = ".env") -> Config:
    try:
        from dotenv import load_dotenv

        load_dotenv(env_path)
    except ImportError:
        pass

    token = os.getenv("BOT_TOKEN", "").strip()
    archive = os.getenv("ARCHIVE_GROUP", "").strip()
    owner = os.getenv("OWNER_ID", "0").strip()
    timeout = os.getenv("POLL_TIMEOUT", "50").strip()

    errors = []
    if not token or ":" not in token:
        errors.append("BOT_TOKEN is required (from @BotFather)")
    if not archive.lstrip("-").isdigit():
        errors.append("ARCHIVE_GROUP must be numeric (e.g. -100123...)")
    if errors:
        raise ValueError("Invalid config: " + "; ".join(errors))

    return Config(
        bot_token=token,
        archive_group=int(archive),
        owner_id=int(owner) if owner.lstrip("-").isdigit() else 0,
        poll_timeout=int(timeout) if timeout.isdigit() else 50,
    )

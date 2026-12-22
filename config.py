import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

ROOT = Path(__file__).parent


@dataclass(frozen=True)
class Settings:
    api_key: str = field(default_factory=lambda: os.getenv("GEMINI_API_KEY", ""), repr=False)
    app_password: str = field(default_factory=lambda: os.getenv("APP_PASSWORD", ""), repr=False)
    chat_model: str = field(default_factory=lambda: os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite"))
    embed_model: str = field(default_factory=lambda: os.getenv("GEMINI_EMBED_MODEL", "gemini-embedding-001"))
    base_url: str = "https://generativelanguage.googleapis.com/v1beta/openai/"
    docs_dir: Path = ROOT / "docs"
    top_k: int = 4

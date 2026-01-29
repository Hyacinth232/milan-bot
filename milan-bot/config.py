"""Application configuration using Pydantic Settings"""
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Self

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings with validation and type safety."""
    
    bot_token: str = Field(...)
    
    server_id: int = Field(...)
    channels_to_rotate: list[str] = Field(..., description="List of channel 'names' to rotate through")
    channel_names_to_ids: dict[str, int] = Field(..., description="Mapping of channel names to IDs")
    
    start_date: datetime = Field(
        default_factory=lambda: datetime(2026, 1, 1, tzinfo=timezone.utc),
        description="Start date for rotation calculation"
    )
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )
    
    @classmethod
    def load(cls, json_path: str | Path = "setup.json") -> Self:
        """Load settings from environment variables and JSON file.
        
        Environment variables take precedence over JSON file values.
        """
        json_path = Path(json_path)
        if not json_path.exists():
            raise FileNotFoundError("Configuration file not found: {}".format(json_path))
        
        with open(json_path) as f:
            json_data = json.load(f)
        
        json_data_lower = {k.lower(): v for k, v in json_data.items()}
        
        return cls(**json_data_lower)
    
    @model_validator(mode="after")
    def validate_channel_ids_match(self) -> Self:
        """Ensure all channels_to_rotate have corresponding IDs."""
        missing_channels = set(self.channels_to_rotate) - set(
            self.channel_names_to_ids.keys()
        )
        if missing_channels:
            raise ValueError(
                "Missing channel IDs for: {}".format(', '.join(sorted(missing_channels)))
            )
        return self

settings = Settings.load()


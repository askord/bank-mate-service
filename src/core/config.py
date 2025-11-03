from functools import lru_cache
from typing import Dict, Optional

from pydantic import Field
from pydantic_settings import BaseSettings

class AppSettings(BaseSettings):
    REQUESTING_BANK: str = Field("team079")

    VBANK_BASE_URL: str
    VBANK_CLIENT_ID: str
    VBANK_CLIENT_SECRET: str

    ABANK_BASE_URL: str
    ABANK_CLIENT_ID: str
    ABANK_CLIENT_SECRET: str

    SBANK_BASE_URL: str
    SBANK_CLIENT_ID: str
    SBANK_CLIENT_SECRET: str

    class Config:
        env_file = ".env"
        case_sensitive = True

@lru_cache
def get_settings() -> AppSettings:
    return AppSettings()

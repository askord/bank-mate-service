from functools import lru_cache
from pydantic import BaseSettings

class AppSettings(BaseSettings):
    OUR_BANK_CODE: str = "agg"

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
from src.core.config import get_settings

def get_registry():
    settings = get_settings()

    return {
        "vbank": {
            "base_url": settings.VBANK_BASE_URL,
            "client_id": settings.VBANK_CLIENT_ID,
            "client_secret": settings.VBANK_CLIENT_SECRET,
        },
        "abank": {
            "base_url": settings.ABANK_BASE_URL,
            "client_id": settings.ABANK_CLIENT_ID,
            "client_secret": settings.ABANK_CLIENT_SECRET,
        },
        "sbank": {
            "base_url": settings.SBANK_BASE_URL,
            "client_id": settings.SBANK_CLIENT_ID,
            "client_secret": settings.SBANK_CLIENT_SECRET,
        },
    }

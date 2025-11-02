from src.core.config import get_settings

def get_registry() -> dict:
    s = get_settings()
    return {
        "our_bank_code": s.OUR_BANK_CODE,
        "banks": {
            "vbank": {
                "base_url": s.VBANK_BASE_URL,
                "client_id": s.VBANK_CLIENT_ID,
                "client_secret": s.VBANK_CLIENT_SECRET,
            },
            "abank": {
                "base_url": s.ABANK_BASE_URL,
                "client_id": s.ABANK_CLIENT_ID,
                "client_secret": s.ABANK_CLIENT_SECRET,
            },
            "sbank": {
                "base_url": s.SBANK_BASE_URL,
                "client_id": s.SBANK_CLIENT_ID,
                "client_secret": s.SBANK_CLIENT_SECRET,
            },
        },
    }
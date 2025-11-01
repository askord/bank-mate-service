from typing import Dict
from .interface import LinkContext

def build_auth_headers(token: str) -> Dict[str, str]:
    return {
        "Accept": "application/json",
        "Authorization": f"Bearer {token}",
    }


def build_interbank_headers(token: str, link: LinkContext) -> Dict[str, str]:
    head = build_auth_headers(token)
    head["X-Requesting-Bank"] = link.requesting_bank
    if link.consent_id:
        head["X-Consent-Id"] = link.consent_id
    return head
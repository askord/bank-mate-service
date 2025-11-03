class ConsentRequired(Exception):
    """Для операции требуется согласие или оно не Authorized/approved."""

class BankTemporarilyUnavailable(Exception):
    """Банк недоступен (429/5xx)."""
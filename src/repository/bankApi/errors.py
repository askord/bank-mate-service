class BankApiError(Exception):... #400
class BankApiBadRequest(BankApiError):... #400
class BankApiUnauthorized(BankApiError):... #401
class BankApiConsentMissing(BankApiError):... #403
class BankApiNotFound(BankApiError):... #404
class BankApiRateLimited(BankApiError):
    def __init__(self, retry_after: float | None = None, message: str = "Rate limited"):
        super().__init__(message)
        self.retry_after = retry_after
class BankApiUnavailable(BankApiError):... #500
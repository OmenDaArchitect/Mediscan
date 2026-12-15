"""Domain-level errors. Services raise these; `core/errors.py` turns them into
friendly JSON responses so route handlers stay simple."""


class MediscanError(Exception):
    """Base class for expected, user-explainable errors."""

    status_code = 400
    code = "MEDISCAN_ERROR"

    def __init__(self, message: str, field: str | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.field = field


class InputValidationError(MediscanError):
    code = "INVALID_INPUT"


class NotFoundError(MediscanError):
    status_code = 404
    code = "NOT_FOUND"


class PayloadTooLargeError(MediscanError):
    status_code = 413
    code = "PAYLOAD_TOO_LARGE"


class UnsupportedMediaError(MediscanError):
    status_code = 415
    code = "UNSUPPORTED_MEDIA_TYPE"


class InvalidSmilesError(InputValidationError):
    code = "INVALID_SMILES"


class RateLimitedError(MediscanError):
    status_code = 429
    code = "RATE_LIMITED"

    def __init__(self, message: str, retry_after_seconds: int) -> None:
        super().__init__(message)
        self.retry_after_seconds = retry_after_seconds


class ServiceUnavailableError(MediscanError):
    status_code = 503
    code = "NOT_READY"

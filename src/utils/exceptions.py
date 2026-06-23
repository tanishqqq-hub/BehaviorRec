"""
Application-specific exception hierarchy.
"""


class ADRCMError(Exception):
    """Base exception for the recommendation platform."""


class ConfigurationError(ADRCMError):
    """Raised when configuration is invalid or missing."""


class LoggingSetupError(ADRCMError):
    """Raised when logging cannot be initialized."""


class DatasetGateError(ADRCMError):
    """Raised when dataset prerequisites are not met."""


class DatasetNotConfirmedError(DatasetGateError):
    """Raised when manual dataset confirmation has not been provided."""


class DatasetFileMissingError(DatasetGateError):
    """Raised when a required raw dataset file is missing."""


class DataValidationError(ADRCMError):
    """Raised when data fails validation rules."""


class PipelineError(ADRCMError):
    """Raised when a pipeline stage fails."""


class ModelNotLoadedError(ADRCMError):
    """Raised when a required model artifact is unavailable."""


class RetrievalError(ADRCMError):
    """Raised when candidate retrieval fails."""


class RankingError(ADRCMError):
    """Raised when ranking inference fails."""

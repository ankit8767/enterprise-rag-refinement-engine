"""Error types raised by the refinement engine."""


class RefineryError(Exception):
    """Base class for every error this package raises on purpose."""


class ConfigError(RefineryError):
    """Settings are missing, unreadable or fail validation."""


class IngestError(RefineryError):
    """Documents could not be loaded or split into chunks."""

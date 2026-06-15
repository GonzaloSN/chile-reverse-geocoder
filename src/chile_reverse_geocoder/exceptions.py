class InvalidCoordinatesError(ValueError):
    """Raised when lat/lon values are outside valid geographic ranges or are not finite numbers."""


class InvalidLevelError(ValueError):
    """Raised when the 'level' argument is not one of: None, 'region', 'province', 'commune'."""

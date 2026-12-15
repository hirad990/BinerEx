"""web frontend accessibility feature module."""
from BinerEx._feature import tools as _tools
_TOOL = _tools("web/frontend", "accessibility")
NAME = "accessibility"
CATEGORY = "web/frontend"
def describe():
    return _TOOL.describe()
def normalize(value):
    return _TOOL.normalize(value)
def validate(value):
    return _TOOL.validate(value)
def build(value=None, **options):
    return _TOOL.build(value, **options)
__all__ = ["NAME", "CATEGORY", "describe", "normalize", "validate", "build"]

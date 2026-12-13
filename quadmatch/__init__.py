"""quadmatch: Quadratic-match (average / sum) temporal disaggregation, as in EViews."""
from .core import quadratic_match, disaggregate

__all__ = ["quadratic_match", "disaggregate"]
__version__ = "0.2.1"

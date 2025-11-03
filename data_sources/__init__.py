"""data_sources package exports and registry helper.

Expose a small registry allowing discovery of available source mappers.
"""

from . import registry  # registry created in this feature

__all__ = ["registry"]

# Package initializer for the bot's core public API.
#
# This file re-exports the most important configuration objects,
# constants, and logging utilities, allowing other modules to import them
# cleanly from `bot` instead of referencing deep internal paths.
#
# Example:
#     from bot import load_settings, log
#
# This keeps the import structure clean and stable, even if internal folders change.

from .settings import (
    load_settings
)

from .logger import setup_logging, log


# Define the public API surface.
# Only the names listed here will be imported when someone uses:
#     from bot import *
#
# This also serves as documentation for which components of the package are considered stable.
__all__ = [
    "load_settings",
    "setup_logging",
    "log",
]

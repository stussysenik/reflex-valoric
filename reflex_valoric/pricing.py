"""Pricing page — re-exported from ui.py where it's built from atoms."""

# The pricing page is defined in ui.py using the atomic design system.
# This import ensures `from reflex_valoric.pricing import pricing_page` still works.
from .ui import pricing_page

__all__ = ["pricing_page"]

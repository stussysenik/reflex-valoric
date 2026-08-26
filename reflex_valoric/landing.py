"""Landing page — re-exported from ui.py where it's built from atoms."""

# The landing page is defined in ui.py using the atomic design system.
# This import ensures `from reflex_valoric.landing import landing_page` still works.
from .ui import landing_page

__all__ = ["landing_page"]

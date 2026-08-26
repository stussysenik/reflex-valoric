"""UI component system — atomic design: atoms → molecules → organisms → templates → pages.

Access components from any level:
    from reflex_valoric.ui.atoms import atom_button, atom_badge, atom_text
    from reflex_valoric.ui.molecules import molecule_kernel_pill, molecule_stat
    from reflex_valoric.ui.organisms import organism_header, organism_kernel_selector
    from reflex_valoric.ui.templates import template_app_page
    from reflex_valoric.ui.pages import index, landing_page, pricing_page
"""

from .atoms import (
    atom_text,
    atom_badge,
    atom_button,
    atom_input,
    atom_text_area,
    atom_icon,
    atom_divider,
    atom_spacer,
    atom_logo,
    atom_container,
)
from .molecules import (
    molecule_stat,
    molecule_feature_card,
    molecule_kernel_pill,
    molecule_faq_item,
    molecule_pricing_card,
)
from .organisms import (
    organism_header,
    organism_hero,
    organism_kernel_selector,
    organism_input_panel,
    organism_output_panel,
    organism_compile_bar,
    organism_footer,
    organism_social_proof,
)
from .templates import (
    template_app_page,
    template_landing_page,
    template_pricing_page,
)
from .pages import (
    index,
    landing_page,
    pricing_page,
)

__all__ = [
    # Atoms
    "atom_text", "atom_badge", "atom_button", "atom_input",
    "atom_text_area", "atom_icon", "atom_divider", "atom_spacer",
    "atom_logo", "atom_container",
    # Molecules
    "molecule_stat", "molecule_feature_card", "molecule_kernel_pill",
    "molecule_faq_item", "molecule_pricing_card",
    # Organisms
    "organism_header", "organism_hero", "organism_kernel_selector",
    "organism_input_panel", "organism_output_panel",
    "organism_compile_bar", "organism_footer", "organism_social_proof",
    # Templates
    "template_app_page", "template_landing_page", "template_pricing_page",
    # Pages
    "index", "landing_page", "pricing_page",
]

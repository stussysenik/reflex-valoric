"""Templates — page-level layouts that compose organisms into full pages.

Templates define the skeleton: where the header goes, where the main content
sits, where the footer lives. They are organisms arranged in a page structure.

Pages (in page components) fill templates with real data.

Usage:
    from reflex_valoric.ui.templates import template_app_page, template_landing_page
"""

from __future__ import annotations

import reflex as rx

from .organisms import organism_header, organism_footer


# ─── App Page Template ────────────────────────────────────────────────────────

def template_app_page(
    header: rx.Component,
    hero: rx.Component,
    kernel_selector: rx.Component,
    input_panel: rx.Component,
    output_panel: rx.Component,
    compile_bar: rx.Component,
    class_name: str = "",
) -> rx.Component:
    """Standard app page: header → hero → kernels → I/O grid → compile bar."""
    return rx.box(
        header,
        rx.container(
            hero,
            kernel_selector,
            rx.grid(
                input_panel,
                output_panel,
                columns=rx.breakpoints(initial="1", lg="2"),
                gap="4",
                class_name="mt-4",
            ),
            rx.box(
                compile_bar,
                class_name="mt-6 flex items-center justify-center gap-4",
            ),
            class_name="pb-12",
            max_width="4xl",
        ),
        class_name=f"min-h-screen bg-white {class_name}",
    )


# ─── Landing Page Template ────────────────────────────────────────────────────

def template_landing_page(
    header: rx.Component,
    hero: rx.Component,
    social_proof: rx.Component,
    features: rx.Component,
    promo: rx.Component,
    faq: rx.Component,
    footer: rx.Component,
    class_name: str = "",
) -> rx.Component:
    """Marketing landing page: header → hero → proof → features → promo → FAQ → footer."""
    return rx.box(
        header,
        hero,
        social_proof,
        features,
        promo,
        faq,
        footer,
        class_name=f"min-h-screen bg-white {class_name}",
    )


# ─── Pricing Page Template ────────────────────────────────────────────────────

def template_pricing_page(
    header: rx.Component,
    heading: rx.Component,
    cards: rx.Component,
    footer: rx.Component,
    class_name: str = "",
) -> rx.Component:
    """Pricing page: header → heading → card grid → footer."""
    return rx.box(
        header,
        heading,
        cards,
        footer,
        class_name=f"min-h-screen bg-white {class_name}",
    )

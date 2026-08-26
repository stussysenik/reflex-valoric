"""Pages — full page compositions that wire state → organisms → templates.

Pages are the top level of the atomic design system. They compose templates
with real data from Reflex state. Each page maps to a route.

Pages:
    index()         → /app (product)
    landing_page()   → / (marketing)
    pricing_page()   → /pricing
"""

from __future__ import annotations

import reflex as rx

from .atoms import atom_badge, atom_button, atom_icon, atom_text
from .molecules import molecule_faq_item, molecule_feature_card, molecule_pricing_card
from .organisms import (
    organism_footer,
    organism_header,
    organism_hero,
    organism_kernel_selector,
    organism_input_panel,
    organism_output_panel,
    organism_compile_bar,
    organism_social_proof,
)
from .templates import template_app_page, template_landing_page, template_pricing_page
from ..state import ValoricState


# ═══════════════════════════════════════════════════════════════════════════════
# PRODUCT PAGE (/app) — dense, focused, tool-like
# ═══════════════════════════════════════════════════════════════════════════════

def distill_panel() -> rx.Component:
    """NL → schema distill panel (toggled from header)."""
    return rx.cond(
        ValoricState.show_distill,
        rx.box(
            # Distill header
            rx.hstack(
                rx.hstack(
                    rx.icon("sparkles", class_name="w-4 h-4 text-indigo-500"),
                    rx.text("Distill", class_name="text-sm font-semibold text-gray-900"),
                    spacing="2",
                    class_name="items-center",
                ),
                rx.spacer(),
                rx.button(
                    rx.icon("x", class_name="w-4 h-4"),
                    on_click=ValoricState.toggle_distill,
                    variant="ghost",
                    size="1",
                ),
                class_name="items-center mb-4",
            ),
            # Description
            rx.text(
                "Describe what you want in plain English. "
                "We'll distill it into a structured schema you can compile.",
                class_name="text-xs text-gray-500 mb-3",
            ),
            # NL input
            rx.text_area(
                value=ValoricState.distill_input,
                on_change=ValoricState.set_distill_input,
                placeholder="e.g. \"A blog with users, posts, and comments. Users have email and name. Posts belong to users and have title and body.\"",
                class_name="w-full min-h-[120px] rounded-lg border border-gray-200 bg-white "
                           "p-3 text-sm text-gray-800 resize-none "
                           "focus:outline-none focus:ring-2 focus:ring-indigo-200 "
                           "placeholder:text-gray-400",
            ),
            # Distill button
            rx.button(
                rx.cond(
                    ValoricState.is_distilling,
                    rx.hstack(
                        rx.icon("loader", class_name="w-3 h-3 animate-spin"),
                        rx.text("Distilling…"),
                        spacing="2",
                    ),
                    rx.hstack(
                        rx.icon("sparkles", class_name="w-3 h-3"),
                        rx.text("Distill"),
                        spacing="2",
                    ),
                ),
                on_click=ValoricState.run_distill,
                disabled=~ValoricState.distill_input.strip() | ValoricState.is_distilling,
                class_name="mt-3 px-4 py-2 bg-gray-900 text-white text-xs font-medium rounded-lg "
                           "hover:bg-gray-800 disabled:opacity-50 transition-colors w-full",
            ),
            # Error
            rx.cond(
                ValoricState.distill_error != "",
                rx.text(
                    ValoricState.distill_error,
                    class_name="mt-2 text-xs text-red-600",
                ),
            ),
            # Output
            rx.cond(
                ValoricState.distill_output != "",
                rx.box(
                    rx.hstack(
                        rx.text("Distilled Schema", class_name="text-xs font-medium text-gray-500 uppercase tracking-wider"),
                        rx.cond(
                            ValoricState.distill_schema_type != "",
                            atom_badge(ValoricState.distill_schema_type, variant="indigo"),
                            "",
                        ),
                        rx.spacer(),
                        rx.button(
                            "Use this schema →",
                            on_click=ValoricState.use_distilled_schema,
                            class_name="text-xs text-indigo-600 hover:underline",
                            variant="ghost",
                            size="1",
                        ),
                        class_name="items-center mt-4 mb-2",
                    ),
                    rx.code_block(
                        ValoricState.distill_output,
                        language="typescript",
                        class_name="text-xs",
                    ),
                    class_name="mt-2 rounded-lg border border-gray-200 bg-gray-50 p-4 font-mono text-xs overflow-auto",
                ),
            ),
            class_name="mb-6 p-4 rounded-xl border border-indigo-100 bg-indigo-50/30",
        ),
        "",
    )


def index(kernels: list[dict]) -> rx.Component:
    """Main PRODUCT page (/app) — the schema→code compiler tool.

    Dense, focused, tool-like. Every pixel earns its keep.
    The distill panel lets users go from NL → schema before compiling.
    """
    return template_app_page(
        # Header with distill toggle
        header=rx.box(
            organism_header(
                is_pro=ValoricState.is_pro,
                show_nav=True,
            ),
            # Distill toggle button row
            rx.box(
                rx.button(
                    rx.hstack(
                        rx.icon("sparkles", class_name="w-3.5 h-3.5"),
                        rx.text("Distill from text"),
                        spacing="2",
                    ),
                    on_click=ValoricState.toggle_distill,
                    class_name=rx.cond(
                        ValoricState.show_distill,
                        "px-3 py-1.5 text-xs font-medium rounded-md border border-indigo-200 bg-indigo-50 text-indigo-700",
                        "px-3 py-1.5 text-xs font-medium rounded-md border border-gray-200 text-gray-600 hover:border-indigo-200 hover:text-indigo-700",
                    ),
                ),
                class_name="px-6 pb-3",
            ),
        ),
        hero=organism_hero(
            is_pro=ValoricState.is_pro,
            builds_remaining=ValoricState.builds_remaining,
            can_compile=ValoricState.can_compile,
        ),
        kernel_selector=rx.box(
            distill_panel(),
            organism_kernel_selector(
                kernels=kernels,
                selected_kernel_id=ValoricState.selected_kernel_id,
                current_description=ValoricState.current_kernel["description"],
                on_select=lambda kid: ValoricState.select_kernel(kid),
            ),
        ),
        input_panel=organism_input_panel(
            value=ValoricState.input_text,
            on_change=ValoricState.set_input_text,
            placeholder=ValoricState.current_kernel.get("inputHint", "Paste your schema here..."),
            on_reset=ValoricState.reset_example,
        ),
        output_panel=organism_output_panel(
            output_text=ValoricState.output_text,
            error_text=ValoricState.error_text,
            is_compiling=ValoricState.is_compiling,
            has_output=ValoricState.output_text != "",
            on_download=ValoricState.download_output(),
        ),
        compile_bar=organism_compile_bar(
            can_compile=ValoricState.can_compile,
            is_compiling=ValoricState.is_compiling,
            has_input=ValoricState.has_input,
            on_compile=ValoricState.compile_now,
            on_upgrade=ValoricState.upgrade_pro(),
        ),
    )


# ═══════════════════════════════════════════════════════════════════════════════
# LANDING PAGE (/) — spacious, aspirational, conversion-optimized
# ═══════════════════════════════════════════════════════════════════════════════

def landing_hero() -> rx.Component:
    """Marketing hero — big, aspirational, focused on the transformation."""
    return rx.box(
        rx.box(
            atom_badge("Open Source", variant="indigo", class_name="mb-4"),
            rx.text(
                "Paste your schema.",
                class_name="text-5xl font-black text-gray-900 tracking-tight",
            ),
            rx.text(
                "Get a full-stack app.",
                class_name="text-5xl font-black text-indigo-600 tracking-tight",
            ),
            rx.text(
                "Valoric turns SQL DDL, Prisma schemas, OpenAPI specs, and GraphQL schemas "
                "into production-ready TypeScript, Rust, Go, Python, and React code. "
                "Not snippets. Complete, runnable applications.",
                class_name="mt-4 text-lg text-gray-500 max-w-2xl mx-auto",
            ),
            rx.hstack(
                atom_button(
                    "Start generating — it's free",
                    on_click=rx.redirect("/app"),
                    variant="primary",
                    size="lg",
                ),
                rx.link(
                    "See pricing",
                    href="/pricing",
                    class_name="px-6 py-3 text-gray-600 font-medium hover:text-gray-900",
                ),
                class_name="mt-8 justify-center",
            ),
            class_name="text-center pt-20 pb-12",
        ),
        # Distill demo teaser
        rx.box(
            rx.box(
                rx.hstack(
                    rx.icon("sparkles", class_name="w-4 h-4 text-indigo-500"),
                    rx.text("New: Distill from plain text", class_name="text-sm font-semibold text-gray-900"),
                    spacing="2",
                    class_name="items-center justify-center mb-3",
                ),
                rx.text(
                    "Describe what you want in English. Our AI distills it into a structured schema "
                    "that feeds directly into the compiler. From idea to code in seconds.",
                    class_name="text-sm text-gray-500 max-w-lg mx-auto text-center mb-4",
                ),
                rx.box(
                    rx.box(
                        rx.text(
                            "\"A blog with users, posts, and comments. Users have email and name. "
                            "Posts belong to users.\"",
                            class_name="text-xs font-mono text-gray-600 italic",
                        ),
                        class_name="p-3 rounded-lg bg-gray-50 border border-gray-200 mb-3",
                    ),
                    rx.hstack(
                        rx.icon("arrow-down", class_name="w-4 h-4 text-gray-400"),
                        class_name="justify-center mb-3",
                    ),
                    rx.box(
                        rx.code_block(
                            "CREATE TABLE users (\n"
                            "  id SERIAL PRIMARY KEY,\n"
                            "  email VARCHAR(255) NOT NULL,\n"
                            "  name TEXT NOT NULL\n"
                            ");\n\n"
                            "CREATE TABLE posts (\n"
                            "  id SERIAL PRIMARY KEY,\n"
                            "  title VARCHAR(500) NOT NULL,\n"
                            "  body TEXT,\n"
                            "  user_id INTEGER NOT NULL\n"
                            ");",
                            language="sql",
                            class_name="text-xs",
                        ),
                        class_name="rounded-lg border border-gray-200 overflow-hidden",
                    ),
                    class_name="max-w-md mx-auto",
                ),
            ),
            class_name="max-w-2xl mx-auto px-6 pb-16",
        ),
        class_name="",
    )


def landing_features() -> rx.Component:
    """Feature grid for landing page."""
    return rx.box(
        rx.text(
            "Why Valoric?",
            class_name="text-2xl font-bold text-gray-900 text-center",
        ),
        rx.grid(
            molecule_feature_card(
                "Deterministic",
                "Same schema + same kernel = same output. Every time. No surprises.",
                icon="🎯",
            ),
            molecule_feature_card(
                "Full-stack, not snippets",
                "Generate complete Next.js components, FastAPI routers, and Reflex apps. Not just types.",
                icon="🏗️",
            ),
            molecule_feature_card(
                "12+ kernels",
                "SQL→TS, Prisma→Zod, OpenAPI→Client, GraphQL→Hooks, Component Spec→React, and more.",
                icon="⚡",
            ),
            columns=rx.breakpoints(initial="1", md="3"),
            gap="4",
            class_name="mt-8",
        ),
        class_name="max-w-4xl mx-auto px-6 pb-16",
    )


def ux_audit_promo() -> rx.Component:
    """Promo section for the UX Audit tool."""
    return rx.box(
        rx.box(
            atom_badge("New", variant="emerald", class_name="mb-3"),
            rx.text(
                "UX Audit Checklist",
                class_name="text-3xl font-bold text-gray-900 mt-3",
            ),
            rx.text(
                "Score your product against 50+ UX laws, design system checks, frontend engineering practices, "
                "accessibility requirements, and interaction patterns. Interactive checklist with severity-weighted scoring.",
                class_name="mt-3 text-gray-500 max-w-xl mx-auto",
            ),
            atom_button(
                "Open UX Audit →",
                on_click=rx.redirect("/ux-audit"),
                variant="dark",
                size="lg",
                class_name="mt-6",
            ),
            class_name="text-center",
        ),
        class_name="max-w-4xl mx-auto px-6 py-16 border-t border-gray-100",
    )


def landing_faq() -> rx.Component:
    """FAQ section."""
    return rx.box(
        rx.text("FAQ", class_name="text-2xl font-bold text-gray-900 text-center"),
        rx.box(
            molecule_faq_item(
                "Is it really free?",
                "Yes. Free users get 3 builds. Pro users get unlimited builds and access to all kernels.",
            ),
            molecule_faq_item(
                "What can I generate?",
                "TypeScript interfaces, Zod schemas, Rust structs, Go structs, Python dataclasses, "
                "React components, React hooks, API clients, Next.js apps, Reflex apps, and FastAPI routers.",
            ),
            molecule_faq_item(
                "Where does compilation happen?",
                "In your browser. No server, no upload, no telemetry. Your schema never leaves your machine.",
            ),
            molecule_faq_item(
                "Can I use the output commercially?",
                "Yes. All generated code is yours. No restrictions.",
            ),
            molecule_faq_item(
                "What is Distill?",
                "Distill uses AI (via Cerebras) to convert your plain-English description into a structured "
                "schema that feeds directly into the compiler. From idea to code in one step.",
            ),
            class_name="mt-8 max-w-2xl mx-auto px-6",
        ),
        class_name="pb-16",
    )


def landing_page() -> rx.Component:
    """Marketing LANDING PAGE (/) — spacious, aspirational, conversion-focused.

    Visually distinct from /app: more whitespace, bigger type, marketing copy,
    social proof, feature cards, and CTAs.
    """
    return template_landing_page(
        header=organism_header(
            is_pro=ValoricState.is_pro,
            show_nav=True,
        ),
        hero=landing_hero(),
        social_proof=organism_social_proof(
            stats=[
                {"value": "12+", "label": "Kernels"},
                {"value": "7", "label": "Output formats"},
                {"value": "0", "label": "Config files"},
            ],
        ),
        features=landing_features(),
        promo=ux_audit_promo(),
        faq=landing_faq(),
        footer=organism_footer(),
    )


# ═══════════════════════════════════════════════════════════════════════════════
# PRICING PAGE (/pricing)
# ═══════════════════════════════════════════════════════════════════════════════

def pricing_page() -> rx.Component:
    """Pricing page — simple tiers."""
    return template_pricing_page(
        header=organism_header(
            is_pro=ValoricState.is_pro,
            show_nav=True,
        ),
        heading=rx.box(
            rx.text(
                "Pricing",
                class_name="text-4xl font-black text-gray-900 text-center pt-16",
            ),
            rx.text(
                "Simple, transparent pricing. No hidden fees.",
                class_name="text-gray-500 text-center mt-2",
            ),
        ),
        cards=rx.grid(
            molecule_pricing_card(
                "Free",
                "$0",
                "forever",
                "Try Valoric with no commitment.",
                [
                    "3 builds",
                    "3 free kernels",
                    "TypeScript output",
                    "Client-side compilation",
                ],
                "Start free",
                rx.redirect("/app"),
            ),
            molecule_pricing_card(
                "Pro",
                "$29",
                "/month",
                "For developers who ship fast.",
                [
                    "Unlimited builds",
                    "All 15+ kernels",
                    "Full-stack app outputs",
                    "All output languages",
                    "Download generated code",
                    "Priority support",
                ],
                "Upgrade to Pro",
                ValoricState.upgrade_pro(),
                highlighted=True,
            ),
            molecule_pricing_card(
                "Enterprise",
                "Custom",
                "",
                "For teams that need more.",
                [
                    "Everything in Pro",
                    "Custom kernels",
                    "Team workspaces",
                    "SSO + audit logs",
                    "SLA guarantee",
                    "Dedicated support",
                ],
                "Contact us",
                rx.redirect("/app"),
            ),
            columns=rx.breakpoints(initial="1", md="3"),
            gap="6",
            class_name="max-w-5xl mx-auto px-6 mt-12",
        ),
        footer=organism_footer(class_name="mt-16"),
    )

"""Organisms — complex UI sections composed of molecules + atoms.

Organisms are the distinctive sections of a page. They combine multiple
molecules and atoms into a functional block. Think: header bar, hero section,
kernel selector, input/output panels, compile bar.

Usage:
    from reflex_valoric.ui.organisms import organism_header, organism_hero
"""

from __future__ import annotations

import reflex as rx

from .atoms import (
    atom_text, atom_badge, atom_button, atom_input,
    atom_text_area, atom_icon, atom_logo, atom_divider, atom_spacer,
)
from .molecules import molecule_kernel_pill


# ─── Header ───────────────────────────────────────────────────────────────────

def organism_header(
    is_pro: bool = False,
    class_name: str = "",
    logo_href: str = "/",
    show_nav: bool = True,
) -> rx.Component:
    """Top navigation bar with logo, optional nav links, and pro badge."""
    return rx.hstack(
        atom_logo(href=logo_href),
        rx.cond(
            show_nav,
            rx.hstack(
                rx.link("UX Audit", href="/ux-audit", class_name="text-sm text-gray-600 hover:text-gray-900"),
                rx.link("App", href="/app", class_name="text-sm text-gray-600 hover:text-gray-900"),
                rx.link("Pricing", href="/pricing", class_name="text-sm text-gray-600 hover:text-gray-900"),
                spacing="4",
            ),
            "",
        ),
        rx.spacer(),
        rx.cond(
            is_pro,
            atom_badge("Pro", variant="jade"),
            rx.link(
                "Upgrade to Pro →",
                href="/pricing",
                class_name="text-xs font-medium text-indigo-600 hover:underline",
            ),
        ),
        class_name=f"border-b border-gray-200 px-6 py-4 items-center {class_name}",
        width="100%",
    )


# ─── Hero (App) ───────────────────────────────────────────────────────────────

def organism_hero(
    is_pro: bool = False,
    builds_remaining: int = 0,
    can_compile: bool = True,
    class_name: str = "",
) -> rx.Component:
    """App hero text — dynamic based on Pro/free status."""
    return rx.box(
        rx.cond(
            is_pro,
            rx.text(
                "All kernels unlocked",
                class_name="text-3xl font-bold text-gray-900 tracking-tight",
            ),
            rx.text(
                "SQL → TypeScript in seconds",
                class_name="text-3xl font-bold text-gray-900 tracking-tight",
            ),
        ),
        rx.cond(
            is_pro,
            rx.text(
                "Unlimited builds, all kernels, ZIP export.",
                class_name="mt-2 text-gray-500",
            ),
            rx.text(
                "Paste your schema. Get typed code. Free builds: ",
                rx.cond(can_compile, builds_remaining, "0"),
                " left.",
                class_name="mt-2 text-gray-500",
            ),
        ),
        class_name=f"text-center pt-12 pb-6 {class_name}",
    )


# ─── Kernel Selector ──────────────────────────────────────────────────────────

def organism_kernel_selector(
    kernels: list[dict],
    selected_kernel_id: str,
    current_description: str,
    on_select=None,
    class_name: str = "",
) -> rx.Component:
    """Kernel selection panel: grid of pills + description."""
    return rx.box(
        rx.hstack(
            *[molecule_kernel_pill(
                k,
                is_selected=(selected_kernel_id == k["id"]),
                on_click=on_select(k["id"]) if on_select else None,
                # Pro badge reflects the KERNEL's pricing tier, not user status
                is_pro=(k.get("pricing", {}).get("kind") == "paid"),
            ) for k in kernels],
            wrap="wrap",
            spacing="2",
            class_name="mb-2",
        ),
        rx.text(
            current_description,
            class_name="text-xs text-gray-400 mt-1",
        ),
        class_name=f"mb-4 {class_name}",
    )


# ─── Input Panel ──────────────────────────────────────────────────────────────

def organism_input_panel(
    value: str = "",
    on_change=None,
    placeholder: str = "Paste your schema here...",
    on_reset=None,
    class_name: str = "",
) -> rx.Component:
    """Left panel: labeled text area with reset button."""
    return rx.box(
        rx.hstack(
            rx.text("Input", class_name="text-xs font-medium text-gray-500 uppercase tracking-wider"),
            rx.spacer(),
            rx.button(
                "Reset example",
                on_click=on_reset,
                class_name="text-xs text-gray-400 hover:text-gray-600",
                size="1",
                variant="ghost",
            ),
            class_name="flex items-center justify-between mb-2",
        ),
        atom_text_area(
            value=value,
            on_change=on_change,
            placeholder=placeholder,
            min_h="300px",
        ),
        class_name=f"flex flex-col {class_name}",
    )


# ─── Output Panel ─────────────────────────────────────────────────────────────

def organism_output_panel(
    output_text: str = "",
    error_text: str = "",
    is_compiling: bool = False,
    has_output: bool = False,
    on_download=None,
    class_name: str = "",
) -> rx.Component:
    """Right panel: generated code with download button."""
    return rx.box(
        rx.hstack(
            rx.text("Output", class_name="text-xs font-medium text-gray-500 uppercase tracking-wider"),
            rx.spacer(),
            rx.cond(
                has_output,
                rx.button(
                    "Download",
                    on_click=on_download,
                    class_name="text-xs text-indigo-600 hover:underline",
                    size="1",
                    variant="ghost",
                ),
                "",
            ),
            class_name="flex items-center justify-between mb-2",
        ),
        rx.box(
            rx.cond(
                is_compiling,
                rx.text("Compiling…", class_name="text-gray-400"),
                rx.cond(
                    error_text != "",
                    rx.text(error_text, class_name="text-red-600"),
                    rx.cond(
                        output_text != "",
                        rx.code_block(
                            output_text,
                            language="typescript",
                            class_name="text-xs",
                        ),
                        rx.text(
                            "Generated code will appear here",
                            class_name="text-gray-400",
                        ),
                    ),
                ),
            ),
            class_name="w-full min-h-[300px] rounded-lg border border-gray-200 bg-gray-50 "
                       "p-4 font-mono text-xs overflow-auto",
        ),
        class_name=f"flex flex-col {class_name}",
    )


# ─── Compile Bar ──────────────────────────────────────────────────────────────

def organism_compile_bar(
    can_compile: bool = True,
    is_compiling: bool = False,
    has_input: bool = False,
    on_compile=None,
    on_upgrade=None,
    class_name: str = "",
) -> rx.Component:
    """Compile CTA bar — button or upgrade prompt."""
    return rx.cond(
        can_compile,
        rx.button(
            rx.cond(is_compiling, "Compiling…", "Generate"),
            on_click=on_compile,
            disabled=~has_input | is_compiling,
            class_name="px-6 py-2.5 bg-indigo-600 text-white text-sm font-medium rounded-lg "
                       "hover:bg-indigo-700 disabled:opacity-50 disabled:cursor-not-allowed "
                       "transition-colors",
        ),
        rx.button(
            "Upgrade to Pro — $29/mo",
            on_click=on_upgrade,
            class_name="px-6 py-2.5 bg-amber-500 text-white text-sm font-medium rounded-lg "
                       "hover:bg-amber-600 transition-colors",
        ),
    )


# ─── Footer ───────────────────────────────────────────────────────────────────

def organism_footer(
    class_name: str = "",
) -> rx.Component:
    """Simple centered footer."""
    return rx.box(
        rx.text(
            "© 2026 Valoric · Built with Reflex",
            class_name="text-xs text-gray-400 text-center",
        ),
        class_name=f"py-8 border-t border-gray-100 {class_name}",
    )


# ─── Social Proof ─────────────────────────────────────────────────────────────

def organism_social_proof(
    stats: list[dict],  # [{"value": "12+", "label": "Kernels"}, ...]
    class_name: str = "",
) -> rx.Component:
    """Horizontal row of statistics."""
    return rx.hstack(
        *[rx.box(
            rx.text(s["value"], class_name="text-2xl font-bold text-gray-900"),
            rx.text(s["label"], class_name="text-sm text-gray-500"),
            class_name="text-center",
        ) for s in stats],
        spacing="8",
        class_name=f"justify-center py-12 border-y border-gray-100 {class_name}",
    )

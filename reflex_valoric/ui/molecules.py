"""Molecules — small groups of atoms that form a distinct UI unit.

Molecules combine 2-4 atoms into something reusable with a single purpose.
Think: a stat card (number + label), a feature card (title + description),
a kernel pill (name + badge).

Usage:
    from reflex_valoric.ui.molecules import molecule_stat, molecule_feature_card
"""

from __future__ import annotations

import reflex as rx

from .atoms import atom_text, atom_badge, atom_button, atom_divider


# ─── Stat ─────────────────────────────────────────────────────────────────────

def molecule_stat(value: str, label: str, class_name: str = "") -> rx.Component:
    """A single statistic: big number + small label."""
    return rx.box(
        rx.text(value, class_name="text-2xl font-bold text-gray-900"),
        rx.text(label, class_name="text-sm text-gray-500"),
        class_name=f"text-center {class_name}",
    )


# ─── Feature Card ─────────────────────────────────────────────────────────────

def molecule_feature_card(
    title: str,
    description: str,
    icon: str = "",
    class_name: str = "",
) -> rx.Component:
    """Card showing a feature: optional icon + title + description."""
    return rx.box(
        rx.cond(
            icon != "",
            rx.text(icon, class_name="text-2xl mb-2"),
            "",
        ),
        rx.text(title, class_name="text-lg font-semibold text-gray-900"),
        rx.text(description, class_name="mt-1 text-sm text-gray-500"),
        class_name=f"p-6 rounded-xl border border-gray-200 bg-white {class_name}",
    )


# ─── Kernel Pill ──────────────────────────────────────────────────────────────

def molecule_kernel_pill(
    kernel: dict,
    is_selected: bool,
    on_click=None,
    is_pro: bool = False,
) -> rx.Component:
    """A selectable kernel chip with name and optional pro star."""
    is_paid = kernel["pricing"]["kind"] == "paid"
    star = rx.cond(
        is_paid & ~is_pro,
        rx.text("★", class_name="ml-1 text-amber-500"),
        "",
    )
    return rx.button(
        rx.hstack(
            kernel["name"],
            star,
        ),
        on_click=on_click,
        class_name=rx.cond(
            is_selected,
            "px-3 py-1.5 text-xs font-medium rounded-md border transition-colors "
            "border-indigo-500 bg-indigo-50 text-indigo-700",
            "px-3 py-1.5 text-xs font-medium rounded-md border transition-colors "
            "border-gray-200 text-gray-600 hover:border-gray-300",
        ),
    )


# ─── FAQ Item ─────────────────────────────────────────────────────────────────

def molecule_faq_item(
    question: str,
    answer: str,
    class_name: str = "",
) -> rx.Component:
    """A single FAQ row: question + answer."""
    return rx.box(
        rx.text(question, class_name="text-sm font-semibold text-gray-900"),
        rx.text(answer, class_name="mt-1 text-sm text-gray-500"),
        class_name=f"py-4 border-b border-gray-100 last:border-b-0 {class_name}",
    )


# ─── Pricing Card ─────────────────────────────────────────────────────────────

def molecule_pricing_card(
    name: str,
    price: str,
    period: str,
    description: str,
    features: list[str],
    cta_label: str,
    cta_action=None,
    highlighted: bool = False,
    class_name: str = "",
) -> rx.Component:
    """Pricing tier card with features list and CTA."""
    return rx.box(
        rx.cond(
            highlighted,
            rx.text("POPULAR", class_name="text-xs font-bold text-indigo-600 uppercase tracking-wider"),
            "",
        ),
        rx.text(name, class_name="text-lg font-semibold text-gray-900"),
        rx.hstack(
            rx.text(price, class_name="text-4xl font-black text-gray-900"),
            rx.text(period, class_name="text-sm text-gray-500 self-end mb-1"),
            align_items="baseline",
        ),
        rx.text(description, class_name="mt-2 text-sm text-gray-500"),
        rx.unordered_list(
            *[rx.list_item(f, class_name="text-sm text-gray-600") for f in features],
            class_name="mt-4 space-y-2",
        ),
        rx.button(
            cta_label,
            on_click=cta_action,
            class_name="w-full mt-6 px-4 py-2.5 rounded-lg font-medium transition-colors "
            + ("bg-indigo-600 text-white hover:bg-indigo-700" if highlighted
               else "bg-gray-100 text-gray-900 hover:bg-gray-200"),
        ),
        class_name=f"p-6 rounded-xl border "
        + ("border-indigo-500 ring-2 ring-indigo-500/20" if highlighted
           else "border-gray-200")
        + f" {class_name}",
    )

"""Atoms — the smallest indivisible UI building blocks.

Atoms are pure presentational components. They take props, render markup,
and never contain other atoms or molecules. Think: a button, a badge,
a single line of styled text.

Usage:
    from reflex_valoric.ui.atoms import atom_button, atom_badge, atom_text
"""

from __future__ import annotations

import reflex as rx


# ─── Text ────────────────────────────────────────────────────────────────────

def atom_text(
    content: str,
    size: str = "base",        # xs, sm, base, lg, xl, 2xl, 3xl, 4xl, 5xl
    weight: str = "normal",    # normal, medium, semibold, bold, black
    color: str = "gray-900",   # tailwind color classes
    align: str = "left",       # left, center, right
    class_name: str = "",
) -> rx.Component:
    """Single atom of styled text."""
    size_map = {
        "xs": "text-xs", "sm": "text-sm", "base": "text-base",
        "lg": "text-lg", "xl": "text-xl", "2xl": "text-2xl",
        "3xl": "text-3xl", "4xl": "text-4xl", "5xl": "text-5xl",
    }
    weight_map = {
        "normal": "font-normal", "medium": "font-medium",
        "semibold": "font-semibold", "bold": "font-bold", "black": "font-black",
    }
    align_map = {"left": "text-left", "center": "text-center", "right": "text-right"}
    return rx.text(
        content,
        class_name=f"{size_map.get(size, 'text-base')} {weight_map.get(weight, 'font-normal')} text-{color} {align_map.get(align, 'text-left')} {class_name}",
    )


# ─── Badge ────────────────────────────────────────────────────────────────────

def atom_badge(
    label: str,
    variant: str = "neutral",  # neutral, indigo, jade, amber, rose, emerald
    class_name: str = "",
) -> rx.Component:
    """Small status/label pill."""
    variants = {
        "neutral": "bg-gray-100 text-gray-600",
        "indigo": "bg-indigo-100 text-indigo-700",
        "jade": "bg-emerald-100 text-emerald-700",
        "amber": "bg-amber-100 text-amber-700",
        "rose": "bg-rose-100 text-rose-700",
        "emerald": "bg-emerald-100 text-emerald-700",
    }
    return rx.badge(
        label,
        class_name=f"text-xs font-medium px-2.5 py-0.5 rounded-full {variants.get(variant, variants['neutral'])} {class_name}",
    )


# ─── Button ───────────────────────────────────────────────────────────────────

def atom_button(
    label: str,
    on_click=None,
    variant: str = "primary",   # primary, secondary, ghost, amber
    size: str = "md",           # sm, md, lg
    disabled: bool = False,
    class_name: str = "",
) -> rx.Component:
    """Clickable button atom."""
    variants = {
        "primary": "bg-indigo-600 text-white hover:bg-indigo-700",
        "secondary": "bg-gray-100 text-gray-900 hover:bg-gray-200",
        "ghost": "text-gray-600 hover:text-gray-900 hover:bg-gray-50",
        "amber": "bg-amber-500 text-white hover:bg-amber-600",
        "dark": "bg-gray-900 text-white hover:bg-gray-800",
    }
    sizes = {
        "sm": "px-3 py-1.5 text-xs",
        "md": "px-4 py-2 text-sm",
        "lg": "px-6 py-3 text-base",
    }
    return rx.button(
        label,
        on_click=on_click,
        disabled=disabled,
        class_name=f"font-medium rounded-lg transition-colors {sizes.get(size, sizes['md'])} {variants.get(variant, variants['primary'])} disabled:opacity-50 disabled:cursor-not-allowed {class_name}",
    )


# ─── Input ────────────────────────────────────────────────────────────────────

def atom_input(
    value: str = "",
    on_change=None,
    placeholder: str = "",
    class_name: str = "",
) -> rx.Component:
    """Single-line text input atom."""
    return rx.input(
        value=value,
        on_change=on_change,
        placeholder=placeholder,
        class_name=f"w-full px-4 py-2.5 text-sm rounded-lg border border-gray-200 "
                   f"bg-white focus:outline-none focus:ring-2 focus:ring-indigo-200 "
                   f"placeholder:text-gray-400 {class_name}",
    )


# ─── Text Area ────────────────────────────────────────────────────────────────

def atom_text_area(
    value: str = "",
    on_change=None,
    placeholder: str = "",
    min_h: str = "300px",
    class_name: str = "",
) -> rx.Component:
    """Multi-line text area atom."""
    return rx.text_area(
        value=value,
        on_change=on_change,
        placeholder=placeholder,
        class_name=f"w-full min-h-[{min_h}] rounded-lg border border-gray-200 bg-gray-50 "
                   f"p-4 font-mono text-xs text-gray-800 resize-none "
                   f"focus:outline-none focus:ring-2 focus:ring-indigo-200 {class_name}",
    )


# ─── Icon ─────────────────────────────────────────────────────────────────────

def atom_icon(name: str, class_name: str = "", on_click=None) -> rx.Component:
    """Heroicon/Lucide icon atom."""
    return rx.icon(
        name,
        class_name=f"w-4 h-4 {class_name}",
        on_click=on_click,
    )


# ─── Divider ──────────────────────────────────────────────────────────────────

def atom_divider(class_name: str = "") -> rx.Component:
    """Horizontal rule atom."""
    return rx.box(class_name=f"border-t border-gray-100 {class_name}")


# ─── Spacer ───────────────────────────────────────────────────────────────────

def atom_spacer(class_name: str = "") -> rx.Component:
    """Flexible spacing atom."""
    return rx.spacer(class_name=class_name)


# ─── Logo ─────────────────────────────────────────────────────────────────────

def atom_logo(href: str = "/", class_name: str = "") -> rx.Component:
    """Brand logo text atom."""
    return rx.link(
        "Valoric",
        href=href,
        class_name=f"text-lg font-bold text-gray-900 {class_name}",
    )


# ─── Container ────────────────────────────────────────────────────────────────

def atom_container(
    children: rx.Component | list[rx.Component],
    max_w: str = "4xl",
    class_name: str = "",
) -> rx.Component:
    """Centered content container atom."""
    return rx.container(
        children,
        max_width=max_w,
        class_name=f"px-6 {class_name}",
    )

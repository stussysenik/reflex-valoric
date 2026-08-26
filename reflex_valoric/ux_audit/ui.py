"""UX Audit UI — interactive checklist with scoring and filtering."""

from __future__ import annotations

import reflex as rx

from .data import all_categories, get_all_items
from .state import UXAuditState


# ── Severity badge ───────────────────────────────────────────────────────────

def severity_badge(severity: str) -> rx.Component:
    """Color-coded severity pill."""
    colors = {
        "critical": ("bg-red-100 text-red-700 border-red-200", "🔴"),
        "high": ("bg-orange-100 text-orange-700 border-orange-200", "🟠"),
        "medium": ("bg-yellow-100 text-yellow-700 border-yellow-200", "🟡"),
        "low": ("bg-green-100 text-green-700 border-green-200", "🟢"),
    }
    cls, icon = colors.get(severity, ("bg-gray-100 text-gray-700 border-gray-200", "⚪"))
    return rx.badge(
        icon + " " + severity.capitalize(),
        class_name=f"text-[10px] font-medium px-2 py-0.5 rounded-full border {cls}",
    )


# ── Score ring ───────────────────────────────────────────────────────────────

def score_ring() -> rx.Component:
    """Large circular score display."""
    return rx.box(
        rx.vstack(
            rx.text(
                UXAuditState.score_percentage.to(str) + "%",
                class_name=rx.cond(
                    UXAuditState.score_percentage >= 80, "text-emerald-500 text-4xl font-black",
                    rx.cond(UXAuditState.score_percentage >= 50, "text-amber-500 text-4xl font-black", "text-red-500 text-4xl font-black"),
                ),
            ),
            rx.text(
                UXAuditState.checked_count.to(str) + " / " + UXAuditState.total_items.to(str),
                class_name="text-xs text-gray-400",
            ),
            rx.text("passed", class_name="text-xs text-gray-500"),
            spacing="0",
            class_name="items-center",
        ),
        class_name="w-28 h-28 rounded-full border-4 border-gray-100 flex items-center justify-center",
    )


# ── Category tabs ────────────────────────────────────────────────────────────

def category_tabs() -> rx.Component:
    """Horizontal scrollable category filter tabs."""
    tabs = [
        rx.button(
            "All",
            on_click=UXAuditState.set_category("all"),
            class_name=rx.cond(
                UXAuditState.active_category == "all",
                "px-3 py-1.5 text-xs font-medium rounded-md bg-indigo-50 text-indigo-700 border border-indigo-200",
                "px-3 py-1.5 text-xs font-medium rounded-md text-gray-500 hover:text-gray-700 border border-transparent",
            ),
        ),
    ]
    for cat in all_categories:
        tabs.append(
            rx.button(
                cat.icon + " " + cat.name,
                on_click=UXAuditState.set_category(cat.name),
                class_name=rx.cond(
                    UXAuditState.active_category == cat.name,
                    "px-3 py-1.5 text-xs font-medium rounded-md bg-indigo-50 text-indigo-700 border border-indigo-200",
                    "px-3 py-1.5 text-xs font-medium rounded-md text-gray-500 hover:text-gray-700 border border-transparent",
                ),
            )
        )
    return rx.hstack(
        *tabs,
        wrap="wrap",
        spacing="2",
        class_name="mb-4",
    )


# ── Severity filter ──────────────────────────────────────────────────────────

def severity_filter_bar() -> rx.Component:
    """Filter by severity level."""
    severities = ["all", "critical", "high", "medium", "low"]
    buttons = []
    for sev in severities:
        buttons.append(
            rx.button(
                sev.capitalize(),
                on_click=UXAuditState.set_severity_filter(sev),
                class_name=rx.cond(
                    UXAuditState.severity_filter == sev,
                    "px-2.5 py-1 text-[11px] font-medium rounded-md bg-gray-900 text-white",
                    "px-2.5 py-1 text-[11px] font-medium rounded-md text-gray-500 hover:bg-gray-100",
                ),
            )
        )
    return rx.hstack(
        rx.text("Severity:", class_name="text-xs text-gray-400"),
        *buttons,
        spacing="1",
        class_name="mb-4 items-center",
    )


# ── Search bar ───────────────────────────────────────────────────────────────

def search_bar() -> rx.Component:
    """Search input for filtering items."""
    return rx.input(
        placeholder="Search laws, principles, checks...",
        value=UXAuditState.search_query,
        on_change=UXAuditState.set_search_query,
        class_name="w-full px-4 py-2.5 text-sm rounded-lg border border-gray-200 "
                   "bg-white focus:outline-none focus:ring-2 focus:ring-indigo-200 "
                   "placeholder:text-gray-400",
    )


# ── Category score cards (hardcoded for 6 categories) ───────────────────────

def category_cards() -> rx.Component:
    """Hardcoded category score cards."""
    return rx.vstack(
        # UX Laws
        rx.box(
            rx.hstack(
                rx.text("⚖️", class_name="text-lg"),
                rx.text("UX Laws & Principles", class_name="text-xs font-medium text-gray-700"),
                rx.spacer(),
                rx.text(
                    UXAuditState.ux_laws_passed.to(str) + "/" + UXAuditState.ux_laws_total.to(str),
                    class_name="text-xs text-gray-400",
                ),
                class_name="items-center w-full mb-2",
            ),
            rx.box(
                rx.box(
                    class_name=rx.cond(
                        UXAuditState.ux_laws_pct >= 80, "h-1.5 rounded-full bg-emerald-500",
                        rx.cond(UXAuditState.ux_laws_pct >= 50, "h-1.5 rounded-full bg-amber-500", "h-1.5 rounded-full bg-red-500"),
                    ),
                    width=UXAuditState.ux_laws_pct.to(str) + "%",
                ),
                class_name="w-full h-1.5 rounded-full bg-gray-100",
            ),
            class_name="p-3 rounded-lg border border-gray-100 bg-white",
        ),
        # Design System
        rx.box(
            rx.hstack(
                rx.text("🎨", class_name="text-lg"),
                rx.text("Design System", class_name="text-xs font-medium text-gray-700"),
                rx.spacer(),
                rx.text(
                    UXAuditState.design_sys_passed.to(str) + "/" + UXAuditState.design_sys_total.to(str),
                    class_name="text-xs text-gray-400",
                ),
                class_name="items-center w-full mb-2",
            ),
            rx.box(
                rx.box(
                    class_name=rx.cond(
                        UXAuditState.design_sys_pct >= 80, "h-1.5 rounded-full bg-emerald-500",
                        rx.cond(UXAuditState.design_sys_pct >= 50, "h-1.5 rounded-full bg-amber-500", "h-1.5 rounded-full bg-red-500"),
                    ),
                    width=UXAuditState.design_sys_pct.to(str) + "%",
                ),
                class_name="w-full h-1.5 rounded-full bg-gray-100",
            ),
            class_name="p-3 rounded-lg border border-gray-100 bg-white",
        ),
        # Frontend
        rx.box(
            rx.hstack(
                rx.text("⚙️", class_name="text-lg"),
                rx.text("Frontend Engineering", class_name="text-xs font-medium text-gray-700"),
                rx.spacer(),
                rx.text(
                    UXAuditState.frontend_passed.to(str) + "/" + UXAuditState.frontend_total.to(str),
                    class_name="text-xs text-gray-400",
                ),
                class_name="items-center w-full mb-2",
            ),
            rx.box(
                rx.box(
                    class_name=rx.cond(
                        UXAuditState.frontend_pct >= 80, "h-1.5 rounded-full bg-emerald-500",
                        rx.cond(UXAuditState.frontend_pct >= 50, "h-1.5 rounded-full bg-amber-500", "h-1.5 rounded-full bg-red-500"),
                    ),
                    width=UXAuditState.frontend_pct.to(str) + "%",
                ),
                class_name="w-full h-1.5 rounded-full bg-gray-100",
            ),
            class_name="p-3 rounded-lg border border-gray-100 bg-white",
        ),
        # Interaction
        rx.box(
            rx.hstack(
                rx.text("🖱️", class_name="text-lg"),
                rx.text("Interaction Design", class_name="text-xs font-medium text-gray-700"),
                rx.spacer(),
                rx.text(
                    UXAuditState.interaction_passed.to(str) + "/" + UXAuditState.interaction_total.to(str),
                    class_name="text-xs text-gray-400",
                ),
                class_name="items-center w-full mb-2",
            ),
            rx.box(
                rx.box(
                    class_name=rx.cond(
                        UXAuditState.interaction_pct >= 80, "h-1.5 rounded-full bg-emerald-500",
                        rx.cond(UXAuditState.interaction_pct >= 50, "h-1.5 rounded-full bg-amber-500", "h-1.5 rounded-full bg-red-500"),
                    ),
                    width=UXAuditState.interaction_pct.to(str) + "%",
                ),
                class_name="w-full h-1.5 rounded-full bg-gray-100",
            ),
            class_name="p-3 rounded-lg border border-gray-100 bg-white",
        ),
        # Content
        rx.box(
            rx.hstack(
                rx.text("✍️", class_name="text-lg"),
                rx.text("Content & Copy", class_name="text-xs font-medium text-gray-700"),
                rx.spacer(),
                rx.text(
                    UXAuditState.content_passed.to(str) + "/" + UXAuditState.content_total.to(str),
                    class_name="text-xs text-gray-400",
                ),
                class_name="items-center w-full mb-2",
            ),
            rx.box(
                rx.box(
                    class_name=rx.cond(
                        UXAuditState.content_pct >= 80, "h-1.5 rounded-full bg-emerald-500",
                        rx.cond(UXAuditState.content_pct >= 50, "h-1.5 rounded-full bg-amber-500", "h-1.5 rounded-full bg-red-500"),
                    ),
                    width=UXAuditState.content_pct.to(str) + "%",
                ),
                class_name="w-full h-1.5 rounded-full bg-gray-100",
            ),
            class_name="p-3 rounded-lg border border-gray-100 bg-white",
        ),
        # Mobile
        rx.box(
            rx.hstack(
                rx.text("📱", class_name="text-lg"),
                rx.text("Mobile & Responsive", class_name="text-xs font-medium text-gray-700"),
                rx.spacer(),
                rx.text(
                    UXAuditState.mobile_passed.to(str) + "/" + UXAuditState.mobile_total.to(str),
                    class_name="text-xs text-gray-400",
                ),
                class_name="items-center w-full mb-2",
            ),
            rx.box(
                rx.box(
                    class_name=rx.cond(
                        UXAuditState.mobile_pct >= 80, "h-1.5 rounded-full bg-emerald-500",
                        rx.cond(UXAuditState.mobile_pct >= 50, "h-1.5 rounded-full bg-amber-500", "h-1.5 rounded-full bg-red-500"),
                    ),
                    width=UXAuditState.mobile_pct.to(str) + "%",
                ),
                class_name="w-full h-1.5 rounded-full bg-gray-100",
            ),
            class_name="p-3 rounded-lg border border-gray-100 bg-white",
        ),
        spacing="2",
        class_name="w-full",
    )


# ── Severity breakdown ───────────────────────────────────────────────────────

def severity_breakdown_section() -> rx.Component:
    """Visual breakdown of passes by severity."""
    return rx.vstack(
        rx.text("By Severity", class_name="text-xs font-medium text-gray-500 uppercase tracking-wider"),
        # Critical
        rx.vstack(
            rx.hstack(
                rx.text("Critical", class_name="text-xs text-gray-600 font-medium"),
                rx.spacer(),
                rx.text(UXAuditState.critical_passed.to(str) + " / " + UXAuditState.critical_total.to(str), class_name="text-xs text-gray-400"),
                class_name="w-full mb-1",
            ),
            rx.box(
                rx.box(
                    class_name="h-2 rounded-full bg-red-500",
                    width=rx.cond(
                        UXAuditState.critical_total > 0,
                        (UXAuditState.critical_passed * 100 / UXAuditState.critical_total).to(int).to(str) + "%",
                        "0%",
                    ),
                ),
                class_name="w-full h-2 rounded-full bg-gray-100",
            ),
            class_name="w-full",
        ),
        # High
        rx.vstack(
            rx.hstack(
                rx.text("High", class_name="text-xs text-gray-600 font-medium"),
                rx.spacer(),
                rx.text(UXAuditState.high_passed.to(str) + " / " + UXAuditState.high_total.to(str), class_name="text-xs text-gray-400"),
                class_name="w-full mb-1",
            ),
            rx.box(
                rx.box(
                    class_name="h-2 rounded-full bg-orange-500",
                    width=rx.cond(
                        UXAuditState.high_total > 0,
                        (UXAuditState.high_passed * 100 / UXAuditState.high_total).to(int).to(str) + "%",
                        "0%",
                    ),
                ),
                class_name="w-full h-2 rounded-full bg-gray-100",
            ),
            class_name="w-full",
        ),
        # Medium
        rx.vstack(
            rx.hstack(
                rx.text("Medium", class_name="text-xs text-gray-600 font-medium"),
                rx.spacer(),
                rx.text(UXAuditState.medium_passed.to(str) + " / " + UXAuditState.medium_total.to(str), class_name="text-xs text-gray-400"),
                class_name="w-full mb-1",
            ),
            rx.box(
                rx.box(
                    class_name="h-2 rounded-full bg-yellow-500",
                    width=rx.cond(
                        UXAuditState.medium_total > 0,
                        (UXAuditState.medium_passed * 100 / UXAuditState.medium_total).to(int).to(str) + "%",
                        "0%",
                    ),
                ),
                class_name="w-full h-2 rounded-full bg-gray-100",
            ),
            class_name="w-full",
        ),
        # Low
        rx.vstack(
            rx.hstack(
                rx.text("Low", class_name="text-xs text-gray-600 font-medium"),
                rx.spacer(),
                rx.text(UXAuditState.low_passed.to(str) + " / " + UXAuditState.low_total.to(str), class_name="text-xs text-gray-400"),
                class_name="w-full mb-1",
            ),
            rx.box(
                rx.box(
                    class_name="h-2 rounded-full bg-emerald-500",
                    width=rx.cond(
                        UXAuditState.low_total > 0,
                        (UXAuditState.low_passed * 100 / UXAuditState.low_total).to(int).to(str) + "%",
                        "0%",
                    ),
                ),
                class_name="w-full h-2 rounded-full bg-gray-100",
            ),
            class_name="w-full",
        ),
        spacing="2",
        class_name="w-full",
    )


# ── Action buttons ───────────────────────────────────────────────────────────

def action_buttons() -> rx.Component:
    """Reset and bulk actions."""
    return rx.hstack(
        rx.button(
            "Reset All",
            on_click=UXAuditState.reset_all,
            class_name="px-3 py-1.5 text-xs font-medium rounded-md text-gray-500 border border-gray-200 "
                       "hover:bg-gray-50 transition-colors",
        ),
        rx.button(
            "Check All",
            on_click=UXAuditState.check_all,
            class_name="px-3 py-1.5 text-xs font-medium rounded-md text-indigo-600 border border-indigo-200 "
                       "hover:bg-indigo-50 transition-colors",
        ),
        spacing="2",
    )


# ── Single checklist item (rendered from static data, not foreach) ───────────

def checklist_item_box(item_id: str, title: str, description: str, severity: str,
                       law_or_principle: str = "", example_pass: str = "", example_fail: str = "") -> rx.Component:
    """A single checklist item rendered from static data."""
    is_checked = UXAuditState.checked_ids.contains(item_id)
    is_expanded = UXAuditState.expanded_item == item_id

    return rx.box(
        # Main row
        rx.hstack(
            # Checkbox
            rx.box(
                rx.cond(
                    is_checked,
                    rx.icon("check", class_name="text-white w-3 h-3"),
                    "",
                ),
                on_click=UXAuditState.toggle_item(item_id),
                class_name=rx.cond(
                    is_checked,
                    "w-5 h-5 rounded border-2 border-indigo-500 bg-indigo-500 flex items-center justify-center cursor-pointer transition-colors",
                    "w-5 h-5 rounded border-2 border-gray-300 hover:border-indigo-400 flex items-center justify-center cursor-pointer transition-colors",
                ),
            ),
            # Title and law
            rx.vstack(
                rx.text(
                    title,
                    class_name=rx.cond(
                        is_checked,
                        "text-sm font-medium text-gray-400 line-through",
                        "text-sm font-medium text-gray-900",
                    ),
                ),
                rx.cond(
                    law_or_principle != "",
                    rx.text(
                        law_or_principle,
                        class_name="text-[11px] text-indigo-500 font-medium",
                    ),
                ),
                spacing="0",
                class_name="items-start",
            ),
            rx.spacer(),
            # Severity badge
            severity_badge(severity),
            # Expand toggle
            rx.icon(
                "chevron-down",
                on_click=UXAuditState.expand_item(item_id),
                class_name=rx.cond(
                    is_expanded,
                    "w-4 h-4 text-gray-400 cursor-pointer transition-transform rotate-180",
                    "w-4 h-4 text-gray-400 cursor-pointer transition-transform",
                ),
            ),
            spacing="3",
            class_name="items-center w-full",
        ),
        # Expanded details
        rx.cond(
            is_expanded,
            rx.box(
                rx.text(
                    description,
                    class_name="text-xs text-gray-600 leading-relaxed mb-3",
                ),
                # Pass/Fail examples
                rx.hstack(
                    rx.box(
                        rx.text("✅ Do", class_name="text-[10px] font-bold text-emerald-600 uppercase tracking-wider mb-1"),
                        rx.text(
                            example_pass,
                            class_name="text-[11px] text-gray-600",
                        ),
                        class_name="flex-1 p-3 rounded-lg bg-emerald-50 border border-emerald-100",
                    ),
                    rx.box(
                        rx.text("❌ Don't", class_name="text-[10px] font-bold text-red-600 uppercase tracking-wider mb-1"),
                        rx.text(
                            example_fail,
                            class_name="text-[11px] text-gray-600",
                        ),
                        class_name="flex-1 p-3 rounded-lg bg-red-50 border border-red-100",
                    ),
                    spacing="3",
                    class_name="items-start",
                ),
                class_name="mt-3 pl-8",
            ),
        ),
        class_name=rx.cond(
            is_checked,
            "p-3 rounded-lg border border-gray-100 bg-gray-50/50 transition-colors",
            "p-3 rounded-lg border border-gray-100 hover:border-indigo-100 hover:bg-indigo-50/30 transition-colors",
        ),
    )


# ── Filtered checklist section ───────────────────────────────────────────────

def checklist_section() -> rx.Component:
    """Render checklist items from static data, filtered by state."""
    all_items = get_all_items()
    
    # We'll render all items but use display:none for filtered ones
    # This is simpler than dynamic list generation in Reflex
    return rx.vstack(
        *[checklist_item_box(
            item.id, item.title, item.description, item.severity,
            item.law_or_principle, item.example_pass, item.example_fail
        ) for item in all_items],
        spacing="2",
        class_name="w-full",
    )


# ── Main page composition ───────────────────────────────────────────────────

def ux_audit_page() -> rx.Component:
    """Full UX Audit page layout."""
    return rx.box(
        # Header
        rx.hstack(
            rx.vstack(
                rx.text("UX Audit", class_name="text-2xl font-bold text-gray-900"),
                rx.text(
                    "Score your product against UX laws, design system checks, and frontend best practices.",
                    class_name="text-sm text-gray-500",
                ),
                spacing="0",
                class_name="items-start",
            ),
            rx.spacer(),
            rx.link(
                "← Back to Valoric",
                href="/",
                class_name="text-xs text-gray-400 hover:text-gray-600",
            ),
            class_name="items-center w-full px-6 py-4 border-b border-gray-100",
        ),
        # Main content
        rx.hstack(
            # Left sidebar: scoring
            rx.vstack(
                # Score ring
                score_ring(),
                rx.spacer(),
                # Category scores
                rx.text("Categories", class_name="text-xs font-medium text-gray-500 uppercase tracking-wider mb-2"),
                category_cards(),
                rx.spacer(),
                # Severity breakdown
                severity_breakdown_section(),
                rx.spacer(),
                # Actions
                action_buttons(),
                spacing="4",
                class_name="w-64 shrink-0 p-6 border-r border-gray-100 min-h-[calc(100vh-65px)] overflow-y-auto sticky top-0 self-start",
            ),
            # Right: checklist
            rx.vstack(
                # Search
                search_bar(),
                # Filters
                category_tabs(),
                severity_filter_bar(),
                # Results count
                rx.text(
                    UXAuditState.filtered_count.to(str) + " items",
                    class_name="text-xs text-gray-400 mb-3",
                ),
                # Checklist items
                checklist_section(),
                spacing="3",
                class_name="flex-1 p-6 min-h-[calc(100vh-65px)] overflow-y-auto",
            ),
            class_name="items-start w-full",
        ),
        class_name="min-h-screen bg-white",
    )

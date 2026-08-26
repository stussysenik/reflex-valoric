"""UX Audit state — tracks checklist progress, filters, and scoring."""

from __future__ import annotations

import reflex as rx

from .data import all_categories, get_all_items, get_severity_counts


class UXAuditState(rx.State):
    """State for the UX Audit checklist tool."""

    # ── Checklist tracking ────────────────────────────────────────────────
    checked_ids: list[str] = []
    expanded_item: str = ""
    active_category: str = "all"
    search_query: str = ""
    severity_filter: str = "all"

    # ── Computed: filtered items ──────────────────────────────────────────
    @rx.var
    def filtered_items(self) -> list[dict]:
        """Items filtered by category, search, and severity."""
        items = get_all_items()

        if self.active_category != "all":
            items = [i for i in items if i.category == self.active_category]

        if self.severity_filter != "all":
            items = [i for i in items if i.severity == self.severity_filter]

        if self.search_query:
            q = self.search_query.lower()
            items = [
                i for i in items
                if q in i.title.lower()
                or q in i.description.lower()
                or q in i.law_or_principle.lower()
            ]

        return [
            {
                "id": i.id,
                "title": i.title,
                "description": i.description,
                "category": i.category,
                "severity": i.severity,
                "law_or_principle": i.law_or_principle,
                "example_pass": i.example_pass,
                "example_fail": i.example_fail,
            }
            for i in items
        ]

    @rx.var
    def filtered_count(self) -> int:
        return len(self.filtered_items)

    # ── Computed: overall scoring ─────────────────────────────────────────
    @rx.var
    def total_items(self) -> int:
        return len(get_all_items())

    @rx.var
    def checked_count(self) -> int:
        return len(self.checked_ids)

    @rx.var
    def score_percentage(self) -> int:
        total = self.total_items
        if total == 0:
            return 0
        return round((self.checked_count / total) * 100)

    # ── Computed: severity breakdown ──────────────────────────────────────
    @rx.var
    def critical_total(self) -> int:
        return get_severity_counts()["critical"]

    @rx.var
    def critical_passed(self) -> int:
        return sum(1 for i in get_all_items() if i.severity == "critical" and i.id in self.checked_ids)

    @rx.var
    def high_total(self) -> int:
        return get_severity_counts()["high"]

    @rx.var
    def high_passed(self) -> int:
        return sum(1 for i in get_all_items() if i.severity == "high" and i.id in self.checked_ids)

    @rx.var
    def medium_total(self) -> int:
        return get_severity_counts()["medium"]

    @rx.var
    def medium_passed(self) -> int:
        return sum(1 for i in get_all_items() if i.severity == "medium" and i.id in self.checked_ids)

    @rx.var
    def low_total(self) -> int:
        return get_severity_counts()["low"]

    @rx.var
    def low_passed(self) -> int:
        return sum(1 for i in get_all_items() if i.severity == "low" and i.id in self.checked_ids)

    # ── Computed: per-category scores ─────────────────────────────────────
    @rx.var
    def ux_laws_total(self) -> int:
        return len(all_categories[0].items)

    @rx.var
    def ux_laws_passed(self) -> int:
        return sum(1 for i in all_categories[0].items if i.id in self.checked_ids)

    @rx.var
    def ux_laws_pct(self) -> int:
        t = self.ux_laws_total
        return round((self.ux_laws_passed / t) * 100) if t > 0 else 0

    @rx.var
    def design_sys_total(self) -> int:
        return len(all_categories[1].items)

    @rx.var
    def design_sys_passed(self) -> int:
        return sum(1 for i in all_categories[1].items if i.id in self.checked_ids)

    @rx.var
    def design_sys_pct(self) -> int:
        t = self.design_sys_total
        return round((self.design_sys_passed / t) * 100) if t > 0 else 0

    @rx.var
    def frontend_total(self) -> int:
        return len(all_categories[2].items)

    @rx.var
    def frontend_passed(self) -> int:
        return sum(1 for i in all_categories[2].items if i.id in self.checked_ids)

    @rx.var
    def frontend_pct(self) -> int:
        t = self.frontend_total
        return round((self.frontend_passed / t) * 100) if t > 0 else 0

    @rx.var
    def interaction_total(self) -> int:
        return len(all_categories[3].items)

    @rx.var
    def interaction_passed(self) -> int:
        return sum(1 for i in all_categories[3].items if i.id in self.checked_ids)

    @rx.var
    def interaction_pct(self) -> int:
        t = self.interaction_total
        return round((self.interaction_passed / t) * 100) if t > 0 else 0

    @rx.var
    def content_total(self) -> int:
        return len(all_categories[4].items)

    @rx.var
    def content_passed(self) -> int:
        return sum(1 for i in all_categories[4].items if i.id in self.checked_ids)

    @rx.var
    def content_pct(self) -> int:
        t = self.content_total
        return round((self.content_passed / t) * 100) if t > 0 else 0

    @rx.var
    def mobile_total(self) -> int:
        return len(all_categories[5].items)

    @rx.var
    def mobile_passed(self) -> int:
        return sum(1 for i in all_categories[5].items if i.id in self.checked_ids)

    @rx.var
    def mobile_pct(self) -> int:
        t = self.mobile_total
        return round((self.mobile_passed / t) * 100) if t > 0 else 0

    # ── Actions ───────────────────────────────────────────────────────────
    def toggle_item(self, item_id: str):
        """Toggle a checklist item's checked state."""
        if item_id in self.checked_ids:
            self.checked_ids = [x for x in self.checked_ids if x != item_id]
        else:
            self.checked_ids = self.checked_ids + [item_id]

    def expand_item(self, item_id: str):
        """Toggle expanded details for an item."""
        if self.expanded_item == item_id:
            self.expanded_item = ""
        else:
            self.expanded_item = item_id

    def set_search_query(self, value: str):
        self.search_query = value

    def set_category(self, category: str):
        self.active_category = category

    def set_severity_filter(self, severity: str):
        self.severity_filter = severity

    def reset_all(self):
        """Clear all checked items."""
        self.checked_ids = []

    def check_all(self):
        """Check all items."""
        self.checked_ids = [i.id for i in get_all_items()]

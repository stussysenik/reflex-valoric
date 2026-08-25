"""Pricing page — levelsio-style simple pricing."""

from __future__ import annotations

import reflex as rx


def pricing_card(
    name: str,
    price: str,
    period: str,
    description: str,
    features: list[str],
    cta_label: str,
    cta_action,
    highlighted: bool = False,
) -> rx.Component:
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
        class_name="p-6 rounded-xl border "
        + ("border-indigo-500 ring-2 ring-indigo-500/20" if highlighted
           else "border-gray-200"),
    )


def pricing_page() -> rx.Component:
    from .state import ValoricState

    return rx.box(
        rx.hstack(
            rx.text("Valoric", class_name="text-lg font-bold text-gray-900"),
            rx.spacer(),
            rx.link("App", href="/app", class_name="text-sm text-gray-600 hover:text-gray-900"),
            rx.link("Pricing", href="/pricing", class_name="text-sm text-gray-600 hover:text-gray-900"),
            spacing="4",
            class_name="px-6 py-4 items-center",
        ),
        rx.text(
            "Pricing",
            class_name="text-4xl font-black text-gray-900 text-center pt-16",
        ),
        rx.text(
            "Simple, transparent pricing. No hidden fees.",
            class_name="text-gray-500 text-center mt-2",
        ),
        rx.grid(
            pricing_card(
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
            pricing_card(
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
            pricing_card(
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
        rx.box(
            rx.text(
                "© 2026 Valoric · Built with Reflex",
                class_name="text-xs text-gray-400 text-center",
            ),
            class_name="py-8 border-t border-gray-100 mt-16",
        ),
        class_name="min-h-screen bg-white",
    )

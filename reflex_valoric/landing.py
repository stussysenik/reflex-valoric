"""Landing page — levelsio-style programmatic SEO."""

from __future__ import annotations

import reflex as rx
from .state import ValoricState


def landing_hero() -> rx.Component:
    return rx.box(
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
            rx.button(
                "Start generating — it's free",
                on_click=rx.redirect("/app"),
                class_name="px-6 py-3 bg-indigo-600 text-white font-medium rounded-lg hover:bg-indigo-700",
            ),
            rx.link(
                "See pricing",
                href="/pricing",
                class_name="px-6 py-3 text-gray-600 font-medium hover:text-gray-900",
            ),
            class_name="mt-8 justify-center",
        ),
        class_name="text-center pt-20 pb-12",
    )


def feature_card(title: str, description: str) -> rx.Component:
    return rx.box(
        rx.text(title, class_name="text-lg font-semibold text-gray-900"),
        rx.text(description, class_name="mt-1 text-sm text-gray-500"),
        class_name="p-6 rounded-xl border border-gray-200 bg-white",
    )


def landing_features() -> rx.Component:
    return rx.box(
        rx.text(
            "Why Valoric?",
            class_name="text-2xl font-bold text-gray-900 text-center",
        ),
        rx.grid(
            feature_card(
                "Deterministic",
                "Same schema + same kernel = same output. Every time. No surprises.",
            ),
            feature_card(
                "Full-stack, not snippets",
                "Generate complete Next.js components, FastAPI routers, and Reflex apps. Not just types.",
            ),
            feature_card(
                "12+ kernels",
                "SQL→TS, Prisma→Zod, OpenAPI→Client, GraphQL→Hooks, Component Spec→React, and more.",
            ),
            columns=rx.breakpoints(initial="1", md="3"),
            gap="4",
            class_name="mt-8",
        ),
        class_name="max-w-4xl mx-auto px-6 pb-16",
    )


def social_proof() -> rx.Component:
    return rx.box(
        rx.hstack(
            rx.box(
                rx.text("12+", class_name="text-2xl font-bold text-gray-900"),
                rx.text("Kernels", class_name="text-sm text-gray-500"),
            ),
            rx.box(
                rx.text("7", class_name="text-2xl font-bold text-gray-900"),
                rx.text("Output formats", class_name="text-sm text-gray-500"),
            ),
            rx.box(
                rx.text("0", class_name="text-2xl font-bold text-gray-900"),
                rx.text("Config files", class_name="text-sm text-gray-500"),
            ),
            spacing="8",
            class_name="justify-center",
        ),
        class_name="py-12 border-y border-gray-100",
    )


def faq_item(question: str, answer: str) -> rx.Component:
    return rx.box(
        rx.text(question, class_name="text-sm font-semibold text-gray-900"),
        rx.text(answer, class_name="mt-1 text-sm text-gray-500"),
        class_name="py-4 border-b border-gray-100 last:border-b-0",
    )


def landing_faq() -> rx.Component:
    return rx.box(
        rx.text("FAQ", class_name="text-2xl font-bold text-gray-900 text-center"),
        rx.box(
            faq_item(
                "Is it really free?",
                "Yes. Free users get 3 builds. Pro users get unlimited builds and access to all kernels.",
            ),
            faq_item(
                "What can I generate?",
                "TypeScript interfaces, Zod schemas, Rust structs, Go structs, Python dataclasses, "
                "React components, React hooks, API clients, Next.js apps, Reflex apps, and FastAPI routers.",
            ),
            faq_item(
                "Where does compilation happen?",
                "In your browser. No server, no upload, no telemetry. Your schema never leaves your machine.",
            ),
            faq_item(
                "Can I use the output commercially?",
                "Yes. All generated code is yours. No restrictions.",
            ),
            class_name="mt-8 max-w-2xl mx-auto px-6",
        ),
        class_name="pb-16",
    )


def landing_page() -> rx.Component:
    return rx.box(
        rx.hstack(
            rx.text("Valoric", class_name="text-lg font-bold text-gray-900"),
            rx.spacer(),
            rx.link("App", href="/app", class_name="text-sm text-gray-600 hover:text-gray-900"),
            rx.link("Pricing", href="/pricing", class_name="text-sm text-gray-600 hover:text-gray-900"),
            spacing="4",
            class_name="px-6 py-4 items-center",
        ),
        landing_hero(),
        social_proof(),
        landing_features(),
        landing_faq(),
        rx.box(
            rx.text(
                "© 2026 Valoric · Built with Reflex",
                class_name="text-xs text-gray-400 text-center",
            ),
            class_name="py-8 border-t border-gray-100",
        ),
        class_name="min-h-screen bg-white",
    )

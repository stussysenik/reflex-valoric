"""UI components for the Valoric app."""

from __future__ import annotations

import reflex as rx

from .state import ValoricState


def kernel_button(kernel: dict) -> rx.Component:
    """A selectable kernel pill button."""
    is_selected = ValoricState.selected_kernel_id == kernel["id"]
    is_paid = kernel["pricing"]["kind"] == "paid"
    star = rx.cond(
        is_paid & ~ValoricState.is_pro,
        rx.text("★", class_name="ml-1 text-amber-500"),
        "",
    )
    return rx.button(
        rx.hstack(
            kernel["name"],
            star,
        ),
        on_click=ValoricState.select_kernel(kernel["id"]),
        class_name=rx.cond(
            is_selected,
            "px-3 py-1.5 text-xs font-medium rounded-md border transition-colors "
            "border-indigo-500 bg-indigo-50 text-indigo-700",
            "px-3 py-1.5 text-xs font-medium rounded-md border transition-colors "
            "border-gray-200 text-gray-600 hover:border-gray-300",
        ),
    )


def header_bar() -> rx.Component:
    """Minimal top header."""
    return rx.hstack(
        rx.text("Valoric", class_name="text-lg font-bold text-gray-900"),
        rx.spacer(),
        rx.cond(
            ValoricState.is_pro,
            rx.badge("Pro", color_scheme="emerald"),
            rx.link(
                "Upgrade to Pro →",
                on_click=ValoricState.upgrade_pro(),
                class_name="text-xs font-medium text-indigo-600 hover:underline",
            ),
        ),
        class_name="border-b border-gray-200 px-6 py-4 items-center",
        width="100%",
    )


def hero_section() -> rx.Component:
    """Hero text with dynamic Pro/free messaging."""
    return rx.box(
        rx.cond(
            ValoricState.is_pro,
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
            ValoricState.is_pro,
            rx.text(
                "Unlimited builds, all kernels, ZIP export.",
                class_name="mt-2 text-gray-500",
            ),
            rx.text(
                "Paste your schema. Get typed code. Free builds: "
                + rx.cond(ValoricState.can_compile, ValoricState.builds_remaining, "0")
                + " left.",
                class_name="mt-2 text-gray-500",
            ),
        ),
        class_name="text-center pt-12 pb-6",
    )


def kernel_selector(kernels: list[dict]) -> rx.Component:
    """Kernel selector panel with description."""
    return rx.box(
        rx.hstack(
            [kernel_button(k) for k in kernels],
            wrap="wrap",
            spacing="2",
            class_name="mb-2",
        ),
        rx.text(
            ValoricState.current_kernel["description"],
            class_name="text-xs text-gray-400 mt-1",
        ),
        class_name="mb-4",
    )


def input_panel() -> rx.Component:
    """Left panel: input textarea with reset button."""
    return rx.box(
        rx.hstack(
            rx.text("Input", class_name="text-xs font-medium text-gray-500 uppercase tracking-wider"),
            rx.spacer(),
            rx.button(
                "Reset example",
                on_click=ValoricState.reset_example(),
                class_name="text-xs text-gray-400 hover:text-gray-600",
                size="1",
                variant="ghost",
            ),
        class_name="flex items-center justify-between mb-2",
        ),
        rx.text_area(
            value=ValoricState.input_text,
            on_change=ValoricState.set_input_text,
            placeholder="Paste your schema here...",
            class_name="w-full min-h-[300px] rounded-lg border border-gray-200 bg-gray-50 "
                       "p-4 font-mono text-xs text-gray-800 resize-none "
                       "focus:outline-none focus:ring-2 focus:ring-indigo-200",
        ),
        class_name="flex flex-col",
    )


def output_panel() -> rx.Component:
    """Right panel: generated code output with download button."""
    return rx.box(
        rx.hstack(
            rx.text("Output", class_name="text-xs font-medium text-gray-500 uppercase tracking-wider"),
            rx.spacer(),
            rx.cond(
                ValoricState.output_text != "",
                rx.button(
                    "Download",
                    on_click=ValoricState.download_output(),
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
                ValoricState.is_compiling,
                rx.text("Compiling…", class_name="text-gray-400"),
                rx.cond(
                    ValoricState.error_text != "",
                    rx.text(ValoricState.error_text, class_name="text-red-600"),
                    rx.cond(
                        ValoricState.output_text != "",
                        rx.code_block(
                            ValoricState.output_text,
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
        class_name="flex flex-col",
    )


def compile_button() -> rx.Component:
    """Compile CTA — disabled when limit reached, links to Pro upgrade."""
    return rx.cond(
        ValoricState.can_compile,
        rx.button(
            rx.cond(ValoricState.is_compiling, "Compiling…", "Generate"),
            on_click=ValoricState.compile_now(),
            disabled=~ValoricState.input_text.strip() | ValoricState.is_compiling,
            class_name="px-6 py-2.5 bg-indigo-600 text-white text-sm font-medium rounded-lg "
                       "hover:bg-indigo-700 disabled:opacity-50 disabled:cursor-not-allowed "
                       "transition-colors",
        ),
        rx.button(
            "Upgrade to Pro — $29/mo",
            on_click=ValoricState.upgrade_pro(),
            class_name="px-6 py-2.5 bg-amber-500 text-white text-sm font-medium rounded-lg "
                       "hover:bg-amber-600 transition-colors",
        ),
    )


def index(kernels: list[dict]) -> rx.Component:
    """Main page composition."""
    return rx.box(
        header_bar(),
        rx.container(
            hero_section(),
            kernel_selector(kernels),
            rx.grid(
                input_panel(),
                output_panel(),
                columns=rx.breakpoints(
                    initial="1",
                    lg="2",
                ),
                gap="4",
                class_name="mt-4",
            ),
            rx.box(
                compile_button(),
                class_name="mt-6 flex items-center justify-center gap-4",
            ),
            class_name="pb-12",
            max_width="4xl",
        ),
        class_name="min-h-screen bg-white",
    )

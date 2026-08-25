"""Valoric state — the single source of truth for the UI."""

from __future__ import annotations

import reflex as rx

from .compiler import compile, get_kernel, get_free_kernel_ids, kernels_list
from .export import download_content


class ValoricState(rx.State):
    """Reactive state for the Valoric app."""

    # ── Kernel selection ──────────────────────────────────────────────────
    selected_kernel_id: str = "sql-to-ts"
    kernel_ids: list[str] = get_free_kernel_ids()

    # ── Input / Output ────────────────────────────────────────────────────
    input_text: str = ""
    output_text: str = ""
    output_filename: str = ""
    error_text: str = ""
    is_compiling: bool = False

    # ── Free tier ─────────────────────────────────────────────────────────
    build_count: int = 0
    free_limit: int = 3
    is_pro: bool = False

    # ── Computed ──────────────────────────────────────────────────────────
    @rx.var
    def builds_remaining(self) -> int:
        return max(0, self.free_limit - self.build_count)

    @rx.var
    def can_compile(self) -> bool:
        return self.is_pro or self.build_count < self.free_limit

    @rx.var
    def current_kernel(self) -> dict:
        return get_kernel(self.selected_kernel_id)

    # ── Actions ───────────────────────────────────────────────────────────
    def select_kernel(self, kernel_id: str):
        """Switch kernel and load its example input."""
        self.selected_kernel_id = kernel_id
        k = get_kernel(kernel_id)
        if k:
            self.input_text = k["exampleInput"]
            self.output_text = ""
            self.error_text = ""

    def reset_example(self):
        """Reset input to the current kernel's example."""
        k = get_kernel(self.selected_kernel_id)
        if k:
            self.input_text = k["exampleInput"]

    def compile_now(self):
        """Compile input through the selected kernel pipeline."""
        if not self.can_compile:
            self.error_text = "Free tier limit reached. Upgrade to Pro."
            return

        if not self.input_text.strip():
            self.error_text = "Input is empty."
            return

        self.is_compiling = True
        self.error_text = ""
        self.output_text = ""

        # Yield to let the UI update
        yield

        kernel = get_kernel(self.selected_kernel_id)
        if not kernel:
            self.error_text = f"Unknown kernel: {self.selected_kernel_id}"
            self.is_compiling = False
            return

        result = compile(kernel["graph"], self.input_text)

        if result["ok"]:
            value = result["value"]
            self.output_text = value.code
            self.output_filename = value.filename
            self.build_count += 1
        else:
            self.error_text = result["error"].get("message", "Compilation failed")

        self.is_compiling = False

    def download_output(self):
        """Trigger download of the output as a text file."""
        if self.output_text:
            return download_content(
                self.output_text,
                self.output_filename or "output.txt",
            )

    def upgrade_pro(self):
        """Simulate Pro upgrade (client-side only for demo)."""
        self.is_pro = True

"""Valoric state — the single source of truth for the UI."""

from __future__ import annotations

import reflex as rx

from .compiler import compile, get_kernel, get_free_kernel_ids, kernels_list
from .distill import distill, detect_schema_type, validate_distilled
from .export import download_content

_BUILD_COUNT_KEY = "valoric_build_count"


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
    # Persisted to browser localStorage — survives refresh (AGENTS.md contract).
    # Hydrated in on_load(); written back in compile_now().
    build_count: int = 0
    free_limit: int = 3
    is_pro: bool = False

    # ── Distill (NL → schema) ────────────────────────────────────────────
    distill_input: str = ""
    distill_output: str = ""
    distill_schema_type: str = ""
    is_distilling: bool = False
    distill_error: str = ""
    show_distill: bool = False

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

    @rx.var
    def has_input(self) -> bool:
        return len(self.input_text.strip()) > 0

    # ── Actions ───────────────────────────────────────────────────────────
    def on_load(self):
        """Hydrate the free-tier counter from browser localStorage."""
        return rx.call_script(
            f"window.localStorage.getItem('{_BUILD_COUNT_KEY}') || '0'",
            callback=ValoricState.hydrate_build_count,
        )

    def hydrate_build_count(self, value):
        try:
            self.build_count = max(0, int(value))
        except (TypeError, ValueError):
            self.build_count = 0

    def set_input_text(self, value: str):
        self.input_text = value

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

        if kernel.get("pricing", {}).get("kind") == "paid" and not self.is_pro:
            self.error_text = (
                f"'{kernel['name']}' is a Pro kernel. Upgrade to unlock it."
            )
            self.is_compiling = False
            return

        result = compile(kernel["graph"], self.input_text)

        if result["ok"]:
            value = result["value"]
            self.output_text = value.code
            self.output_filename = value.filename
            self.build_count += 1
            yield rx.call_script(
                f"window.localStorage.setItem('{_BUILD_COUNT_KEY}', "
                f"'{self.build_count}')"
            )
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

    # ── Distill actions ───────────────────────────────────────────────────
    def toggle_distill(self):
        """Toggle the distill panel open/closed."""
        self.show_distill = not self.show_distill
        if not self.show_distill:
            # Clear distill state when closing
            self.distill_input = ""
            self.distill_output = ""
            self.distill_schema_type = ""
            self.distill_error = ""

    def set_distill_input(self, value: str):
        self.distill_input = value

    def run_distill(self):
        """Distill natural language → structured schema via Cerebras."""
        if not self.distill_input.strip():
            self.distill_error = "Describe what you want to build."
            return

        self.is_distilling = True
        self.distill_error = ""
        self.distill_output = ""

        # Yield to let the UI update
        yield

        result = distill(self.distill_input)

        if not result["ok"]:
            self.distill_error = result.get("error", "Distillation failed")
            self.is_distilling = False
            return

        # Gate on compiler-parseability before the user can use the schema
        validation = validate_distilled(result["schema"], result["schema_type"])
        if not validation["ok"]:
            self.distill_error = (
                "The distilled schema didn't pass validation: "
                f"{validation['error']} Try rephrasing your description."
            )
            self.is_distilling = False
            return

        self.distill_output = result["schema"]
        self.distill_schema_type = result["schema_type"]
        self.is_distilling = False

    def use_distilled_schema(self):
        """Take the distilled schema and load it into the input panel."""
        if self.distill_output:
            self.input_text = self.distill_output
            # Auto-select a matching kernel based on schema type
            type_to_kernel = {
                "sql-ddl": "sql-to-ts",
                "prisma": "prisma-to-ts",
                "json-schema": "json-schema-to-ts",
                "component-spec": "spec-to-component",
                "graphql": "graphql-to-ts",
            }
            target_kernel = type_to_kernel.get(self.distill_schema_type, "sql-to-ts")
            self.selected_kernel_id = target_kernel
            # Close distill panel
            self.show_distill = False

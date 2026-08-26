"""Valoric compiler — pure Python implementation of the compilation engine.

Deterministic: same graph + same input = same output. Always.
"""

from __future__ import annotations

# Re-exports for public API
from .types import (
    ok, err, Result, Ok, Err,
    SqlTable, SqlColumn,
    PrismaModel, PrismaField,
    GraphqlType, GraphqlField,
    ComponentProp, ComponentElement,
    ParsedInput, CompileResult,
)
from .engine import compile
from .kernels import get_kernel, get_free_kernel_ids, kernels_list

__all__ = [
    "compile", "ok", "err", "Result", "Ok", "Err",
    "SqlTable", "SqlColumn", "PrismaModel", "PrismaField",
    "GraphqlType", "GraphqlField", "ComponentProp", "ComponentElement",
    "ParsedInput", "CompileResult",
    "get_kernel", "get_free_kernel_ids", "kernels_list",
]

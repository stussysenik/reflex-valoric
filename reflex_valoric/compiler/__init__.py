"""Valoric compiler — pure Python implementation of the compilation engine.

Deterministic: same graph + same input = same output. Always.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from .engine import compile
from .kernels import get_kernel, get_free_kernel_ids, kernels_list


# ─── Result Type ─────────────────────────────────────────────────────────────

@dataclass(frozen=True)
class Ok:
    value: Any

@dataclass(frozen=True)
class Err:
    tag: str
    message: str

Result = Ok | Err


def ok(value: Any) -> Result:
    return Ok(value)


def err(tag: str, message: str) -> Result:
    return Err(tag, message)


# ─── IR Types ────────────────────────────────────────────────────────────────

@dataclass(frozen=True)
class SqlTable:
    name: str
    columns: tuple["SqlColumn", ...]
    name_cased: str | None = None

@dataclass(frozen=True)
class SqlColumn:
    name: str
    type: str
    nullable: bool
    is_primary: bool

@dataclass(frozen=True)
class PrismaModel:
    name: str
    fields: tuple["PrismaField", ...]
    name_cased: str | None = None

@dataclass(frozen=True)
class PrismaField:
    name: str
    type: str
    nullable: bool
    is_array: bool
    is_id: bool

@dataclass(frozen=True)
class GraphqlType:
    name: str
    kind: str  # "object" | "enum"
    fields: tuple["GraphqlField", ...]

@dataclass(frozen=True)
class GraphqlField:
    name: str
    type: str
    required: bool

@dataclass(frozen=True)
class ComponentProp:
    name: str
    type: str
    required: bool
    default: str | None = None

@dataclass(frozen=True)
class ComponentElement:
    type: str
    content: str | None = None
    class_name: str | None = None
    src: str | None = None
    alt: str | None = None
    items: str | None = None
    item_class: str | None = None
    condition: str | None = None


# ─── Parsed Input (discriminated union via kind field) ───────────────────────

@dataclass(frozen=True)
class ParsedInput:
    kind: str
    data: dict[str, Any] = field(default_factory=dict)


# ─── Compile Result ──────────────────────────────────────────────────────────

@dataclass(frozen=True)
class CompileResult:
    code: str
    format: str
    filename: str
    stats: dict[str, Any] = field(default_factory=dict)

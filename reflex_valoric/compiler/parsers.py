"""Input parsers — raw text → type-safe IR."""

from __future__ import annotations

import json
import re
from .types import (
    ok, err,
    SqlTable, SqlColumn,
    PrismaModel, PrismaField,
    GraphqlType, GraphqlField,
    ComponentProp, ComponentElement,
    ParsedInput,
)


def parse_sql_ddl(raw: str) -> Result:
    """Parse CREATE TABLE DDL into SqlTable IR."""
    tables: list[SqlTable] = []
    pattern = r'CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?(\w+)\s*\(([\s\S]*?)\);'
    for match in re.finditer(pattern, raw, re.IGNORECASE):
        name = match.group(1)
        body = match.group(2)
        columns = _parse_columns(body)
        tables.append(SqlTable(name=name, columns=tuple(columns)))
    return ok(ParsedInput(kind="sql-ddl", data={"tables": tables}))


def _parse_columns(body: str) -> list[SqlColumn]:
    columns: list[SqlColumn] = []
    raw_cols = _split_columns(body)
    for raw in raw_cols:
        trimmed = raw.strip()
        if not trimmed or any(trimmed.upper().startswith(k) for k in
                              ("CONSTRAINT", "PRIMARY", "FOREIGN", "UNIQUE", "INDEX")):
            continue
        parts = trimmed.split()
        if len(parts) < 2:
            continue
        col_name = parts[0]
        col_type = parts[1].rstrip(",")
        is_primary = "PRIMARY KEY" in trimmed.upper()
        nullable = not is_primary and not ("NOT" in parts and "NULL" in parts)
        columns.append(SqlColumn(name=col_name, type=col_type, nullable=nullable, is_primary=is_primary))
    return columns


def _split_columns(body: str) -> list[str]:
    result: list[str] = []
    depth = 0
    current: list[str] = []
    for char in body:
        if char == "(":
            depth += 1
        elif char == ")":
            depth -= 1
        if char == "," and depth == 0:
            result.append("".join(current).strip())
            current = []
        else:
            current.append(char)
    tail = "".join(current).strip()
    if tail:
        result.append(tail)
    return result


def parse_prisma(raw: str) -> Result:
    """Parse Prisma schema into PrismaModel IR."""
    models: list[PrismaModel] = []
    for match in re.finditer(r'model\s+(\w+)\s*\{([\s\S]*?)\}', raw):
        name = match.group(1)
        body = match.group(2)
        fields: list[PrismaField] = []
        for line in body.split("\n"):
            trimmed = line.strip()
            if not trimmed or trimmed.startswith("//") or trimmed.startswith("@@"):
                continue
            parts = trimmed.split()
            if len(parts) < 2:
                continue
            field_name = parts[0]
            field_type = parts[1]
            nullable = field_type.endswith("?")
            is_array = field_type.endswith("[]")
            is_id = "@id" in trimmed
            clean_type = field_type.rstrip("?[]")
            fields.append(PrismaField(
                name=field_name, type=clean_type,
                nullable=nullable, is_array=is_array, is_id=is_id,
            ))
        models.append(PrismaModel(name=name, fields=tuple(fields)))
    return ok(ParsedInput(kind="prisma", data={"models": models, "enums": []}))


def parse_json_schema(raw: str) -> Result:
    """Parse JSON Schema into JsonSchema IR."""
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError:
        return err("ParseError", "Invalid JSON")
    properties = parsed.get("properties", {})
    required = parsed.get("required", [])
    title = parsed.get("title", "Untitled")
    return ok(ParsedInput(kind="json-schema", data={
        "title": title, "properties": properties, "required": required,
    }))


def parse_graphql(raw: str) -> Result:
    """Parse GraphQL schema into GraphqlType IR."""
    types: list[GraphqlType] = []
    # Object types
    for match in re.finditer(r'type\s+(\w+)(?:\s+implements\s+[\w\s&]+)?\s*\{([^}]+)\}', raw):
        name = match.group(1)
        body = match.group(2)
        fields: list[GraphqlField] = []
        for line in body.split("\n"):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split(":")
            if len(parts) < 2:
                continue
            fname = parts[0].strip()
            ftype = parts[1].strip().rstrip("!")
            required = line.endswith("!")
            fields.append(GraphqlField(name=fname, type=ftype, required=required))
        types.append(GraphqlType(name=name, kind="object", fields=tuple(fields)))
    # Enum types
    for match in re.finditer(r'enum\s+(\w+)\s*\{([^}]+)\}', raw):
        name = match.group(1)
        body = match.group(2)
        enums = [GraphqlField(name=v.strip(), type=v.strip(), required=True)
                 for v in body.split() if v.strip()]
        types.append(GraphqlType(name=name, kind="enum", fields=tuple(enums)))
    return ok(ParsedInput(kind="graphql", data={"types": types}))


def parse_component_spec(raw: str) -> Result:
    """Parse component spec JSON into ComponentSpec IR."""
    try:
        spec = json.loads(raw)
    except json.JSONDecodeError:
        return err("ParseError", "Invalid JSON")
    if "name" not in spec:
        return err("ParseError", "Component spec requires a 'name' string")
    elements = spec.get("elements", [])
    if not elements:
        return err("ParseError", "Component spec requires a non-empty 'elements' array")
    allowlist = {"div", "section", "article", "header", "footer", "main",
                 "nav", "aside", "span", "p", "h1", "h2", "h3", "h4", "h5",
                 "h6", "ul", "ol", "li", "button", "a", "img", "form",
                 "input", "textarea", "select", "label", "table", "thead",
                 "tbody", "tr", "td", "th"}
    for el in elements:
        if el.get("type") not in allowlist:
            return err("ParseError", f"Unknown element type: '{el.get('type')}'")
    props = [ComponentProp(name=p["name"], type=p["type"],
                           required=p.get("required", False),
                           default=p.get("default"))
             for p in spec.get("props", [])]
    component_elements = [ComponentElement(
        type=el["type"], content=el.get("content"),
        class_name=el.get("class"), src=el.get("src"), alt=el.get("alt"),
        items=el.get("items"), item_class=el.get("itemClass"),
        condition=el.get("condition"),
    ) for el in elements]
    return ok(ParsedInput(kind="component-spec", data={
        "name": spec["name"], "props": props,
        "variant": spec.get("variant", "default"),
        "elements": component_elements,
    }))


# ─── Dispatch ────────────────────────────────────────────────────────────────

def parse_openapi(raw: str) -> Result:
    """Parse a JSON OpenAPI 3 spec into path/method IR for client generation."""
    try:
        spec = json.loads(raw)
    except json.JSONDecodeError as e:
        return err("ParseError", f"Invalid OpenAPI JSON: {e}")

    paths: list[dict] = []
    for path, path_item in (spec.get("paths") or {}).items():
        methods = []
        for method in ("get", "post", "put", "patch", "delete"):
            op = path_item.get(method)
            if not isinstance(op, dict):
                continue
            operation_id = op.get("operationId") or f"{method}{path.replace('/', '_')}"
            methods.append({"method": method.upper(), "operationId": operation_id})
        if methods:
            paths.append({"path": path, "methods": methods})

    return ok(ParsedInput(kind="openapi", data={"paths": paths}))


PARSERS = {
    "sql-ddl": parse_sql_ddl,
    "prisma": parse_prisma,
    "json-schema": parse_json_schema,
    "graphql": parse_graphql,
    "component-spec": parse_component_spec,
    "openapi": parse_openapi,
}


def parse_input(operation: str, raw: str) -> Result:
    parser = PARSERS.get(operation)
    if not parser:
        return err("ParseError", f"Unknown operation: {operation}")
    return parser(raw)

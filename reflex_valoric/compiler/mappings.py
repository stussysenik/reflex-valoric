"""Type mapping functions — pure, deterministic."""

from __future__ import annotations


# ─── SQL → target ─────────────────────────────────────────────────────────────

def sql_to_ts(sql_type: str) -> str:
    t = sql_type.upper()
    if any(t.startswith(p) for p in ("INT", "SERIAL", "BIGINT", "SMALLINT")):
        return "number"
    if any(t.startswith(p) for p in ("VARCHAR", "TEXT", "CHAR", "UUID")):
        return "string"
    if t.startswith("BOOL"):
        return "boolean"
    if any(t.startswith(p) for p in ("TIMESTAMP", "DATE", "TIME")):
        return "Date"
    if any(t.startswith(p) for p in ("FLOAT", "DOUBLE", "DECIMAL", "NUMERIC")):
        return "number"
    if t.startswith("JSON"):
        return "Record<string, unknown>"
    return "unknown"


def sql_to_zod(sql_type: str) -> str:
    t = sql_type.upper()
    if t.startswith(("INT", "SERIAL", "BIGINT")):
        return "z.number().int()"
    if t.startswith(("VARCHAR", "TEXT", "CHAR")):
        return "z.string()"
    if t.startswith("BOOL"):
        return "z.boolean()"
    if t.startswith(("TIMESTAMP", "DATE")):
        return "z.string().datetime()"
    if t.startswith(("FLOAT", "DOUBLE", "DECIMAL")):
        return "z.number()"
    if t.startswith("JSON"):
        return "z.record(z.unknown())"
    return "z.unknown()"


def sql_to_rust(sql_type: str) -> str:
    t = sql_type.upper()
    if t.startswith(("INT", "SERIAL")):
        return "i32"
    if t.startswith("BIGINT"):
        return "i64"
    if t.startswith("SMALLINT"):
        return "i16"
    if any(t.startswith(p) for p in ("VARCHAR", "TEXT", "CHAR", "UUID")):
        return "String"
    if t.startswith("BOOL"):
        return "bool"
    if t.startswith(("TIMESTAMP", "DATE")):
        return "String"
    if t.startswith(("FLOAT", "DOUBLE")):
        return "f64"
    if t.startswith(("DECIMAL", "NUMERIC")):
        return "f64"
    if t.startswith("JSON"):
        return "serde_json::Value"
    return "String"


def sql_to_go(sql_type: str) -> str:
    t = sql_type.upper()
    if t.startswith(("INT", "SERIAL")):
        return "int"
    if t.startswith("BIGINT"):
        return "int64"
    if t.startswith("SMALLINT"):
        return "int16"
    if any(t.startswith(p) for p in ("VARCHAR", "TEXT", "CHAR", "UUID")):
        return "string"
    if t.startswith("BOOL"):
        return "bool"
    if t.startswith(("TIMESTAMP", "DATE")):
        return "time.Time"
    if any(t.startswith(p) for p in ("FLOAT", "DOUBLE", "DECIMAL")):
        return "float64"
    if t.startswith("JSON"):
        return "map[string]interface{}"
    return "interface{}"


def sql_to_python(sql_type: str) -> str:
    t = sql_type.upper()
    if any(t.startswith(p) for p in ("INT", "SERIAL", "BIGINT")):
        return "int"
    if any(t.startswith(p) for p in ("VARCHAR", "TEXT", "CHAR", "UUID")):
        return "str"
    if t.startswith("BOOL"):
        return "bool"
    if t.startswith(("TIMESTAMP", "DATE")):
        return "str"
    if any(t.startswith(p) for p in ("FLOAT", "DOUBLE", "DECIMAL")):
        return "float"
    if t.startswith("JSON"):
        return "dict"
    return "str"


# ─── Prisma → target ───────────────────────────────────────────────────────────

def prisma_to_ts(prisma_type: str) -> str:
    return {
        "Int": "number", "String": "string", "Boolean": "boolean",
        "DateTime": "Date", "Float": "number", "Decimal": "number",
        "Json": "Record<string, unknown>", "BigInt": "bigint",
    }.get(prisma_type, prisma_type)


def prisma_to_zod(prisma_type: str) -> str:
    return {
        "Int": "z.number().int()", "String": "z.string()",
        "Boolean": "z.boolean()", "DateTime": "z.string().datetime()",
        "Float": "z.number()", "Decimal": "z.number()",
        "Json": "z.record(z.unknown())", "BigInt": "z.bigint()",
    }.get(prisma_type, f"z.custom<{prisma_type}>()")


def prisma_to_sql(prisma_type: str) -> str:
    return {
        "Int": "INTEGER", "String": "TEXT", "Boolean": "BOOLEAN",
        "DateTime": "TIMESTAMP", "Float": "DECIMAL", "Decimal": "DECIMAL",
        "Json": "JSONB", "BigInt": "BIGINT",
    }.get(prisma_type, "TEXT")


# ─── GraphQL → TypeScript ──────────────────────────────────────────────────────

def graphql_to_ts(gql_type: str) -> str:
    return {
        "Int": "number", "Float": "number", "String": "string",
        "Boolean": "boolean", "ID": "string",
    }.get(gql_type, gql_type)


# ─── Naming helpers ───────────────────────────────────────────────────────────

def to_pascal_case(name: str) -> str:
    parts = [p for p in name.replace("-", "_").replace(r"([A-Z])", r"_\1").split("_") if p]
    return "".join(p[0].upper() + p[1:].lower() for p in parts)


def to_snake_case(name: str) -> str:
    return name.replace("-", "_").replace(r"([A-Z])", r"_\1").lower().lstrip("_")


def to_camel_case(name: str) -> str:
    parts = [p for p in name.replace("-", "_").replace(r"([A-Z])", r"_\1").split("_") if p]
    return parts[0].lower() + "".join(p[0].upper() + p[1:].lower() for p in parts[1:])

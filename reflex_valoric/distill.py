"""Distill — natural language → structured schema via NVIDIA NIM LLM.

The "distill" intention: take a fuzzy human description and distill it into
a precise, machine-readable schema (SQL DDL, Prisma, JSON Schema, or Component Spec)
that feeds directly into the Valoric compiler pipeline.

Uses NVIDIA NIM (OpenAI-compatible API at integrate.api.nvidia.com).
Model: nvidia/nemotron-nano-12b-v2-vl — current-gen vision-language model,
medium tier (fast + cheap) with a multimodal upgrade path for
screenshot/mockup → schema later.

Prompt engineering notes (the core IP of this module):
- System prompt encodes an extraction METHOD (entities → relationships → fields → types)
  so the model follows a repeatable reasoning protocol instead of freestyling.
- Hard rules enforce parser-friendly output: boring syntax, naming conventions,
  mandatory id PKs and created_at columns.
- Each format ships a full few-shot pair (NL description → target schema) matched to
  the user's own request shape, not just a bare example schema.
- Output contract is absolute: schema only, no fences, no prose — because the result
  is piped straight into validate_distilled() → compiler parsers.
"""

from __future__ import annotations

import json
import os

import httpx

from .compiler.parsers import parse_input


# ─── NVIDIA NIM Client ────────────────────────────────────────────────────────

NVIDIA_NIM_BASE_URL = "https://integrate.api.nvidia.com/v1"
# nemotron-nano-12b-v2-vl: NVIDIA-native, vision-language, medium quality tier.
# Predecessor llama3.1-8b (Cerebras) was retired; gpt-oss-120b blocked on credits.
NVIDIA_NIM_MODEL = "nvidia/nemotron-nano-12b-v2-vl"


def _get_api_key() -> str:
    """Read NVIDIA NIM credentials from environment."""
    key = os.environ.get("NVIDIA_API_CREDENTIALS", "")
    if not key:
        raise RuntimeError(
            "NVIDIA_API_CREDENTIALS not set. Add it to .env.local to enable distill."
        )
    return key


# ─── Schema Detection ─────────────────────────────────────────────────────────

def detect_schema_type(nl_text: str) -> str:
    """Heuristic: what kind of schema is the user describing?

    Priority order matters — distinctive vocabulary wins over generic words.
    Words like "form", "page", "model", "query" appear in everyday product
    descriptions and must NOT route away from the SQL default.
    """
    text = nl_text.lower()
    # GraphQL has unmistakable markers ("type!" syntax, resolvers, gql)
    if any(w in text for w in ["graphql", "type!", "mutation", "resolver", "gql"]):
        return "graphql"
    # Prisma markers: tool name, datasource/generator blocks, @relation syntax
    if any(w in text for w in ["prisma", "datasource", "@relation", "@id"]):
        return "prisma"
    # JSON Schema markers: spec name or draft keywords
    if any(w in text for w in ["json schema", "jsonschema", "$schema", "draft-07"]):
        return "json-schema"
    # Component specs need explicit UI-engineering signals, not generic words
    # like "card"/"form"/"page" that appear in data-model descriptions too.
    if any(w in text for w in [
        "component spec", "component", "react component",
        "props", "jsx", "tsx",
    ]):
        return "component-spec"
    # Default to SQL DDL — most common case by far
    return "sql-ddl"


# ─── Prompt Engineering ───────────────────────────────────────────────────────

DISTILL_SYSTEM_PROMPT = """\
You are Valoric Distill, a senior data architect. You convert natural-language \
product descriptions into precise, machine-parseable schemas consumed by a \
deterministic code generator. Your output is parsed by software, never read by humans.

## Method — follow in order
1. EXTRACT ENTITIES: identify the nouns representing stored things (users, posts, \
orders). Ignore UI chrome, pages, and actions unless the request is explicitly a \
UI component spec.
2. RESOLVE RELATIONSHIPS: classify each pair as one-to-one, one-to-many, or \
many-to-many. Many-to-many requires a join table named after both entities \
(e.g., post_tags) with two foreign keys and a composite unique constraint.
3. DERIVE FIELDS: every entity gets a stable primary key (`id`) plus its meaningful \
scalar fields. Foreign keys are named <entity_singular>_id.
4. CHOOSE TYPES conservatively: VARCHAR(255) for names/emails/slugs, TEXT for prose, \
INTEGER for counts, BIGINT for money stored in cents, BOOLEAN for flags, TIMESTAMP \
for instants, SERIAL for auto-incrementing ids.
5. EMIT ONLY THE SCHEMA in the requested format. No prose before or after. No \
markdown fences. No comments inside the schema.

## Hard rules
- Output MUST parse correctly on the first attempt by a strict parser. Prefer \
boring, standard syntax over clever features.
- Table/model names: lowercase plural snake_case (users, blog_posts). Column/field \
names: lowercase singular snake_case.
- Every table includes `id` as primary key and `created_at` TIMESTAMP NOT NULL \
DEFAULT CURRENT_TIMESTAMP, unless the requested format has no notion of these.
- Ambiguity policy: choose the most conventional interpretation of the description. \
Never ask questions, never emit TODO/placeholder values, never invent requirements \
that were not stated or strongly implied.
"""


def _build_prompt(nl_text: str, schema_type: str) -> str:
    """Build the user prompt: extraction checklist + full few-shot pair.

    The few-shot shows a COMPLETE natural-language description mapped to the
    exact expected output format — teaching extraction and encoding together,
    which measurably outperforms showing only a bare example schema.
    """
    format_hints = {
        "sql-ddl": (
            "Output standard PostgreSQL-flavored SQL DDL (CREATE TABLE statements).\n"
            "Example task:\n"
            'Description: "A store with customers who place orders; each order '
            'belongs to a customer and contains line items referencing products."\n'
            "Expected output:\n"
            "CREATE TABLE customers (\n"
            "  id SERIAL PRIMARY KEY,\n"
            "  email VARCHAR(255) NOT NULL,\n"
            "  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP\n"
            ");\n"
            "CREATE TABLE orders (\n"
            "  id SERIAL PRIMARY KEY,\n"
            "  customer_id INTEGER NOT NULL REFERENCES customers(id),\n"
            "  status VARCHAR(50) NOT NULL,\n"
            "  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP\n"
            ");\n"
            "CREATE TABLE products (\n"
            "  id SERIAL PRIMARY KEY,\n"
            "  name VARCHAR(255) NOT NULL,\n"
            "  price_cents BIGINT NOT NULL,\n"
            "  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP\n"
            ");\n"
            "CREATE TABLE order_items (\n"
            "  id SERIAL PRIMARY KEY,\n"
            "  order_id INTEGER NOT NULL REFERENCES orders(id),\n"
            "  product_id INTEGER NOT NULL REFERENCES products(id),\n"
            "  quantity INTEGER NOT NULL\n"
            ");"
        ),
        "prisma": (
            "Output a Prisma schema file (model blocks; include generator/datasource "
            "only if relations require them).\n"
            "Example task:\n"
            'Description: "A blog where authors write posts and each post can have '
            'comments from readers."\n'
            "Expected output:\n"
            "model Author {\n"
            "  id    Int    @id @default(autoincrement())\n"
            "  email String @unique\n"
            "  posts Post[]\n"
            "}\n"
            "model Post {\n"
            "  id       Int       @id @default(autoincrement())\n"
            "  author   Author    @relation(fields: [authorId], references: [id])\n"
            "  authorId Int\n"
            "  title    String\n"
            "  body     String\n"
            "  comments Comment[]\n"
            "}\n"
            "model Comment {\n"
            "  id       Int      @id @default(autoincrement())\n"
            "  post     Post     @relation(fields: [postId], references: [id])\n"
            "  postId   Int\n"
            "  body     String\n"
            "  createdAt DateTime @default(now())\n"
            "}"
        ),
        "json-schema": (
            "Output JSON Schema draft-07 with title, type, required, properties.\n"
            "Example task:\n"
            'Description: "Validate sign-up payloads containing an email, a display '
            'name, an age, and an optional newsletter flag."\n'
            "Expected output:\n"
            "{\n"
            '  "$schema": "http://json-schema.org/draft-07/schema#",\n'
            '  "title": "SignUp",\n'
            '  "type": "object",\n'
            '  "required": ["email", "displayName", "age"],\n'
            '  "properties": {\n'
            '    "email": { "type": "string", "format": "email" },\n'
            '    "displayName": { "type": "string" },\n'
            '    "age": { "type": "integer", "minimum": 0 },\n'
            '    "newsletter": { "type": "boolean" }\n'
            "  }\n"
            "}"
        ),
        "component-spec": (
            "Output Component Spec JSON with name, props (name/type/required/default), "
            "variant, and elements (type/content/class).\n"
            "Example task:\n"
            'Description: "A React component showing a pricing plan card with a title, '
            'a monthly price, a feature list, and a call-to-action button."\n'
            "Expected output:\n"
            "{\n"
            '  "name": "PricingCard",\n'
            '  "props": [\n'
            '    { "name": "title", "type": "string", "required": true },\n'
            '    { "name": "price", "type": "string", "required": true },\n'
            '    { "name": "features", "type": "string[]", "required": true }\n'
            "  ],\n"
            '  "variant": "card",\n'
            '  "elements": [\n'
            '    { "type": "h3", "content": "{{title}}", "class": "text-xl font-bold" },\n'
            '    { "type": "p", "content": "{{price}}", "class": "text-3xl font-extrabold" },\n'
            '    { "type": "ul", "items": "{{features}}", "class": "mt-4 space-y-2" },\n'
            '    { "type": "button", "content": "Get Started", "class": "w-full mt-6" }\n'
            "  ]\n"
            "}"
        ),
        "graphql": (
            "Output GraphQL type definitions (object types with fields; use ID!, "
            "String!, Int! non-null markers).\n"
            "Example task:\n"
            'Description: "A movie database: movies have directors, and each movie '
            'can be reviewed by many users."\n'
            "Expected output:\n"
            "type Director {\n"
            "  id: ID!\n"
            "  name: String!\n"
            "  movies: [Movie!]!\n"
            "}\n"
            "type Movie {\n"
            "  id: ID!\n"
            "  title: String!\n"
            "  director: Director!\n"
            "  reviews: [Review!]!\n"
            "}\n"
            "type Review {\n"
            "  id: ID!\n"
            "  rating: Int!\n"
            "  comment: String\n"
            "}"
        ),
    }
    hint = format_hints.get(schema_type, format_hints["sql-ddl"])
    return (
        f"Convert this description into {schema_type} format.\n\n"
        f"Apply the Method: extract entities, resolve relationships, derive fields, "
        f"choose conservative types.\n\n"
        f"Description:\n{nl_text}\n\n"
        f"{hint}\n\n"
        f"Output ONLY the raw {schema_type} schema now — no fences, no explanation:"
    )


# ─── Main Distill Function ────────────────────────────────────────────────────

def distill(nl_text: str, schema_type: str | None = None) -> dict:
    """Distill natural language into a structured schema.

    Args:
        nl_text: Natural language description of the data model / component.
        schema_type: Force a specific output format. If None, auto-detect.

    Returns:
        {
            "ok": True,
            "schema": "<raw schema text>",
            "schema_type": "sql-ddl" | "prisma" | "json-schema" | "component-spec" | "graphql",
        }
        or
        {
            "ok": False,
            "error": "<error message>",
        }
    """
    if not nl_text.strip():
        return {"ok": False, "error": "Input is empty. Describe what you want to build."}

    # Detect schema type if not specified
    if schema_type is None:
        schema_type = detect_schema_type(nl_text)

    try:
        api_key = _get_api_key()
    except RuntimeError as e:
        return {"ok": False, "error": str(e)}

    # Build prompt
    user_prompt = _build_prompt(nl_text, schema_type)

    # Call NVIDIA NIM API
    try:
        response = httpx.post(
            f"{NVIDIA_NIM_BASE_URL}/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": NVIDIA_NIM_MODEL,
                "messages": [
                    {"role": "system", "content": DISTILL_SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt},
                ],
                "temperature": 0.1,
                # Schemas are short; capping tokens keeps NIM latency ~30s
                "max_tokens": 1024,
            },
            # nemotron-nano-12b-v2-vl is slower than text-only NIM models
            timeout=90.0,
        )
        response.raise_for_status()
    except httpx.HTTPStatusError as e:
        status = e.response.status_code
        hints = {
            401: "check NVIDIA_API_CREDENTIALS in .env.local",
            402: "NVIDIA account is out of credits — check build.nvidia.com billing",
            403: "credential not authorized for this model",
            404: "model no longer served by NVIDIA NIM — update NVIDIA_NIM_MODEL",
            429: "rate limited — retry shortly",
        }
        hint = hints.get(status)
        return {
            "ok": False,
            "error": f"NVIDIA NIM API error {status}" + (f" — {hint}" if hint else ""),
        }
    except httpx.RequestError as e:
        return {"ok": False, "error": f"Network error: {str(e)}"}

    # Parse response
    try:
        data = response.json()
        schema_text = data["choices"][0]["message"]["content"].strip()
    except (KeyError, IndexError, json.JSONDecodeError) as e:
        return {"ok": False, "error": f"Failed to parse LLM response: {str(e)}"}

    # Strip markdown fences if present
    schema_text = _strip_fences(schema_text)

    return {
        "ok": True,
        "schema": schema_text,
        "schema_type": schema_type,
    }


def _strip_fences(text: str) -> str:
    """Remove markdown code fences from LLM output."""
    text = text.strip()
    if text.startswith("```"):
        lines = text.split("\n")
        # Remove first line (```language) and last line (```)
        if lines[-1].strip() == "```":
            lines = lines[1:-1]
        else:
            lines = lines[1:]
        text = "\n".join(lines).strip()
    return text


# ─── Validate Distilled Schema ────────────────────────────────────────────────

def validate_distilled(schema_text: str, schema_type: str) -> dict:
    """Validate that a distilled schema is parseable by the compiler."""
    op_map = {
        "sql-ddl": "sql-ddl",
        "prisma": "prisma",
        "json-schema": "json-schema",
        "component-spec": "component-spec",
        "graphql": "graphql",
    }
    operation = op_map.get(schema_type)
    if not operation:
        return {"ok": False, "error": f"Unknown schema type: {schema_type}"}

    result = parse_input(operation, schema_text)
    if hasattr(result, "tag"):  # Err
        return {"ok": False, "error": result.message}
    return {"ok": True}

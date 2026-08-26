"""Kernel (pipeline) definitions — the products users choose from."""

from __future__ import annotations

from typing import Any


# ─── Helper to build graphs ──────────────────────────────────────────────────

def _node(nid: str, kind: str, operation: str, **kwargs) -> dict[str, Any]:
    return {"id": nid, "kind": kind, "operation": operation, "config": kwargs}


def _edge(src: str, tgt: str) -> dict[str, str]:
    return {"source": src, "target": tgt}


def _graph(name: str, nodes: list[dict], edges: list[dict]) -> dict[str, Any]:
    return {"name": name, "nodes": nodes, "edges": edges}


# ─── Kernels ─────────────────────────────────────────────────────────────────

KERNELS: list[dict[str, Any]] = [
    {
        "id": "sql-to-ts",
        "name": "SQL → TypeScript",
        "description": "Paste CREATE TABLE DDL. Get typed interfaces for every table.",
        "category": "database",
        "pricing": {"kind": "free"},
        "inputHint": "Paste CREATE TABLE DDL statements...",
        "exampleInput": (
            "CREATE TABLE users (\n"
            "  id SERIAL PRIMARY KEY,\n"
            "  email VARCHAR(255) NOT NULL,\n"
            "  name TEXT,\n"
            "  created_at TIMESTAMP NOT NULL\n"
            ");\n\n"
            "CREATE TABLE posts (\n"
            "  id SERIAL PRIMARY KEY,\n"
            "  title VARCHAR(500) NOT NULL,\n"
            "  body TEXT,\n"
            "  author_id INTEGER NOT NULL,\n"
            "  published BOOLEAN DEFAULT FALSE\n"
            ");"
        ),
        "graph": _graph("SQL → TypeScript", [
            _node("in-1", "input", "sql-ddl", label="SQL DDL Input"),
            _node("proc-1", "process", "validate", label="Validate Schema"),
            _node("out-1", "output", "typescript", label="TS Output", filename="db-types.ts"),
        ], [
            _edge("in-1", "proc-1"),
            _edge("proc-1", "out-1"),
        ]),
    },
    {
        "id": "sql-to-zod",
        "name": "SQL → Zod",
        "description": "Generate Zod schemas from SQL DDL for runtime validation.",
        "category": "database",
        "pricing": {"kind": "paid", "priceCents": 299},
        "inputHint": "Paste CREATE TABLE DDL statements...",
        "exampleInput": (
            "CREATE TABLE products (\n"
            "  id SERIAL PRIMARY KEY,\n"
            "  name VARCHAR(255) NOT NULL,\n"
            "  price DECIMAL(10,2) NOT NULL,\n"
            "  description TEXT,\n"
            "  in_stock BOOLEAN DEFAULT TRUE\n"
            ");"
        ),
        "graph": _graph("SQL → Zod", [
            _node("in-1", "input", "sql-ddl", label="SQL DDL Input"),
            _node("proc-1", "process", "validate", label="Validate Schema"),
            _node("out-1", "output", "zod", label="Zod Output", filename="schemas.ts"),
        ], [
            _edge("in-1", "proc-1"),
            _edge("proc-1", "out-1"),
        ]),
    },
    {
        "id": "prisma-to-ts",
        "name": "Prisma → TypeScript",
        "description": "Convert Prisma schema to standalone TypeScript interfaces.",
        "category": "database",
        "pricing": {"kind": "free"},
        "inputHint": "Paste your Prisma schema...",
        "exampleInput": (
            "model User {\n"
            "  id    Int    @id @default(autoincrement())\n"
            "  email String @unique\n"
            "  name  String?\n"
            "  posts Post[]\n"
            "}\n\n"
            "model Post {\n"
            "  id       Int     @id @default(autoincrement())\n"
            "  title    String\n"
            "  body     String?\n"
            "  author   User    @relation(fields: [authorId], references: [id])\n"
            "  authorId Int\n"
            "}"
        ),
        "graph": _graph("Prisma → TypeScript", [
            _node("in-1", "input", "prisma", label="Prisma Schema Input"),
            _node("proc-1", "process", "transform", label="Transform Types", convention="pascalCase"),
            _node("out-1", "output", "typescript", label="TS Output", filename="prisma-types.ts"),
        ], [
            _edge("in-1", "proc-1"),
            _edge("proc-1", "out-1"),
        ]),
    },
    {
        "id": "prisma-to-zod",
        "name": "Prisma → Zod",
        "description": "Generate Zod schemas that match your Prisma models.",
        "category": "database",
        "pricing": {"kind": "paid", "priceCents": 299},
        "inputHint": "Paste your Prisma schema...",
        "exampleInput": (
            "model User {\n"
            "  id    Int    @id @default(autoincrement())\n"
            "  email String @unique\n"
            "  name  String?\n"
            "  role  String @default(\"user\")\n"
            "}"
        ),
        "graph": _graph("Prisma → Zod", [
            _node("in-1", "input", "prisma", label="Prisma Schema Input"),
            _node("proc-1", "process", "transform", label="Transform Types", convention="pascalCase"),
            _node("out-1", "output", "zod", label="Zod Output", filename="prisma-schemas.ts"),
        ], [
            _edge("in-1", "proc-1"),
            _edge("proc-1", "out-1"),
        ]),
    },
    {
        "id": "json-schema-to-ts",
        "name": "JSON Schema → TypeScript",
        "description": "Paste a JSON Schema. Get a fully typed TypeScript interface.",
        "category": "schema",
        "pricing": {"kind": "free"},
        "inputHint": "Paste your JSON Schema...",
        "exampleInput": (
            '{\n'
            '  "title": "User",\n'
            '  "type": "object",\n'
            '  "required": ["id", "email"],\n'
            '  "properties": {\n'
            '    "id": { "type": "integer" },\n'
            '    "email": { "type": "string" },\n'
            '    "name": { "type": "string" },\n'
            '    "age": { "type": "number" },\n'
            '    "isActive": { "type": "boolean" },\n'
            '    "tags": { "type": "array", "items": { "type": "string" } }\n'
            '  }\n'
            '}'
        ),
        "graph": _graph("JSON Schema → TypeScript", [
            _node("in-1", "input", "json-schema", label="JSON Schema Input"),
            _node("proc-1", "process", "optimize", label="Optimize Types"),
            _node("out-1", "output", "typescript", label="TS Output", filename="schema-types.ts"),
        ], [
            _edge("in-1", "proc-1"),
            _edge("proc-1", "out-1"),
        ]),
    },
    {
        "id": "graphql-to-ts",
        "name": "GraphQL → TypeScript",
        "description": "Paste your GraphQL schema. Get TypeScript types for every type.",
        "category": "types",
        "pricing": {"kind": "paid", "priceCents": 499},
        "inputHint": "Paste your GraphQL type definitions...",
        "exampleInput": (
            "type User {\n"
            "  id: ID!\n"
            "  email: String!\n"
            "  name: String\n"
            "  role: Role!\n"
            "  posts: [Post!]!\n"
            "}\n\n"
            "type Post {\n"
            "  id: ID!\n"
            "  title: String!\n"
            "  body: String\n"
            "  author: User!\n"
            "}\n\n"
            "enum Role {\n"
            "  ADMIN\n"
            "  EDITOR\n"
            "  VIEWER\n"
            "}"
        ),
        "graph": _graph("GraphQL → TypeScript", [
            _node("in-1", "input", "graphql", label="GraphQL Schema Input"),
            _node("proc-1", "process", "validate", label="Validate Schema"),
            _node("out-1", "output", "typescript", label="TS Output", filename="graphql-types.ts"),
        ], [
            _edge("in-1", "proc-1"),
            _edge("proc-1", "out-1"),
        ]),
    },
    {
        "id": "openapi-to-client",
        "name": "OpenAPI → API Client",
        "description": "Paste an OpenAPI 3.x spec. Get a typed API client.",
        "category": "api",
        "pricing": {"kind": "paid", "priceCents": 999},
        "inputHint": "Paste your OpenAPI 3.x JSON spec...",
        "exampleInput": (
            '{\n'
            '  "openapi": "3.0.0",\n'
            '  "info": { "title": "Pet Store API", "version": "1.0.0" },\n'
            '  "paths": {\n'
            '    "/pets": {\n'
            '      "get": { "operationId": "listPets", "summary": "List all pets" },\n'
            '      "post": { "operationId": "createPet", "summary": "Create a pet" }\n'
            '    }\n'
            '  },\n'
            '  "components": {\n'
            '    "schemas": {\n'
            '      "Pet": {\n'
            '        "type": "object",\n'
            '        "required": ["id", "name"],\n'
            '        "properties": {\n'
            '          "id": { "type": "integer" },\n'
            '          "name": { "type": "string" }\n'
            '        }\n'
            '      }\n'
            '    }\n'
            '  }\n'
            '}'
        ),
        "graph": _graph("OpenAPI → API Client", [
            _node("in-1", "input", "openapi", label="OpenAPI Spec Input"),
            _node("proc-1", "process", "validate", label="Validate Spec"),
            _node("out-1", "output", "api-client", label="API Client Output", filename="api-client.ts"),
        ], [
            _edge("in-1", "proc-1"),
            _edge("proc-1", "out-1"),
        ]),
    },
    {
        "id": "prisma-to-hooks",
        "name": "Prisma → React Hooks",
        "description": "Generate React data-fetching hooks for every Prisma model.",
        "category": "database",
        "pricing": {"kind": "paid", "priceCents": 799},
        "inputHint": "Paste your Prisma schema...",
        "exampleInput": (
            "model User {\n"
            "  id    Int    @id @default(autoincrement())\n"
            "  email String @unique\n"
            "  name  String?\n"
            "  posts Post[]\n"
            "}\n\n"
            "model Post {\n"
            "  id       Int     @id @default(autoincrement())\n"
            "  title    String\n"
            "  authorId Int\n"
            "}"
        ),
        "graph": _graph("Prisma → React Hooks", [
            _node("in-1", "input", "prisma", label="Prisma Schema Input"),
            _node("proc-1", "process", "transform", label="Transform Types", convention="camelCase"),
            _node("out-1", "output", "react-hooks", label="React Hooks Output", filename="hooks.ts"),
        ], [
            _edge("in-1", "proc-1"),
            _edge("proc-1", "out-1"),
        ]),
    },
    {
        "id": "sql-to-python",
        "name": "SQL → Python",
        "description": "Generate Python dataclasses from SQL DDL.",
        "category": "database",
        "pricing": {"kind": "paid", "priceCents": 499},
        "inputHint": "Paste CREATE TABLE DDL statements...",
        "exampleInput": (
            "CREATE TABLE users (\n"
            "  id SERIAL PRIMARY KEY,\n"
            "  email VARCHAR(255) NOT NULL,\n"
            "  name TEXT,\n"
            "  created_at TIMESTAMP NOT NULL\n"
            ");"
        ),
        "graph": _graph("SQL → Python", [
            _node("in-1", "input", "sql-ddl", label="SQL DDL Input"),
            _node("proc-1", "process", "validate", label="Validate Schema"),
            _node("out-1", "output", "python", label="Python Output", filename="models.py"),
        ], [
            _edge("in-1", "proc-1"),
            _edge("proc-1", "out-1"),
        ]),
    },
    {
        "id": "sql-to-rust",
        "name": "SQL → Rust",
        "description": "Generate Rust structs from SQL DDL with serde support.",
        "category": "database",
        "pricing": {"kind": "paid", "priceCents": 499},
        "inputHint": "Paste CREATE TABLE DDL statements...",
        "exampleInput": (
            "CREATE TABLE users (\n"
            "  id SERIAL PRIMARY KEY,\n"
            "  email VARCHAR(255) NOT NULL,\n"
            "  name TEXT,\n"
            "  created_at TIMESTAMP NOT NULL\n"
            ");"
        ),
        "graph": _graph("SQL → Rust", [
            _node("in-1", "input", "sql-ddl", label="SQL DDL Input"),
            _node("proc-1", "process", "validate", label="Validate Schema"),
            _node("out-1", "output", "rust", label="Rust Output", filename="models.rs"),
        ], [
            _edge("in-1", "proc-1"),
            _edge("proc-1", "out-1"),
        ]),
    },
    {
        "id": "sql-to-go",
        "name": "SQL → Go",
        "description": "Generate Go structs from SQL DDL with JSON tags.",
        "category": "database",
        "pricing": {"kind": "paid", "priceCents": 499},
        "inputHint": "Paste CREATE TABLE DDL statements...",
        "exampleInput": (
            "CREATE TABLE users (\n"
            "  id SERIAL PRIMARY KEY,\n"
            "  email VARCHAR(255) NOT NULL,\n"
            "  name TEXT,\n"
            "  created_at TIMESTAMP NOT NULL\n"
            ");"
        ),
        "graph": _graph("SQL → Go", [
            _node("in-1", "input", "sql-ddl", label="SQL DDL Input"),
            _node("proc-1", "process", "validate", label="Validate Schema"),
            _node("out-1", "output", "go", label="Go Output", filename="models.go"),
        ], [
            _edge("in-1", "proc-1"),
            _edge("proc-1", "out-1"),
        ]),
    },
    {
        "id": "spec-to-nextjs",
        "name": "Component Spec → Next.js App",
        "description": "Paste a JSON component spec. Get a complete Next.js client component.",
        "category": "schema",
        "pricing": {"kind": "paid", "priceCents": 999},
        "inputHint": "Paste your component spec JSON...",
        "exampleInput": (
            '{\n'
            '  "name": "PricingCard",\n'
            '  "props": [\n'
            '    { "name": "title", "type": "string", "required": true },\n'
            '    { "name": "price", "type": "string", "required": true },\n'
            '    { "name": "features", "type": "string[]", "required": true },\n'
            '    { "name": "highlighted", "type": "boolean", "required": false, "default": "false" }\n'
            '  ],\n'
            '  "variant": "card",\n'
            '  "elements": [\n'
            '    { "type": "h3", "content": "{{title}}", "class": "text-xl font-bold" },\n'
            '    { "type": "p", "content": "{{price}}", "class": "text-3xl font-extrabold" },\n'
            '    {\n'
            '      "type": "ul",\n'
            '      "items": "{{features}}",\n'
            '      "itemClass": "flex items-center gap-2 text-sm text-muted-foreground",\n'
            '      "class": "space-y-3"\n'
            '    },\n'
            '    { "type": "button", "content": "Get Started", "class": "w-full mt-6" }\n'
            '  ]\n'
            '}'
        ),
        "graph": _graph("Component Spec → Next.js", [
            _node("in-1", "input", "component-spec", label="Component Spec"),
            _node("proc-1", "process", "validate-component", label="Validate Spec"),
            _node("proc-2", "process", "transform", label="Transform to IR", convention="pascalCase"),
            _node("out-1", "output", "nextjs-app", label="Next.js App", filename="page.tsx"),
        ], [
            _edge("in-1", "proc-1"),
            _edge("proc-1", "proc-2"),
            _edge("proc-2", "out-1"),
        ]),
    },
    {
        "id": "spec-to-reflex",
        "name": "Component Spec → Reflex App",
        "description": "Paste a JSON component spec. Get a Reflex (Python) component.",
        "category": "schema",
        "pricing": {"kind": "paid", "priceCents": 999},
        "inputHint": "Paste your component spec JSON...",
        "exampleInput": (
            '{\n'
            '  "name": "PricingCard",\n'
            '  "props": [\n'
            '    { "name": "title", "type": "string", "required": true },\n'
            '    { "name": "price", "type": "string", "required": true },\n'
            '    { "name": "features", "type": "string[]", "required": true }\n'
            '  ],\n'
            '  "variant": "card",\n'
            '  "elements": [\n'
            '    { "type": "h3", "content": "{{title}}", "class": "text-xl font-bold" },\n'
            '    { "type": "p", "content": "{{price}}", "class": "text-3xl font-extrabold" },\n'
            '    { "type": "button", "content": "Get Started", "class": "w-full mt-6" }\n'
            '  ]\n'
            '}'
        ),
        "graph": _graph("Component Spec → Reflex", [
            _node("in-1", "input", "component-spec", label="Component Spec"),
            _node("proc-1", "process", "validate-component", label="Validate Spec"),
            _node("proc-2", "process", "transform", label="Transform to IR", convention="pascalCase"),
            _node("out-1", "output", "reflex-app", label="Reflex App", filename="component.py"),
        ], [
            _edge("in-1", "proc-1"),
            _edge("proc-1", "proc-2"),
            _edge("proc-2", "out-1"),
        ]),
    },
    {
        "id": "spec-to-fastapi",
        "name": "Component Spec → FastAPI Router",
        "description": "Paste a JSON spec. Get a typed FastAPI router with Pydantic models.",
        "category": "schema",
        "pricing": {"kind": "paid", "priceCents": 999},
        "inputHint": "Paste your component spec JSON...",
        "exampleInput": (
            '{\n'
            '  "name": "Task",\n'
            '  "props": [\n'
            '    { "name": "title", "type": "string", "required": true },\n'
            '    { "name": "completed", "type": "boolean", "required": false, "default": "false" },\n'
            '    { "name": "priority", "type": "integer", "required": false, "default": "0" }\n'
            '  ],\n'
            '  "variant": "api",\n'
            '  "elements": [\n'
            '    { "type": "h2", "content": "{{title}}", "class": "text-xl font-bold" },\n'
            '    { "type": "p", "content": "Priority: {{priority}}", "class": "text-sm text-gray-500" },\n'
            '    { "type": "button", "content": "Save task", "class": "mt-4 rounded-md bg-indigo-600 px-4 py-2 text-white" }\n'
            '  ]\n'
            '}'
        ),
        "graph": _graph("Component Spec → FastAPI", [
            _node("in-1", "input", "component-spec", label="Component Spec"),
            _node("proc-1", "process", "validate-component", label="Validate Spec"),
            _node("proc-2", "process", "transform", label="Transform to IR", convention="pascalCase"),
            _node("out-1", "output", "fastapi-app", label="FastAPI Router", filename="tasks_router.py"),
        ], [
            _edge("in-1", "proc-1"),
            _edge("proc-1", "proc-2"),
            _edge("proc-2", "out-1"),
        ]),
    },
    {
        "id": "spec-to-component",
        "name": "Component Spec → React",
        "description": "Paste a JSON spec. Get a production-ready React component.",
        "category": "schema",
        "pricing": {"kind": "paid", "priceCents": 999},
        "inputHint": "Paste your component spec JSON...",
        "exampleInput": (
            '{\n'
            '  "name": "PricingCard",\n'
            '  "props": [\n'
            '    { "name": "title", "type": "string", "required": true },\n'
            '    { "name": "price", "type": "string", "required": true },\n'
            '    { "name": "features", "type": "string[]", "required": true },\n'
            '    { "name": "highlighted", "type": "boolean", "required": false, "default": "false" }\n'
            '  ],\n'
            '  "variant": "card",\n'
            '  "elements": [\n'
            '    { "type": "h3", "content": "{{title}}", "class": "text-xl font-bold" },\n'
            '    { "type": "p", "content": "{{price}}", "class": "text-3xl font-extrabold" },\n'
            '    {\n'
            '      "type": "ul",\n'
            '      "items": "{{features}}",\n'
            '      "itemClass": "flex items-center gap-2 text-sm text-muted-foreground",\n'
            '      "class": "space-y-3"\n'
            '    },\n'
            '    { "type": "button", "content": "Get Started", "class": "w-full mt-6" }\n'
            '  ]\n'
            '}'
        ),
        "graph": _graph("Component Spec → React", [
            _node("in-1", "input", "component-spec", label="Component Spec"),
            _node("proc-1", "process", "validate-component", label="Validate Spec"),
            _node("proc-2", "process", "transform", label="Transform to IR", convention="pascalCase"),
            _node("out-1", "output", "react-component", label="React Component", filename="Component.tsx"),
        ], [
            _edge("in-1", "proc-1"),
            _edge("proc-1", "proc-2"),
            _edge("proc-2", "out-1"),
        ]),
    },
]


# ─── Lookup ───────────────────────────────────────────────────────────────────

def get_kernel(kernel_id: str) -> dict[str, Any] | None:
    return next((k for k in KERNELS if k["id"] == kernel_id), None)


def get_free_kernel_ids() -> list[str]:
    return [k["id"] for k in KERNELS if k["pricing"]["kind"] == "free"]


def kernels_list() -> list[dict[str, Any]]:
    return list(KERNELS)

# AGENTS.md — Valoric (Reflex)

## What This Is

Valoric is a **schema→code generation platform** built with [Reflex](https://reflex.dev).
Users pick a **kernel** (a transformation pipeline), paste a schema/spec, and get typed
code out. The compiler is deterministic — same kernel + same input = same output, always.

## Architecture

```
reflex_valoric/
├── state.py          # Reflex State — reactive UI state + actions
├── ui.py             # UI components — header, kernel selector, I/O panels
├── export.py         # Client-side file download helper
├── compiler/
│   ├── __init__.py   # IR types, Result type
│   ├── parsers.py    # Input parsers (SQL, Prisma, JSON Schema, GraphQL, component-spec)
│   ├── output.py     # Output generators (TypeScript, Zod, Rust, Go, Python, React)
│   ├── mappings.py   # Pure type-mapping functions (SQL→TS, SQL→Zod, etc.)
│   ├── kernels.py    # 12 kernel/pipeline definitions (the products)
│   └── engine.py     # Compile engine — topological sort + pipeline execution
└── reflex_valoric.py  # App entry point
```

## Key Principles

- **Deterministic compiler.** No I/O, no randomness. Same graph + same input = same output.
- **Client-side only.** No backend. Free tier tracked in localStorage.
- **Minimal.** Every line earns its keep. No speculative abstraction.
- **IR-first.** All parsing produces typed IR. All generation consumes typed IR.

## Kernel = Pipeline

Each kernel is a pre-built DAG: Input Node → Process Node → Output Node.
The UI says "kernel"; the compiler says "pipeline". Same thing.

## Running

```bash
python -m reflex run
```

## Tech Stack

- **Reflex** (Python web framework) — frontend + backend in Python
- **Tailwind CSS v4** — styling via Reflex's TailwindV4Plugin
- No TypeScript, no JavaScript, no Node.js — pure Python.

# OpenSpecs — Valoric

Architecture decision records and feature specifications for the Valoric platform.

## What This Is

Each file is a self-contained spec that describes:
- **What** the feature/system is
- **Why** it exists (motivation)
- **How** it's implemented (architecture)
- **What's next** (future work)

## How to Read

Start with the specs that match your task:

| If you're working on... | Read |
|-------------------------|------|
| UI components, styling | `001-atomic-design-system.md` |
| Landing page, marketing | `002-landing-vs-product-differentiation.md` |
| AI features, NL input | `003-distill-nl-to-schema.md` |
| LLM integration, Cerebras | `004-generation-algorithm-cerebras.md` |
| New pages, new features | `005-future-frontend-expansion.md` |

## Spec Status

| # | Title | Status |
|---|-------|--------|
| 001 | Atomic Design Component System | ✅ Implemented |
| 002 | Landing vs Product Differentiation | ✅ Implemented |
| 003 | Distill — NL → Schema | ✅ Implemented — provider is **NVIDIA NIM** (`nvidia/nemotron-nano-12b-v2-vl`, vision-language); full NL→schema→code loop E2E-verified in browser |
| 004 | Generation Algorithm (NVIDIA NIM) | ✅ Implemented — `validate_distilled` wired into `run_distill`; `env_file=".env.local"` loads credentials into backend; pytest suite incl. live test (`pytest -m live`) |
| 005 | Future Frontend Expansion | 📋 Architecture defined, Ready for implementation |

## How to Add a Spec

1. Create `openspecs/NNN-title.md` (next number)
2. Use the existing format: Summary, Motivation, Solution, Implementation, Future
3. Update this README with the new entry
4. Link it from relevant code comments

## Principles

- **Specs are read more than written** — optimize for clarity
- **Every spec has a status** — implemented, pending, or archived
- **Specs are additive** — don't rewrite history, add new specs for changes
- **Code is the source of truth** — specs describe intent, code describes behavior

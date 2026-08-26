# Spec: Distill — Natural Language → Structured Schema

**Status:** Implemented (core), Pending (API integration live test)
**Created:** 2026-08-26

## Summary

Add an AI-powered "Distill" feature that converts plain-English descriptions into structured schemas (SQL DDL, Prisma, JSON Schema, Component Spec, GraphQL) that feed directly into the Valoric compiler pipeline. Powered by Cerebras API for fast LLM inference.

## Motivation

The core Valoric product requires users to already have a structured schema (SQL DDL, Prisma, etc.). But many users start with an idea, not a schema. The "distill" intention bridges this gap:

**Before:** Idea → (manual step) → Schema → Compiler → Code
**After:** Idea → Distill → Schema → Compiler → Code

This makes Valoric a true "from idea to code" platform, not just a "from schema to code" tool.

## Architecture

```
User types NL description
        ↓
distill() called (server-side via Reflex state)
        ↓
detect_schema_type() — heuristic to determine output format
        ↓
_build_prompt() — constructs system + user prompt for LLM
        ↓
Cerebras API call (OpenAI-compatible, /v1/chat/completions)
        ↓
_strip_fences() — clean markdown from LLM output
        ↓
Return {ok, schema, schema_type}
        ↓
User clicks "Use this schema →"
        ↓
Schema loaded into input panel + kernel auto-selected
        ↓
User clicks "Generate" → compiler pipeline runs
```

## Module: `reflex_valoric/distill.py`

### Key Functions

| Function | Purpose |
|----------|---------|
| `distill(nl_text, schema_type?)` | Main entry — NL → structured schema |
| `detect_schema_type(nl_text)` | Heuristic: component-spec, graphql, prisma, json-schema, sql-ddl |
| `_build_prompt(nl_text, schema_type)` | Constructs LLM prompt with format-specific examples |
| `_strip_fences(text)` | Removes markdown code fences from LLM output |
| `validate_distilled(schema_text, schema_type)` | Validates output is parseable by compiler |
| `_get_api_key()` | Reads CEREBRAS_API_KEY from environment |

### Schema Type Detection

Heuristic keyword matching:
- "component", "button", "card", "UI", "React" → `component-spec`
- "GraphQL", "type!", "query", "mutation" → `graphql`
- "Prisma", "model", "datasource" → `prisma`
- "JSON Schema", "$schema" → `json-schema`
- Default → `sql-ddl`

### Cerebras API Integration

- **Endpoint:** `https://api.cerebras.ai/v1/chat/completions`
- **Model:** `llama3.1-8b` (fast, good enough for structured output)
- **Auth:** `Authorization: Bearer {CEREBRAS_API_KEY}`
- **Temperature:** 0.1 (deterministic-ish, slight creativity for schema design)
- **Max tokens:** 2048
- **Timeout:** 30s

### Prompt Strategy

**System prompt:** Defines Valoric Distill as a schema extraction engine. Rules:
- Output ONLY the schema, no explanation
- Must be syntactically valid and directly compilable
- Format-specific syntax requirements

**User prompt:** Includes the NL description + format-specific example + "Output only the schema" instruction.

### Error Handling

- Empty input → `{ok: false, error: "Input is empty..."}`
- Missing API key → `{ok: false, error: "CEREBRAS_API_KEY not set..."}`
- HTTP errors → `{ok: false, error: "Cerebras API error: {status}"}`
- Network errors → `{ok: false, error: "Network error: {msg}"}`
- Parse failures → `{ok: false, error: "Failed to parse LLM response: {msg}"}`

## State Integration

Added to `ValoricState`:

```python
# Distill state
distill_input: str = ""
distill_output: str = ""
distill_schema_type: str = ""
is_distilling: bool = False
distill_error: str = ""
show_distill: bool = False

# Actions
toggle_distill()       # Open/close distill panel
set_distill_input(v)   # Update NL input
run_distill()          # Call Cerebras API
use_distilled_schema() # Load result into input panel + auto-select kernel
```

## UI Integration

The distill panel appears in the product page (`/app`) between the header and kernel selector:

1. **Toggle button** in header row: "✨ Distill from text"
2. **Panel** slides down with:
   - NL textarea (placeholder: example description)
   - "✨ Distill" button
   - Output area showing distilled schema with format badge
   - "Use this schema →" button to load into compiler

## Kernel Auto-Selection

When user clicks "Use this schema":

| Detected Type | Auto-Selected Kernel |
|---------------|---------------------|
| sql-ddl | sql-to-ts |
| prisma | prisma-to-ts |
| json-schema | json-schema-to-ts |
| component-spec | spec-to-component |
| graphql | graphql-to-ts |

## Landing Page Teaser

The landing page shows a static "Distill from plain text" demo:
- NL input: "A blog with users, posts, and comments..."
- Arrow
- SQL output: CREATE TABLE statements

This demonstrates the feature without requiring API calls.

## Environment Setup

```
# .env.local
CEREBRAS_API_KEY=csk-xxxxx
```

The API key is read server-side (in `distill()` which runs in Reflex state handler). Never exposed to client.

## Future Enhancements

- [ ] Add schema type selector dropdown (override auto-detect)
- [ ] Streaming output (SSE from Cerebras)
- [ ] Multi-turn refinement ("add a created_at field")
- [ ] Distill directly to code (skip schema step, NL → code)
- [ ] Save distillation history (localStorage)
- [ ] Batch distill (multiple NL descriptions at once)
- [ ] Validate distilled schema before showing "Use" button
- [ ] Support for custom prompt templates
- [ ] Show confidence score for auto-detected schema type

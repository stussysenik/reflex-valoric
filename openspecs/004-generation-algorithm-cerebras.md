# Spec: Generation Algorithm — Cerebras-Powered Code Synthesis

**Status:** Architecture defined, Core implemented
**Created:** 2026-08-26

## Summary

Define the generation algorithm that powers Valoric's AI features — specifically the "distill" pipeline that converts natural language to structured schemas using the Cerebras API. This spec covers the algorithm design, prompt engineering strategy, error handling, and future extension points.

## The Generation Pipeline

Valoric has two generations in sequence:

```
┌─────────────────────────────────────────────────────────────────┐
│                    VALORIC GENERATION PIPELINE                   │
│                                                                  │
│  Stage 1: DISTILL (NL → Schema)                                │
│  ┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐  │
│  │ NL Input │ →  │ Detect   │ →  │ LLM Call │ →  │ Validate │  │
│  │          │    │ Schema   │    │ Cerebras │    │ Schema   │  │
│  └──────────┘    └──────────┘    └──────────┘    └──────────┘  │
│                                      │                          │
│                                      ▼                          │
│                              ┌──────────────┐                   │
│                              │  .env.local  │                   │
│                              │ CEREBRAS_API │                   │
│                              │    _KEY      │                   │
│                              └──────────────┘                   │
│                                                                  │
│  Stage 2: COMPILE (Schema → Code)                               │
│  ┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐  │
│  │ Schema   │ →  │ Parse    │ →  │ Pipeline │ →  │ Code     │  │
│  │ (IR)     │    │ to IR    │    │ Execute  │    │ Output   │  │
│  └──────────┘    └──────────┘    └──────────┘    └──────────┘  │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

## Stage 1: Distill Algorithm (NL → Schema)

### Step 1: Input Analysis

```python
def detect_schema_type(nl_text: str) -> str:
    """
    Heuristic classification of user intent.
    Returns one of: "sql-ddl", "prisma", "json-schema", "component-spec", "graphql"
    """
```

**Algorithm:** Keyword matching with priority ordering. The first match wins:
1. Check for UI/component keywords → `component-spec`
2. Check for GraphQL keywords → `graphql`
3. Check for Prisma keywords → `prisma`
4. Check for JSON Schema keywords → `json-schema`
5. Default → `sql-ddl`

**Rationale:** SQL DDL is the most common output format, so it's the safe default. The other formats have distinctive vocabulary that's unlikely to appear in casual descriptions.

### Step 2: Prompt Construction

```python
def _build_prompt(nl_text: str, schema_type: str) -> str:
    """
    Builds a structured prompt with:
    - System: Role definition + output rules
    - User: NL description + format-specific example + instruction
    """
```

**Prompt structure:**
```
System: "You are Valoric Distill — a schema extraction engine. Rules: ..."

User: "Convert this description into {schema_type} format.

Description:
{nl_text}

{format_example}

Output only the {schema_type} schema:"
```

**Key prompt engineering decisions:**
- **Temperature 0.1:** Near-deterministic output for reliable schema structure
- **Format examples in prompt:** Few-shot via single example reduces hallucination
- **"Output only" instruction:** Prevents conversational filler
- **Explicit format requirement:** Schema type named in instruction

### Step 3: LLM Inference

```python
response = httpx.post(
    "https://api.cerebras.ai/v1/chat/completions",
    headers={"Authorization": f"Bearer {api_key}"},
    json={
        "model": "llama3.1-8b",
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": 0.1,
        "max_tokens": 2048,
    },
    timeout=30.0,
)
```

**Why Cerebras:**
- Fast inference (<1s for typical schemas)
- OpenAI-compatible API (no custom SDK needed)
- `llama3.1-8b` is sufficient for structured output tasks
- API key already provisioned in `.env.local`

### Step 4: Output Processing

```python
def _strip_fences(text: str) -> str:
    """LLMs often wrap output in markdown fences. Remove them."""
    if text.startswith("```"):
        lines = text.split("\n")
        if lines[-1].strip() == "```":
            lines = lines[1:-1]
        else:
            lines = lines[1:]
        return "\n".join(lines).strip()
    return text
```

### Step 5: Validation (Optional Future)

```python
def validate_distilled(schema_text: str, schema_type: str) -> dict:
    """Validate that the distilled schema is parseable by the compiler."""
    result = parse_input(operation, schema_text)
    if hasattr(result, "tag"):  # Err
        return {"ok": False, "error": result.message}
    return {"ok": True}
```

This creates a feedback loop: if validation fails, we could re-prompt the LLM with the error.

## Stage 2: Compile Algorithm (Schema → Code)

This is the existing deterministic compiler — unchanged by the distill feature. But it's worth noting how the two stages connect:

1. Distill outputs raw schema text + detected schema type
2. User loads schema into input panel
3. User selects matching kernel (auto-selected by distill)
4. `compile(kernel["graph"], schema_text)` runs the existing pipeline
5. Output code appears in the output panel

## Error Handling Strategy

| Error | Source | Recovery |
|-------|--------|----------|
| Empty input | Client-side | Show inline error, don't call API |
| Missing API key | Server env | Show config error message |
| HTTP 4xx/5xx | Cerebras API | Show status code, suggest retry |
| Network timeout | Network | Show timeout error, suggest retry |
| Invalid JSON in response | LLM output | Show parse error |
| Schema doesn't parse | LLM output | Future: re-prompt with error context |

## Security Considerations

- **API key:** Read from `os.environ`, never logged or sent to client
- **Server-side execution:** `distill()` runs in Reflex state handler (server), not in browser
- **Input sanitization:** NL text is passed directly to LLM (no SQL/command injection risk since it's just a prompt)
- **Output sanitization:** Schema text is validated by existing parsers before compilation

## Performance Considerations

- **Cerebras inference:** Typically <1s for llama3.1-8b
- **Total distill time:** ~1-2s (API call + processing)
- **No caching yet:** Same NL input will re-call the API (future: cache by hash)
- **Streaming not implemented:** Future enhancement for perceived performance

## Extension Points

### Short-term
- [ ] Schema type selector UI (let user override auto-detect)
- [ ] Re-prompt on validation failure (auto-correct)
- [ ] Distill history (localStorage, last 10 distills)

### Medium-term
- [ ] Direct NL → Code (skip schema, LLM outputs code directly)
- [ ] Multi-turn refinement conversation
- [ ] Batch distill (multiple descriptions → multiple schemas)
- [ ] Custom prompt templates per kernel

### Long-term
- [ ] Fine-tuned model for schema extraction (faster, cheaper, more accurate)
- [ ] Embedding-based schema retrieval (find similar existing schemas)
- [ ] Schema diff (distill changes from NL, apply to existing schema)
- [ ] Voice input → schema (whisper + distill)

## Model Selection Rationale

| Model | Speed | Quality | Cost | Use Case |
|-------|-------|---------|------|----------|
| llama3.1-8b | Fastest | Good | Lowest | Default distill |
| llama3.1-70b | Fast | Better | Higher | Complex schemas |
| (future) fine-tuned | Fastest | Best | Medium | Production distill |

Current default: `llama3.1-8b` — sufficient for schema extraction, fastest inference.

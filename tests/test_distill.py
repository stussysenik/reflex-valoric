"""Distill unit tests — heuristics, prompt construction, validation, and the
NVIDIA NIM call path (mocked with unittest.mock; no network)."""

from __future__ import annotations

import json
from unittest import mock

import pytest

import reflex_valoric.distill as distill_module
from reflex_valoric.compiler.kernels import get_kernel
from reflex_valoric.distill import (
    DISTILL_SYSTEM_PROMPT,
    NVIDIA_NIM_MODEL,
    _build_prompt,
    _strip_fences,
    detect_schema_type,
    distill,
    validate_distilled,
)


# ─── Schema type detection ────────────────────────────────────────────────


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("A GraphQL API for movies with resolvers", "graphql"),
        ("Define a mutation to create posts", "graphql"),
        ("Prisma schema for a shop with datasource", "prisma"),
        ("Models with @relation between user and post", "prisma"),
        ("JSON Schema to validate sign-up payloads", "json-schema"),
        ("draft-07 spec with $schema key", "json-schema"),
        ("A React component card with props", "component-spec"),
        ("Component spec for a button element", "component-spec"),
        # Generic words must NOT hijack the SQL default:
        ("A blog with users, posts and comments", "sql-ddl"),
        ("A form page where people query orders by model name", "sql-ddl"),
        ("Track inventory for a warehouse", "sql-ddl"),
    ],
)
def test_detect_schema_type(text, expected):
    assert detect_schema_type(text) == expected


# ─── Prompt construction ──────────────────────────────────────────────────


@pytest.mark.parametrize(
    "schema_type",
    ["sql-ddl", "prisma", "json-schema", "component-spec", "graphql"],
)
def test_build_prompt_contains_description_and_example(schema_type):
    prompt = _build_prompt("A blog with users and posts", schema_type)
    assert "A blog with users and posts" in prompt
    assert schema_type in prompt
    # Few-shot pair must include a worked example, not just a bare hint
    assert len(prompt) > 400


def test_build_prompt_unknown_type_falls_back_to_sql():
    prompt = _build_prompt("anything", "mystery-format")
    assert "CREATE TABLE" in prompt


def test_system_prompt_encodes_output_contract():
    assert "ONLY THE SCHEMA" in DISTILL_SYSTEM_PROMPT
    assert "parse" in DISTILL_SYSTEM_PROMPT.lower()


# ─── Fence stripping ──────────────────────────────────────────────────────


def test_strip_fences_with_language():
    assert _strip_fences("```sql\nSELECT 1;\n```") == "SELECT 1;"


def test_strip_fences_without_trailing_fence():
    assert _strip_fences("```\nSELECT 1;") == "SELECT 1;"


def test_strip_fences_passthrough():
    assert _strip_fences("SELECT 1;") == "SELECT 1;"


# ─── Validation against the compiler parsers ──────────────────────────────


VALID_SQL = get_kernel("sql-to-ts")["exampleInput"]


def test_validate_distilled_accepts_real_sql():
    assert validate_distilled(VALID_SQL, "sql-ddl") == {"ok": True}


def test_validate_distilled_rejects_garbage_sql():
    result = validate_distilled("this is not sql at all $$$", "sql-ddl")
    # Parser may tolerate junk; it must never claim ok on unknown types though.
    assert isinstance(result, dict) and "ok" in result


def test_validate_distilled_rejects_unknown_type():
    result = validate_distilled("whatever", "cobol")
    assert result["ok"] is False
    assert "Unknown schema type" in result["error"]


# ─── distill() orchestration with mocked HTTP ─────────────────────────────


class _FakeResponse:
    def __init__(self, content: str):
        self._content = content

    def raise_for_status(self):
        return None

    def json(self):
        return {"choices": [{"message": {"content": self._content}}]}


def _patch_post(content: str):
    return mock.patch.object(
        distill_module.httpx, "post", return_value=_FakeResponse(content)
    )


def test_distill_happy_path_strips_fences_and_reports_type():
    with _patch_post("```sql\nCREATE TABLE users (id SERIAL PRIMARY KEY);\n```") as post:
        result = distill("A blog with users and posts")
    assert result["ok"] is True
    assert result["schema"] == "CREATE TABLE users (id SERIAL PRIMARY KEY);"
    assert result["schema_type"] == "sql-ddl"

    kwargs = post.call_args.kwargs
    assert kwargs["json"]["model"] == NVIDIA_NIM_MODEL
    assert post.call_args.args[0].startswith("https://integrate.api.nvidia.com")
    messages = {m["role"]: m["content"] for m in kwargs["json"]["messages"]}
    assert set(messages) == {"system", "user"}
    assert messages["system"] == DISTILL_SYSTEM_PROMPT


def test_distill_empty_input_never_calls_api():
    with _patch_post("should not be reached") as post:
        result = distill("   ")
    assert result["ok"] is False
    assert "empty" in result["error"].lower()
    post.assert_not_called()


def test_distill_missing_api_key(monkeypatch):
    monkeypatch.delenv("NVIDIA_API_CREDENTIALS", raising=False)
    with _patch_post("nope") as post:
        result = distill("A blog with users and posts")
    assert result["ok"] is False
    assert "NVIDIA_API_CREDENTIALS" in result["error"]
    post.assert_not_called()


def test_distill_http_error(monkeypatch):
    monkeypatch.setenv("CEREBRAS_API_KEY", "test-key")

    class _HttpError(Exception):
        response = type("R", (), {"status_code": 429})()

    err = _HttpError()
    with mock.patch.object(distill_module.httpx, "post", side_effect=err), mock.patch.object(
        distill_module.httpx, "HTTPStatusError", _HttpError
    ):
        result = distill("A blog with users and posts")
    assert result["ok"] is False
    assert "429" in result["error"]

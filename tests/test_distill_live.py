"""Live Cerebras smoke test — the "⏳ Live API test pending" checkbox from
openspecs/003 and README.

Run explicitly:  pytest -m live -s
Skipped automatically when CEREBRAS_API_KEY is absent.
"""

from __future__ import annotations

import os

import pytest

from reflex_valoric.distill import detect_schema_type, distill, validate_distilled

pytestmark = [
    pytest.mark.live,
    pytest.mark.skipif(
        not os.environ.get("NVIDIA_API_CREDENTIALS"),
        reason="NVIDIA_API_CREDENTIALS not set",
    ),
]

BLOG_DESCRIPTION = (
    "A blog where users write posts, each post belongs to a user, "
    "and posts can have many comments."
)


def test_live_distill_sql_roundtrip():
    result = distill(BLOG_DESCRIPTION, schema_type="sql-ddl")

    if not result["ok"]:
        # Billing/auth are account states, not code regressions — surface them
        # as skips with guidance rather than red failures.
        error = result["error"]
        if "402" in error:
            pytest.skip("NVIDIA account out of credits — check build.nvidia.com billing")
        if "401" in error:
            pytest.skip("NVIDIA_API_CREDENTIALS rejected — check .env.local")
        if "429" in error:
            pytest.skip("Rate limited by NVIDIA NIM — retry later")
        pytest.fail(f"Live distill failed unexpectedly: {error}")

    assert "CREATE TABLE" in result["schema"].upper()

    # The full loop the product depends on: LLM output must parse first try.
    validation = validate_distilled(result["schema"], result["schema_type"])
    assert validation["ok"] is True, f"LLM output failed validation: {validation.get('error')}"


def test_live_distill_auto_detect():
    """Default routing for a data-model description is SQL."""
    assert detect_schema_type(BLOG_DESCRIPTION) == "sql-ddl"

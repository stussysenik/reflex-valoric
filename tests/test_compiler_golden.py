"""Golden tests — every kernel must compile its own example input.

These sweep parsers → mappings → output/fullstack generators → engine through
the public API, and pin down the determinism contract from AGENTS.md:
same kernel + same input = same output.
"""

from __future__ import annotations

import pytest

from reflex_valoric.compiler import Err, compile, get_free_kernel_ids, get_kernel, kernels_list


ALL_KERNELS = kernels_list()


def test_kernels_exist():
    assert len(ALL_KERNELS) >= 15
    ids = [k["id"] for k in ALL_KERNELS]
    assert len(ids) == len(set(ids)), "kernel ids must be unique"


@pytest.mark.parametrize("kernel", ALL_KERNELS, ids=lambda k: k["id"])
class TestKernelGolden:
    def test_example_input_compiles(self, kernel):
        result = compile(kernel["graph"], kernel["exampleInput"])
        assert result["ok"] is True, f"{kernel['id']}: {result.get('error')}"
        value = result["value"]
        assert value.code.strip(), f"{kernel['id']}: empty code"
        assert value.filename, f"{kernel['id']}: missing filename"
        assert value.format, f"{kernel['id']}: missing format"
        assert "passes" in value.stats and value.stats["passes"]

    def test_deterministic(self, kernel):
        a = compile(kernel["graph"], kernel["exampleInput"])
        b = compile(kernel["graph"], kernel["exampleInput"])
        assert a == b, f"{kernel['id']}: same input produced different output"


def test_get_kernel_roundtrip():
    for kernel in ALL_KERNELS:
        assert get_kernel(kernel["id"])["id"] == kernel["id"]


def test_get_kernel_unknown_returns_none():
    assert get_kernel("does-not-exist") is None


def test_free_kernel_ids_subset_of_list():
    free = set(get_free_kernel_ids())
    listed = {k["id"] for k in ALL_KERNELS}
    assert free <= listed


def test_paid_kernels_declare_price():
    for k in ALL_KERNELS:
        pricing = k["pricing"]
        if pricing["kind"] == "paid":
            assert pricing.get("priceCents", 0) > 0, f"{k['id']}: paid but no price"

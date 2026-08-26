"""Engine-level tests: graph validation, topological sort, error paths."""

from __future__ import annotations

import copy

from reflex_valoric.compiler import compile, get_kernel


def _sql_graph():
    return copy.deepcopy(get_kernel("sql-to-ts")["graph"])


def test_cycle_detected():
    graph = _sql_graph()
    input_id = next(n["id"] for n in graph["nodes"] if n["kind"] == "input")
    process_id = next(n["id"] for n in graph["nodes"] if n["kind"] == "process")
    graph["edges"].append({"source": process_id, "target": input_id})
    result = compile(graph, get_kernel("sql-to-ts")["exampleInput"])
    assert result["ok"] is False
    assert result["error"]["tag"] == "CycleDetected"


def test_no_output_node():
    graph = _sql_graph()
    graph["nodes"] = [n for n in graph["nodes"] if n["kind"] != "output"]
    result = compile(graph, "CREATE TABLE users (id SERIAL PRIMARY KEY);")
    assert result["ok"] is False
    assert result["error"]["tag"] == "NoOutputNode"


def test_edge_unknown_source():
    graph = _sql_graph()
    output_id = next(n["id"] for n in graph["nodes"] if n["kind"] == "output")
    graph["edges"].append({"source": "ghost", "target": output_id})
    result = compile(graph, "CREATE TABLE users (id SERIAL PRIMARY KEY);")
    assert result["ok"] is False
    assert result["error"]["tag"] == "InvalidGraph"
    assert "ghost" in result["error"]["message"]


def test_edge_unknown_target():
    graph = _sql_graph()
    input_id = next(n["id"] for n in graph["nodes"] if n["kind"] == "input")
    graph["edges"].append({"source": input_id, "target": "ghost"})
    result = compile(graph, "CREATE TABLE users (id SERIAL PRIMARY KEY);")
    assert result["ok"] is False
    assert result["error"]["tag"] == "InvalidGraph"


def test_empty_input_still_compiles_to_something():
    """The SQL parser accepts empty input (zero tables) — engine must not crash."""
    result = compile(_sql_graph(), "")
    assert result["ok"] is True

"""Compile engine — ties parsers, processors, and generators into a pipeline."""

from __future__ import annotations

from typing import Any

from .types import ok, err, Result, Ok, Err, CompileResult
from .parsers import parse_input
from .output import generate_output
from .fullstack import generate_full_stack
from .kernels import get_kernel, get_free_kernel_ids, kernels_list


def _topological_sort(graph: dict[str, Any]) -> Result:
    """Kahn's algorithm — returns nodes in execution order."""
    nodes = graph["nodes"]
    edges = graph["edges"]

    incoming: dict[str, int] = {n["id"]: 0 for n in nodes}
    node_map: dict[str, dict] = {n["id"]: n for n in nodes}

    for edge in edges:
        incoming[edge["target"]] = incoming.get(edge["target"], 0) + 1

    queue = [nid for nid, count in incoming.items() if count == 0]
    result: list[dict] = []

    while queue:
        nid = queue.pop(0)
        node = node_map.get(nid)
        if not node:
            continue
        result.append(node)
        for edge in edges:
            if edge["source"] == nid:
                new_count = incoming.get(edge["target"], 1) - 1
                incoming[edge["target"]] = new_count
                if new_count == 0:
                    queue.append(edge["target"])

    if len(result) != len(nodes):
        return err("CycleDetected", "Cycle detected — pipeline graph must be a DAG")
    return ok(result)


def _validate_graph(graph: dict[str, Any]) -> Result:
    """Ensure graph has at least one output node and valid edges."""
    has_output = any(n["kind"] == "output" for n in graph["nodes"])
    if not has_output:
        return err("NoOutputNode", "No output node found in pipeline graph")

    node_ids = {n["id"] for n in graph["nodes"]}
    for edge in graph["edges"]:
        if edge["source"] not in node_ids:
            return err("InvalidGraph", f"Edge references unknown source: {edge['source']}")
        if edge["target"] not in node_ids:
            return err("InvalidGraph", f"Edge references unknown target: {edge['target']}")
    return ok(True)


def compile(graph: dict[str, Any], raw_input: str) -> dict[str, Any]:
    """Compile raw input through a pipeline graph. Returns CompileResult or error dict."""
    # Step 1: Validate
    validated = _validate_graph(graph)
    if isinstance(validated, Err):
        return {"ok": False, "error": {"tag": validated.tag, "message": validated.message}}

    # Step 2: Sort
    sorted_result = _topological_sort(graph)
    if isinstance(sorted_result, Err):
        return {"ok": False, "error": {"tag": sorted_result.tag, "message": sorted_result.message}}
    sorted_nodes = sorted_result.value

    # Step 3: Execute nodes
    context: dict[str, Any] = {}  # node_id → IR
    passes: list[str] = []

    for node in sorted_nodes:
        nid = node["id"]
        kind = node["kind"]
        operation = node["operation"]

        # Gather upstream IR
        upstream_ir = None
        for edge in graph["edges"]:
            if edge["target"] == nid:
                upstream_ir = context.get(edge["source"])
                break

        if kind == "input":
            result = parse_input(operation, raw_input)
            if isinstance(result, Err):
                return {"ok": False, "error": {"tag": result.tag, "message": result.message}}
            context[nid] = result.value
            passes.append(f"input:{operation}")

        elif kind == "process":
            if upstream_ir is None:
                return {"ok": False, "error": {"tag": "InvalidGraph", "message": f"Process node {nid} has no upstream input"}}
            context[nid] = upstream_ir  # Pass through (transforms happen in output)
            passes.append(f"process:{operation}")

        elif kind == "output":
            if upstream_ir is None:
                return {"ok": False, "error": {"tag": "InvalidGraph", "message": f"Output node {nid} has no upstream input"}}
            # Try full-stack generators first, then standard generators
            result = generate_full_stack(operation, upstream_ir)
            if result["ok"]:
                compile_result = result["value"]
                compile_result.stats["passes"] = passes
                return {"ok": True, "value": compile_result}
            # Fall back to standard generators
            result = generate_output(operation, upstream_ir)
            if isinstance(result, Err):
                return {"ok": False, "error": {"tag": result.tag, "message": result.message}}
            compile_result = result.value
            # Add passes to stats
            compile_result.stats["passes"] = passes
            return {"ok": True, "value": compile_result}

    return {"ok": False, "error": {"tag": "NoOutputNode", "message": "No output node found in pipeline graph"}}


# Re-exports for convenience
__all__ = ["compile", "get_kernel", "get_free_kernel_ids", "kernels_list"]

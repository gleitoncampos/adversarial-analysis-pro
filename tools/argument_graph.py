"""Check dependency cycles and find conclusions affected by refuted premises."""
from collections import defaultdict, deque


def check_graph(graph):
    """Return prerequisite-to-dependent links after checking the graph."""
    nodes = {node["id"] for node in graph["nodes"]}
    if len(nodes) != len(graph["nodes"]):
        raise ValueError("Duplicate graph node")
    dependents = defaultdict(list)
    prerequisites = dict.fromkeys(nodes, 0)
    for edge in graph["edges"]:
        source, target = edge["source"], edge["target"]
        if source not in nodes or target not in nodes:
            raise ValueError(f"Unresolved graph endpoint: {source} -> {target}")
        if edge["relation"] == "depends_on":
            dependents[target].append(source)
            prerequisites[source] += 1
    ready = deque(node for node, count in prerequisites.items() if count == 0)
    visited = 0
    while ready:
        visited += 1
        for dependent in dependents[ready.popleft()]:
            prerequisites[dependent] -= 1
            if prerequisites[dependent] == 0:
                ready.append(dependent)
    if visited != len(nodes):
        raise ValueError("Circular depends_on edges")
    return dependents


def affected_by_refutation(graph, refuted):
    """Return dependents to recheck, excluding the originally refuted nodes."""
    dependents = check_graph(graph)
    original = set(refuted)
    nodes = {node["id"] for node in graph["nodes"]}
    if not original <= nodes:
        raise ValueError("Refuted premise is not a graph node")
    seen = original.copy()
    pending = deque(original)
    while pending:
        for dependent in dependents[pending.popleft()]:
            if dependent not in seen:
                seen.add(dependent)
                pending.append(dependent)
    return seen - original

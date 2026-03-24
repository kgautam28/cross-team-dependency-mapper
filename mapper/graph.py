"""Build and analyze dependency graphs using NetworkX."""

import networkx as nx
from typing import Any


def build_graph(config: dict) -> nx.DiGraph:
    """Build a directed graph from dependency configuration."""
    G = nx.DiGraph()

    for team in config["teams"]:
        G.add_node(
            team["name"],
            lead=team["lead"],
            members=team.get("members", 0),
        )

    for dep in config["dependencies"]:
        G.add_edge(
            dep["from"],
            dep["to"],
            deliverable=dep["deliverable"],
            dep_type=dep["type"],
            status=dep["status"],
            due_date=dep.get("due_date"),
            risk=dep.get("risk", "low"),
        )

    return G


def find_critical_path(G: nx.DiGraph) -> list[list[str]]:
    """Find the longest paths (critical paths) in the dependency graph."""
    if not nx.is_directed_acyclic_graph(G):
        return []

    longest = []
    max_len = 0
    for source in G.nodes():
        for target in G.nodes():
            if source != target:
                for path in nx.all_simple_paths(G, source, target):
                    if len(path) > max_len:
                        max_len = len(path)
                        longest = [path]
                    elif len(path) == max_len:
                        longest.append(path)
    return longest


def detect_circular_dependencies(G: nx.DiGraph) -> list[list[str]]:
    """Detect circular dependencies in the graph."""
    try:
        cycles = list(nx.simple_cycles(G))
        return cycles
    except nx.NetworkXNoCycle:
        return []


def find_single_points_of_failure(G: nx.DiGraph) -> list[dict[str, Any]]:
    """Identify teams that are single points of failure (high in-degree blockers)."""
    spofs = []
    for node in G.nodes():
        in_edges = list(G.in_edges(node, data=True))
        blocking_edges = [e for e in in_edges if e[2].get("dep_type") == "blocks"]
        if len(blocking_edges) >= 3:
            spofs.append(
                {
                    "team": node,
                    "blocked_by_count": len(blocking_edges),
                    "blockers": [e[0] for e in blocking_edges],
                }
            )

    # Also check teams that block many others
    for node in G.nodes():
        out_edges = list(G.out_edges(node, data=True))
        blocking_out = [e for e in out_edges if e[2].get("dep_type") == "blocks"]
        if len(blocking_out) >= 3:
            spofs.append(
                {
                    "team": node,
                    "blocks_count": len(blocking_out),
                    "blocks": [e[1] for e in blocking_out],
                }
            )

    return spofs


def find_at_risk_dependencies(G: nx.DiGraph) -> list[dict]:
    """Find dependencies flagged as at_risk or critical."""
    risks = []
    for u, v, data in G.edges(data=True):
        if data.get("risk") in ("critical", "high") or data.get("status") == "at_risk":
            risks.append(
                {
                    "from": u,
                    "to": v,
                    "deliverable": data["deliverable"],
                    "risk": data.get("risk"),
                    "status": data.get("status"),
                    "due_date": data.get("due_date"),
                }
            )
    return risks


def get_team_metrics(G: nx.DiGraph) -> list[dict]:
    """Calculate dependency metrics for each team."""
    metrics = []
    for node in G.nodes():
        in_deg = G.in_degree(node)
        out_deg = G.out_degree(node)
        in_edges = list(G.in_edges(node, data=True))
        out_edges = list(G.out_edges(node, data=True))

        blocking_in = sum(1 for _, _, d in in_edges if d.get("dep_type") == "blocks")
        blocking_out = sum(1 for _, _, d in out_edges if d.get("dep_type") == "blocks")
        at_risk = sum(
            1
            for _, _, d in list(G.in_edges(node, data=True))
            + list(G.out_edges(node, data=True))
            if d.get("risk") in ("critical", "high")
        )

        metrics.append(
            {
                "team": node,
                "lead": G.nodes[node].get("lead", ""),
                "members": G.nodes[node].get("members", 0),
                "depends_on": in_deg,
                "depended_by": out_deg,
                "blocking_in": blocking_in,
                "blocking_out": blocking_out,
                "at_risk_deps": at_risk,
            }
        )
    return sorted(metrics, key=lambda x: x["at_risk_deps"], reverse=True)


def export_graph_data(G: nx.DiGraph) -> dict:
    """Export graph data as JSON-serializable dict for frontend visualization."""
    nodes = []
    for node, data in G.nodes(data=True):
        in_deg = G.in_degree(node)
        out_deg = G.out_degree(node)
        nodes.append(
            {
                "id": node,
                "label": node,
                "lead": data.get("lead", ""),
                "members": data.get("members", 0),
                "in_degree": in_deg,
                "out_degree": out_deg,
                "size": max(20, (in_deg + out_deg) * 8),
            }
        )

    edges = []
    for u, v, data in G.edges(data=True):
        risk_colors = {
            "critical": "#c62828",
            "high": "#e65100",
            "medium": "#f57f17",
            "low": "#2e7d32",
        }
        edges.append(
            {
                "from": u,
                "to": v,
                "label": data.get("deliverable", ""),
                "type": data.get("dep_type", ""),
                "status": data.get("status", ""),
                "risk": data.get("risk", "low"),
                "color": risk_colors.get(data.get("risk", "low"), "#999"),
                "due_date": data.get("due_date"),
                "dashes": data.get("dep_type") == "consumes",
            }
        )

    return {"nodes": nodes, "edges": edges}

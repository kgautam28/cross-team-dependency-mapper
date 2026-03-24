"""CLI interface for dependency analysis."""

import argparse
import json
from mapper.parser import load_dependencies
from mapper.graph import (
    build_graph,
    find_critical_path,
    detect_circular_dependencies,
    find_single_points_of_failure,
    find_at_risk_dependencies,
    get_team_metrics,
)


def main():
    parser = argparse.ArgumentParser(
        description="Cross-Team Dependency Mapper — Analyze and visualize team dependencies"
    )
    parser.add_argument("config", help="Path to YAML dependency config file")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    args = parser.parse_args()

    config = load_dependencies(args.config)
    G = build_graph(config)

    print(f"\n{'='*60}")
    print(f"  {config['program']} — {config.get('quarter', '')}")
    print(f"{'='*60}\n")

    # Team metrics
    metrics = get_team_metrics(G)
    print("TEAM DEPENDENCY METRICS")
    print("-" * 80)
    print(f"{'Team':<12} {'Lead':<15} {'Size':<5} {'Deps On':<8} {'Dep By':<8} {'Blocking':<9} {'At Risk':<8}")
    print("-" * 80)
    for m in metrics:
        print(
            f"{m['team']:<12} {m['lead']:<15} {m['members']:<5} "
            f"{m['depends_on']:<8} {m['depended_by']:<8} {m['blocking_in']:<9} {m['at_risk_deps']:<8}"
        )

    # At-risk dependencies
    risks = find_at_risk_dependencies(G)
    if risks:
        print(f"\n{'!'*60}")
        print("AT-RISK DEPENDENCIES")
        print(f"{'!'*60}")
        for r in risks:
            print(f"  [{r['risk'].upper()}] {r['from']} -> {r['to']}: {r['deliverable']}")
            print(f"         Status: {r['status']} | Due: {r['due_date']}")

    # Circular dependencies
    cycles = detect_circular_dependencies(G)
    if cycles:
        print(f"\nCIRCULAR DEPENDENCIES DETECTED:")
        for cycle in cycles:
            print(f"  {' -> '.join(cycle)} -> {cycle[0]}")
    else:
        print(f"\nNo circular dependencies detected.")

    # Single points of failure
    spofs = find_single_points_of_failure(G)
    if spofs:
        print(f"\nSINGLE POINTS OF FAILURE:")
        for s in spofs:
            if "blocks_count" in s:
                print(f"  {s['team']} blocks {s['blocks_count']} teams: {', '.join(s['blocks'])}")
            else:
                print(f"  {s['team']} depends on {s['blocked_by_count']} blockers: {', '.join(s['blockers'])}")

    # Critical paths
    paths = find_critical_path(G)
    if paths:
        print(f"\nCRITICAL PATHS (longest dependency chains):")
        for p in paths[:3]:
            print(f"  {' -> '.join(p)} (length: {len(p)})")

    print()

    if args.json:
        output = {
            "program": config["program"],
            "metrics": metrics,
            "at_risk": risks,
            "cycles": cycles,
            "spofs": spofs,
            "critical_paths": paths[:3] if paths else [],
        }
        print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()

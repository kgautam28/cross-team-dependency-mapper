# Cross-Team Dependency Mapper

A CLI + web tool that maps cross-team dependencies, visualizes them as an interactive graph, identifies critical paths, and flags risks — circular dependencies, single points of failure, and blocked teams.

## Problem Statement

Large programs spanning multiple teams suffer from invisible dependencies that cause delays, bottlenecks, and missed deadlines. TPMs need a systematic way to map, visualize, and monitor cross-team dependencies to proactively identify risks before they become blockers.

## Features

- **Interactive Dependency Graph** — vis-network powered visualization with risk-colored edges
- **Risk Analysis** — Automatic detection of at-risk and critical dependencies
- **Single Point of Failure Detection** — Identifies teams that block or are blocked by too many others
- **Critical Path Analysis** — Finds the longest dependency chains that determine program timeline
- **Circular Dependency Detection** — Flags dependency cycles that create deadlocks
- **CLI Interface** — Terminal-based analysis for quick dependency health checks
- **REST API** — FastAPI endpoints for integration with other tools

## Architecture

```mermaid
graph TD
    A[YAML Config] --> B[Parser]
    B --> C[NetworkX Graph]
    C --> D[Graph Analyzer]
    D --> E[CLI Output]
    D --> F[FastAPI REST API]
    F --> G[vis-network Frontend]
    D --> H[Risk Detection]
    D --> I[Critical Path Finder]
    D --> J[SPOF Detector]
```

## Tech Stack

| Component | Technology |
|-----------|------------|
| Graph Engine | NetworkX |
| API Server | FastAPI |
| Visualization | vis-network |
| Config Format | YAML |
| CLI | argparse |

## Setup

```bash
# Clone the repository
git clone https://github.com/kgautam28/cross-team-dependency-mapper.git
cd cross-team-dependency-mapper

# Install dependencies
pip install -r requirements.txt

# Run CLI analysis
python -m mapper.cli data/dependencies.yaml

# Run web visualization
python app.py
# Open http://localhost:8000
```

## CLI Usage

```bash
# Text output
python -m mapper.cli data/dependencies.yaml

# JSON output
python -m mapper.cli data/dependencies.yaml --json
```

## Project Structure

```
cross-team-dependency-mapper/
├── app.py                      # FastAPI web server with embedded frontend
├── requirements.txt
├── data/
│   └── dependencies.yaml       # Sample dependency configuration
└── mapper/
    ├── __init__.py
    ├── parser.py               # YAML config parser and validator
    ├── graph.py                # NetworkX graph builder and analyzers
    └── cli.py                  # Command-line interface
```

## Customization

Edit `data/dependencies.yaml` to map your own organization's dependencies. The tool automatically adapts to any team structure and dependency configuration.

## Author

**Gautam Katta** — Technical Program Manager

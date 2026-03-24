"""Parse dependency configuration from YAML files."""

import yaml
from pathlib import Path


def load_dependencies(filepath: str) -> dict:
    """Load and validate dependency configuration from YAML."""
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"Config file not found: {filepath}")

    with open(path) as f:
        config = yaml.safe_load(f)

    _validate(config)
    return config


def _validate(config: dict):
    """Validate required fields exist in config."""
    required = ["program", "teams", "dependencies"]
    for field in required:
        if field not in config:
            raise ValueError(f"Missing required field: {field}")

    team_names = {t["name"] for t in config["teams"]}
    for dep in config["dependencies"]:
        if dep["from"] not in team_names:
            raise ValueError(f"Unknown team in dependency 'from': {dep['from']}")
        if dep["to"] not in team_names:
            raise ValueError(f"Unknown team in dependency 'to': {dep['to']}")

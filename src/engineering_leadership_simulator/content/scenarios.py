from __future__ import annotations

import json
from dataclasses import dataclass, field
from importlib import resources
from typing import Any


@dataclass(frozen=True)
class Scenario:
    key: str
    name: str
    subtitle: str
    description: str
    default_turns: int
    default_speed: str
    default_difficulty: str
    metrics: dict[str, int]
    business_metrics: dict[str, int] = field(default_factory=dict)
    team_metrics: dict[str, int] = field(default_factory=dict)
    dora_metrics: dict[str, str] = field(default_factory=dict)
    sre_metrics: dict[str, int | str] = field(default_factory=dict)
    goal_scores: dict[str, int] = field(default_factory=dict)
    company_profile: dict[str, object] = field(default_factory=dict)
    story: dict[str, object] = field(default_factory=dict)
    strategic_goals: list[dict[str, object]] = field(default_factory=list)
    forces: list[dict[str, object]] = field(default_factory=list)
    stakeholders: list[dict[str, object]] = field(default_factory=list)
    opening_events: list[dict[str, object]] = field(default_factory=list)
    decision_options: list[dict[str, object]] = field(default_factory=list)
    decision_themes: list[str] = field(default_factory=list)
    success_criteria: list[str] = field(default_factory=list)


def load_scenarios() -> list[Scenario]:
    raw = resources.files(__package__).joinpath("scenarios.json").read_text(encoding="utf-8")
    data = json.loads(raw)
    return [Scenario(**item) for item in data]


def get_default_scenario() -> Scenario:
    return next(item for item in load_scenarios() if item.key == "fast_growing_product_team")


def load_scenario_turns(scenario_key: str) -> list[dict[str, Any]]:
    try:
        raw = (
            resources.files(__package__)
            .joinpath("scenarios")
            .joinpath(scenario_key)
            .joinpath("turns.json")
            .read_text(encoding="utf-8")
        )
    except FileNotFoundError:
        return []
    data = json.loads(raw)
    return data.get("turns", [])

from __future__ import annotations

from copy import deepcopy
from typing import Any

from engineering_leadership_simulator.content.scenarios import Scenario, load_scenario_turns
from engineering_leadership_simulator.i18n import current_locale, translate_option


DORA_LEVELS = ["low", "medium", "high", "elite"]
TURN_MANAGEMENT_POINTS = 10
SUPPLEMENTAL_DECISION_OPTIONS = [
    {
        "key": "research_performance_tooling",
        "title": "Research performance tooling",
        "body": "Run a lightweight evaluation of profiling, observability, or workflow tooling that could reduce latency and repeated engineering effort.",
        "effects": {
            "delivery_predictability": 1,
            "morale": 1,
        },
        "business_effects": {
            "engineering_cost": 4,
        },
        "team_effects": {
            "management_load": 1,
            "engineering_focus": -1,
        },
        "sre_effects": {
            "observability_maturity": 2,
        },
        "goal_impact": {
            "remove_toil": 2,
            "improve_delivery_reliability": 1,
        },
        "delayed_effects": [
            {
                "after_turns": 1,
                "effects": {
                    "technical_debt": -1,
                    "stability": 1,
                },
                "sre_effects": {
                    "automation_level": 1,
                    "toil_load": -1,
                },
            },
            {
                "after_turns": 2,
                "effects": {
                    "delivery_predictability": 2,
                },
                "team_effects": {
                    "engineering_focus": 2,
                },
                "goal_impact": {
                    "remove_toil": 2,
                },
            },
        ],
        "result": "The team invests a small amount of time to understand which tooling changes are worth funding in later turns.",
    },
    {
        "key": "buy_team_tooling_license",
        "title": "Buy a team tooling license",
        "body": "Fund a practical tooling license that removes manual steps, improves workflow quality, and saves repeat engineering time.",
        "effects": {
            "morale": 1,
            "support_load": -1,
        },
        "business_effects": {
            "engineering_cost": 6,
            "profit_contribution": -6,
        },
        "team_effects": {
            "team_capacity": 1,
            "engineering_focus": 2,
        },
        "sre_effects": {
            "automation_level": 2,
            "toil_load": -3,
        },
        "goal_impact": {
            "remove_toil": 4,
        },
        "delayed_effects": [
            {
                "after_turns": 1,
                "effects": {
                    "delivery_predictability": 2,
                    "technical_debt": -1,
                },
                "team_effects": {
                    "team_capacity": 1,
                },
            },
            {
                "after_turns": 2,
                "sre_effects": {
                    "toil_load": -2,
                    "slo_health": 1,
                },
                "goal_impact": {
                    "remove_toil": 2,
                    "improve_delivery_reliability": 1,
                },
            },
        ],
        "result": "A small budget trade-off improves the team workflow and starts paying back over the next few turns.",
    },
    {
        "key": "write_deployment_playbook",
        "title": "Write a deployment playbook",
        "body": "Document release steps, rollout checks, and rollback criteria so deployments stop depending on heroics.",
        "turns": [4],
        "effects": {
            "delivery_predictability": 2,
            "stability": 2,
            "trust": 1,
            "morale": 1,
        },
        "business_effects": {
            "engineering_cost": 3,
        },
        "team_effects": {
            "management_load": 1,
            "engineering_focus": 2,
        },
        "sre_effects": {
            "observability_maturity": 2,
            "automation_level": 2,
            "toil_load": -2,
        },
        "dora_effects": {
            "deployment_frequency": 1,
            "lead_time": -1,
            "change_failure_rate": 1,
        },
        "goal_impact": {
            "improve_delivery_reliability": 4,
            "remove_toil": 2,
        },
        "delayed_effects": [
            {
                "after_turns": 2,
                "effects": {
                    "stability": 1,
                    "trust": 1,
                },
                "sre_effects": {
                    "toil_load": -1,
                },
            },
        ],
        "result": "The team gains a repeatable deployment path and fewer release-day surprises.",
    },
    {
        "key": "create_system_recovery_playbook",
        "title": "Create a system recovery playbook",
        "body": "Define incident roles, communication steps, and recovery checkpoints so the team can respond without improvising.",
        "turns": [4],
        "effects": {
            "stability": 3,
            "trust": 2,
            "incident_risk": -4,
            "support_load": -3,
            "morale": 1,
        },
        "business_effects": {
            "engineering_cost": 2,
            "customer_retention": 2,
        },
        "team_effects": {
            "management_load": 1,
            "burnout_risk": -2,
            "engineering_focus": 1,
        },
        "sre_effects": {
            "observability_maturity": 2,
            "slo_health": 3,
            "automation_level": 1,
            "toil_load": -2,
        },
        "dora_effects": {
            "recovery_time": 1,
            "change_failure_rate": 1,
        },
        "goal_impact": {
            "improve_delivery_reliability": 3,
            "remove_toil": 2,
        },
        "delayed_effects": [
            {
                "after_turns": 1,
                "effects": {
                    "support_load": -2,
                    "trust": 1,
                },
            },
            {
                "after_turns": 3,
                "effects": {
                    "incident_risk": -3,
                    "stability": 1,
                },
            },
        ],
        "result": "The team stops improvising every incident and can recover with less confusion.",
    },
    {
        "key": "train_team_on_sre_practices",
        "title": "Train the team on SRE practices",
        "body": "Run a hands-on session on alerting, incident response, and service ownership so the team shares the same playbook.",
        "decision_size": "small",
        "base_cost": 2,
        "turns": [4],
        "effects": {
            "trust": 1,
            "morale": 2,
            "delivery_predictability": 1,
        },
        "business_effects": {
            "engineering_cost": 4,
            "profit_contribution": -4,
        },
        "team_effects": {
            "engineering_focus": 3,
            "management_load": -1,
            "burnout_risk": -2,
        },
        "sre_effects": {
            "observability_maturity": 3,
            "automation_level": 2,
            "toil_load": -1,
        },
        "dora_effects": {
            "recovery_time": 1,
            "deployment_frequency": 1,
        },
        "goal_impact": {
            "improve_delivery_reliability": 2,
            "remove_toil": 2,
        },
        "delayed_effects": [
            {
                "after_turns": 2,
                "sre_effects": {
                    "toil_load": -2,
                    "automation_level": 1,
                },
                "team_effects": {
                    "engineering_focus": 2,
                },
            },
        ],
        "result": "The team builds a shared operational language and responds more consistently when pressure rises.",
    },
    {
        "key": "standardize_continuous_integration",
        "title": "Standardize continuous integration",
        "body": "Run every change through the same build and test checks so release reliability improves before problems reach production.",
        "turns": [4],
        "effects": {
            "delivery_predictability": 2,
            "stability": 1,
            "morale": 1,
        },
        "business_effects": {
            "engineering_cost": 3,
        },
        "team_effects": {
            "management_load": 1,
            "engineering_focus": 1,
        },
        "sre_effects": {
            "automation_level": 2,
            "observability_maturity": 1,
            "toil_load": -1,
        },
        "dora_effects": {
            "deployment_frequency": 1,
            "lead_time": -1,
            "change_failure_rate": 1,
        },
        "goal_impact": {
            "improve_delivery_reliability": 3,
            "remove_toil": 1,
        },
        "delayed_effects": [
            {
                "after_turns": 1,
                "effects": {
                    "stability": 1,
                },
                "sre_effects": {
                    "toil_load": -1,
                },
            },
        ],
        "result": "Changes are validated more consistently, which makes releases less risky.",
    },
    {
        "key": "codify_infrastructure_as_code",
        "title": "Codify infrastructure as code",
        "body": "Manage environments and service configuration in versioned code so provisioning and recovery are reproducible.",
        "turns": [4],
        "effects": {
            "stability": 2,
            "trust": 1,
        },
        "business_effects": {
            "engineering_cost": 4,
        },
        "team_effects": {
            "management_load": 1,
            "engineering_focus": 2,
        },
        "sre_effects": {
            "automation_level": 2,
            "observability_maturity": 1,
            "toil_load": -2,
        },
        "dora_effects": {
            "recovery_time": 1,
            "lead_time": -1,
        },
        "goal_impact": {
            "remove_toil": 3,
            "improve_delivery_reliability": 2,
        },
        "delayed_effects": [
            {
                "after_turns": 2,
                "effects": {
                    "technical_debt": -1,
                    "stability": 1,
                },
                "sre_effects": {
                    "automation_level": 1,
                },
            },
        ],
        "result": "The team can rebuild environments and service settings more consistently.",
    },
    {
        "key": "automate_release_rollouts",
        "title": "Automate release rollouts",
        "body": "Use staged deployments, feature flags, and rollback checks so releases are predictable and reversible.",
        "turns": [4],
        "effects": {
            "delivery_predictability": 2,
            "stability": 1,
            "trust": 1,
        },
        "business_effects": {
            "engineering_cost": 3,
        },
        "team_effects": {
            "management_load": 1,
            "engineering_focus": 2,
            "burnout_risk": -1,
        },
        "sre_effects": {
            "automation_level": 2,
            "observability_maturity": 1,
            "toil_load": -2,
        },
        "dora_effects": {
            "deployment_frequency": 2,
            "change_failure_rate": 1,
            "recovery_time": 1,
        },
        "goal_impact": {
            "improve_delivery_reliability": 3,
            "remove_toil": 2,
        },
        "delayed_effects": [
            {
                "after_turns": 1,
                "effects": {
                    "trust": 1,
                },
            },
            {
                "after_turns": 2,
                "sre_effects": {
                    "toil_load": -1,
                },
            },
        ],
        "result": "The release process becomes more predictable and safer to repeat.",
    },
]


def build_initial_state(scenario: Scenario) -> dict[str, Any]:
    turns = load_scenario_turns(scenario.key)
    first_turn = _turn_definition(turns, 1)
    state = {
        "current_turn": 1,
        "turn_management_points": TURN_MANAGEMENT_POINTS,
        "turn_management_points_remaining": TURN_MANAGEMENT_POINTS,
        "metrics": deepcopy(scenario.metrics),
        "business_metrics": deepcopy(scenario.business_metrics),
        "team_metrics": deepcopy(scenario.team_metrics),
        "dora_metrics": deepcopy(scenario.dora_metrics),
        "sre_metrics": deepcopy(scenario.sre_metrics),
        "goal_scores": deepcopy(scenario.goal_scores),
        "customers": _initial_customers(),
        "decision_counters": {},
        "decisions_taken_this_turn": [],
        "active_events": _events_for_turn(scenario, 1),
        "current_turn_definition": first_turn,
        "pending_effects": [],
        "decision_history": [],
        "event_history": [],
        "metric_history": [_history_entry(1, scenario)],
    }
    return _normalize_state(state)


def get_turn_definition(scenario: Scenario, state: dict[str, Any]) -> dict[str, Any]:
    current_turn = int(state.get("current_turn", 1))
    return _turn_definition(load_scenario_turns(scenario.key), current_turn)


def get_decision_options(scenario: Scenario, state: dict[str, Any]) -> list[dict[str, Any]]:
    current_turn = int(state.get("current_turn", 1))
    if state.get("status") == "completed":
        return []
    turn = get_turn_definition(scenario, state)
    difficulty = str(state.get("difficulty", "moderate"))
    option_count = {"easy": 2, "moderate": 3, "challenge_me": 5}.get(difficulty, 3)
    small_option_count = {"easy": 1, "moderate": 2, "challenge_me": 2}.get(difficulty, 2)
    remaining_points = int(state.get("turn_management_points_remaining", TURN_MANAGEMENT_POINTS))
    taken_keys = {str(key) for key in state.get("decisions_taken_this_turn", [])}
    enabled_forces = {str(force_key) for force_key in state.get("enabled_forces", [])}
    turn_forces = [str(turn.get("primary_force", ""))] + [str(force) for force in turn.get("secondary_forces", [])]
    options = []
    eligible_options = [
        option
        for option in _decision_pool(scenario)
        if _option_available_for_turn(option, current_turn)
    ]
    scored_options = sorted(
        eligible_options,
        key=lambda option: _decision_relevance(option, turn, current_turn, enabled_forces, turn_forces),
        reverse=True,
    )
    turn_specific_options = [
        option for option in scored_options if _option_configured_for_turn(option, current_turn)
    ]
    generic_options = [
        option for option in scored_options if not _option_configured_for_turn(option, current_turn)
    ]
    turn_specific_primary = [option for option in turn_specific_options if option.get("decision_size") != "small"]
    turn_specific_small = [option for option in turn_specific_options if option.get("decision_size") == "small"]
    generic_primary = [
        option for option in _rotate_options([opt for opt in generic_options if opt.get("decision_size") != "small"], current_turn)
    ][: max(0, option_count - len(turn_specific_primary))]
    generic_small = [
        option for option in _rotate_options([opt for opt in generic_options if opt.get("decision_size") == "small"], current_turn)
    ][: max(0, small_option_count - len(turn_specific_small))]
    for option in turn_specific_primary + generic_primary + turn_specific_small + generic_small:
        matched_forces = _option_force_matches(option, turn_forces, enabled_forces)
        cost = _decision_cost(option)
        if str(option["key"]) in taken_keys:
            continue
        options.append(
            {
                "key": option["key"],
                "title": translate_option(str(option["key"]), "title", str(option["title"]), locale=current_locale()),
                "body": translate_option(str(option["key"]), "body", str(option["body"]), locale=current_locale()),
                "turn": current_turn,
                "turn_focus": turn.get("manager_focus", []),
                "cost": cost,
                "can_afford": cost <= remaining_points,
                "matched_forces": matched_forces,
            }
        )
    return options


def apply_decision(scenario: Scenario, state: dict[str, Any], decision_key: str) -> dict[str, Any]:
    option = _find_decision_option(scenario, decision_key)
    next_state = _normalize_state(deepcopy(state), scenario)
    current_turn = int(next_state.get("current_turn", 1))
    if next_state.get("status") == "completed":
        return next_state
    if decision_key in {str(key) for key in next_state.get("decisions_taken_this_turn", [])}:
        raise ValueError(f"Decision already taken this turn: {decision_key}")

    cost = _decision_cost(option)
    remaining_points = int(next_state.get("turn_management_points_remaining", TURN_MANAGEMENT_POINTS))
    if cost > remaining_points:
        raise ValueError(f"Not enough management points for decision: {decision_key}")

    _apply_metric_effects(next_state["metrics"], option.get("effects", {}))
    _apply_metric_effects(next_state["business_metrics"], option.get("business_effects", {}), clamp=False)
    _apply_metric_effects(next_state["team_metrics"], option.get("team_effects", {}))
    _apply_metric_effects(next_state["sre_metrics"], option.get("sre_effects", {}))
    _apply_dora_effects(next_state["dora_metrics"], option.get("dora_effects", {}))
    _apply_metric_effects(next_state["goal_scores"], option.get("goal_impact", {}))
    consequences = []
    consequences.extend(_apply_repeated_decision_rules(next_state, option))

    for delayed in option.get("delayed_effects", []):
        pending = deepcopy(delayed)
        pending["due_turn"] = current_turn + int(delayed.get("after_turns", 1))
        pending["source_decision"] = decision_key
        next_state.setdefault("pending_effects", []).append(pending)

    next_state["turn_management_points_remaining"] = max(0, remaining_points - cost)
    next_state["business_metrics"]["profit_contribution"] = (
        int(next_state["business_metrics"].get("monthly_revenue", 0))
        - int(next_state["business_metrics"].get("engineering_cost", 0))
    )
    next_state["sre_metrics"]["reliability_practice"] = _reliability_practice(next_state["sre_metrics"])
    next_state.setdefault("decisions_taken_this_turn", []).append(decision_key)

    next_state.setdefault("decision_history", []).append(
        {
            "turn": current_turn,
            "decision_key": decision_key,
            "title": option["title"],
            "result": option.get("result", ""),
            "effects": option.get("effects", {}),
            "business_effects": option.get("business_effects", {}),
            "team_effects": option.get("team_effects", {}),
            "sre_effects": option.get("sre_effects", {}),
            "dora_effects": option.get("dora_effects", {}),
            "goal_impact": option.get("goal_impact", {}),
            "cost": cost,
            "summary": _decision_summary(option),
            "consequences": consequences,
        }
    )
    return next_state


def advance_turn(scenario: Scenario, state: dict[str, Any]) -> dict[str, Any]:
    next_state = _normalize_state(deepcopy(state), scenario)
    current_turn = int(next_state.get("current_turn", 1))
    total_turns = int(next_state.get("total_turns", scenario.default_turns))
    if next_state.get("status") == "completed":
        return next_state

    next_turn = min(current_turn + 1, total_turns)
    _apply_due_effects(next_state, next_turn)
    consequences = _update_customer_contracts(next_state)
    next_state["current_turn"] = next_turn
    if current_turn >= total_turns:
        next_state["status"] = "completed"
        next_state["completed_at_turn"] = current_turn
    elif next_turn >= total_turns:
        next_state["status"] = "final_turn"
    else:
        next_state["status"] = "active"
    next_state["current_turn_definition"] = _turn_definition(load_scenario_turns(scenario.key), next_turn)
    next_state["active_events"] = _events_for_turn(scenario, next_turn)
    next_state["turn_management_points_remaining"] = TURN_MANAGEMENT_POINTS
    next_state["turn_management_points"] = TURN_MANAGEMENT_POINTS
    next_state["decisions_taken_this_turn"] = []
    next_state["business_metrics"]["profit_contribution"] = (
        int(next_state["business_metrics"].get("monthly_revenue", 0))
        - int(next_state["business_metrics"].get("engineering_cost", 0))
    )
    next_state["sre_metrics"]["reliability_practice"] = _reliability_practice(next_state["sre_metrics"])
    if consequences:
        next_state.setdefault("event_history", []).extend(consequences)
    next_state.setdefault("metric_history", []).append(_history_entry(next_turn, state=next_state))
    return next_state


def _decision_relevance(
    option: dict[str, Any],
    turn: dict[str, Any],
    current_turn: int,
    enabled_forces: set[str],
    turn_forces: list[str],
) -> int:
    focus = set(turn.get("manager_focus", []))
    text = " ".join(
        [
            str(option.get("key", "")),
            str(option.get("title", "")),
            str(option.get("body", "")),
        ]
    ).lower()
    score = 0
    matched_forces = _option_force_matches(option, turn_forces, enabled_forces)
    score += len(matched_forces) * 3
    if option.get("decision_size") == "small":
        score += 1
    for item in focus:
        token = str(item).replace("_", " ")
        if any(part in text for part in token.split()):
            score += 2
    if current_turn % 4 == 0 and "reliability" in text:
        score += 2
    if current_turn % 5 == 0 and ("scaling" in text or "team" in text):
        score += 2
    return score


def _decision_cost(option: dict[str, Any]) -> int:
    if option.get("decision_size") == "small":
        base_cost = int(option.get("base_cost", 3))
        delayed = len(option.get("delayed_effects", []))
        return max(2, min(4, base_cost + min(1, delayed)))
    categories = [
        option.get("effects", {}),
        option.get("business_effects", {}),
        option.get("team_effects", {}),
        option.get("sre_effects", {}),
        option.get("goal_impact", {}),
    ]
    active_categories = len([category for category in categories if category])
    delayed = len(option.get("delayed_effects", []))
    risk_cost = 1 if option.get("risk_type") else 0
    return max(2, min(7, 1 + int(active_categories / 2) + delayed + risk_cost))


def _option_force_matches(option: dict[str, Any], turn_forces: list[str], enabled_forces: set[str]) -> list[str]:
    text = " ".join(
        [
            str(option.get("key", "")),
            str(option.get("title", "")),
            str(option.get("body", "")),
            str(option.get("result", "")),
        ]
    ).lower()
    matches: list[str] = []
    for force_key in turn_forces:
        if force_key and force_key in enabled_forces and any(keyword in text for keyword in _force_keywords(force_key)):
            matches.append(force_key)
    if matches:
        return matches
    fallback = [force_key for force_key in turn_forces if force_key in enabled_forces]
    return fallback[:2]


def _force_keywords(force_key: str) -> list[str]:
    mapping = {
        "sales_team": ["sales", "revenue", "enterprise", "prospect", "customer", "commitment", "deal"],
        "delivery_team": ["delivery", "sprint", "scope", "planning", "release", "forecast", "project"],
        "support_team": ["support", "incident", "ticket", "customer pain", "reliability", "toil", "slo"],
        "product_owner": ["product", "roadmap", "demo", "feature", "scope", "experiment"],
        "company_strategy": ["strategy", "board", "executive", "hire", "hiring", "onboarding", "scaling", "enterprise readiness"],
        "external_factors": ["security", "vendor", "cloud", "outage", "absence", "incident", "dependency"],
    }
    return mapping.get(force_key, [])


def _rotate_options(options: list[dict[str, Any]], current_turn: int) -> list[dict[str, Any]]:
    if not options:
        return options
    shift = (current_turn - 1) % len(options)
    return options[shift:] + options[:shift]


def _option_available_for_turn(option: dict[str, Any], current_turn: int) -> bool:
    configured_turns = option.get("turns", "all")
    return configured_turns == "all" or current_turn in configured_turns


def _option_configured_for_turn(option: dict[str, Any], current_turn: int) -> bool:
    configured_turns = option.get("turns", "all")
    return configured_turns != "all" and current_turn in configured_turns


def _decision_pool(scenario: Scenario) -> list[dict[str, Any]]:
    base = [deepcopy(option) for option in scenario.decision_options]
    supplemental = [deepcopy(option) for option in SUPPLEMENTAL_DECISION_OPTIONS]
    for option in supplemental:
        option.setdefault("decision_size", "small")
        option.setdefault("base_cost", 2)
    return base + supplemental


def _decision_summary(option: dict[str, Any]) -> str:
    result = str(option.get("result", ""))
    delayed = option.get("delayed_effects", [])
    if delayed:
        return f"{result} Some effects will appear in later turns."
    return result


def _normalize_state(state: dict[str, Any], scenario: Scenario | None = None) -> dict[str, Any]:
    if scenario:
        state.setdefault("metrics", deepcopy(scenario.metrics))
        state.setdefault("business_metrics", deepcopy(scenario.business_metrics))
        state.setdefault("team_metrics", deepcopy(scenario.team_metrics))
        state.setdefault("dora_metrics", deepcopy(scenario.dora_metrics))
        state.setdefault("sre_metrics", deepcopy(scenario.sre_metrics))
        state.setdefault("goal_scores", deepcopy(scenario.goal_scores))
    state.setdefault("pending_effects", [])
    state.setdefault("turn_management_points", TURN_MANAGEMENT_POINTS)
    state.setdefault("turn_management_points_remaining", int(state.get("turn_management_points", TURN_MANAGEMENT_POINTS)))
    state.setdefault("decisions_taken_this_turn", [])
    state.setdefault("decision_history", [])
    state.setdefault("event_history", [])
    state.setdefault("metric_history", [])
    state.setdefault("decision_counters", {})
    state.setdefault("customers", _initial_customers())
    return state


def _initial_customers() -> list[dict[str, Any]]:
    return [
        {
            "key": "atlas_bank",
            "name": "Atlas Bank",
            "segment": "Enterprise",
            "contract_value": 180,
            "capacity_demand": 18,
            "commitment": "Enterprise export and audit-ready dashboard permissions",
            "due_turn": 6,
            "delivered": False,
            "satisfaction": 72,
            "status": "active",
        },
        {
            "key": "brightlane_retail",
            "name": "Brightlane Retail",
            "segment": "Mid-market",
            "contract_value": 95,
            "capacity_demand": 10,
            "commitment": "Stable dashboards during campaign traffic",
            "due_turn": 4,
            "delivered": False,
            "satisfaction": 68,
            "status": "active",
        },
        {
            "key": "cobalt_ops",
            "name": "Cobalt Ops",
            "segment": "Enterprise",
            "contract_value": 130,
            "capacity_demand": 14,
            "commitment": "Reliable data exports and support response improvements",
            "due_turn": 8,
            "delivered": False,
            "satisfaction": 63,
            "status": "active",
        },
    ]


def _apply_repeated_decision_rules(state: dict[str, Any], option: dict[str, Any]) -> list[str]:
    decision_key = str(option.get("key", ""))
    risk_type = str(option.get("risk_type", ""))
    counters = state.setdefault("decision_counters", {})
    counters[decision_key] = int(counters.get(decision_key, 0)) + 1
    if risk_type:
        counters[risk_type] = int(counters.get(risk_type, 0)) + 1

    consequences = []
    if risk_type == "overtime":
        use_count = int(counters.get(risk_type, 0))
        if use_count == 3:
            _apply_metric_effects(state["metrics"], {"morale": -8})
            _apply_metric_effects(state["team_metrics"], {"burnout_risk": 12, "team_capacity": -3})
            consequences.append("The third overtime push is now visible as a sustainability problem: morale drops and burnout rises.")
        elif use_count > 3:
            _apply_metric_effects(state["metrics"], {"morale": -10, "delivery_predictability": -4})
            _apply_metric_effects(state["team_metrics"], {"headcount": -1, "team_capacity": -8, "burnout_risk": 10})
            consequences.append("Overtime abuse causes a key engineer to leave, reducing capacity and delivery predictability.")

    if risk_type == "quality_tradeoff":
        use_count = int(counters.get(risk_type, 0))
        if use_count == 2:
            _apply_metric_effects(state["metrics"], {"trust": -6, "support_load": 5, "incident_risk": 5})
            _adjust_customer_satisfaction(state, -8)
            consequences.append("Customers notice the quality trade-off and Support escalations increase.")
        elif use_count > 2:
            cancelled = _cancel_lowest_satisfaction_customer(state)
            if cancelled:
                _apply_metric_effects(state["metrics"], {"trust": -12, "strategic_alignment": -6})
                _apply_metric_effects(state["business_metrics"], {"monthly_revenue": -int(cancelled["contract_value"])}, clamp=False)
                consequences.append(f"{cancelled['name']} cancels the contract after repeated quality shortcuts.")

    if risk_type == "release_delay":
        _adjust_customer_satisfaction(state, -2)
        consequences.append("The delay costs short-term confidence, but creates space for a safer release.")

    state.setdefault("event_history", []).extend(consequences)
    return consequences


def _update_customer_contracts(state: dict[str, Any]) -> list[str]:
    customers = state.setdefault("customers", _initial_customers())
    active_customers = [customer for customer in customers if customer.get("status") == "active"]
    headcount = int(state["team_metrics"].get("headcount", 0))
    capacity_score = int(state["team_metrics"].get("team_capacity", 0))
    capacity_budget = max(1, int(headcount * capacity_score / 25))
    demand = sum(int(customer.get("capacity_demand", 0)) for customer in active_customers)
    overload = max(0, demand - capacity_budget)
    consequences = []
    current_turn = int(state.get("current_turn", 1))

    if overload:
        satisfaction_delta = -max(1, int(overload / 3))
        _adjust_customer_satisfaction(state, satisfaction_delta)
        _apply_metric_effects(state["metrics"], {"support_load": min(8, overload), "incident_risk": min(6, overload)})
        _apply_metric_effects(state["team_metrics"], {"burnout_risk": min(6, overload)})
        consequences.append("Customer demand exceeds available team capacity, increasing support pressure and burnout risk.")

    if int(state["metrics"].get("incident_risk", 0)) > 72:
        _adjust_customer_satisfaction(state, -3)
        consequences.append("High incident risk reduces customer confidence.")

    delivery_score = (
        int(state["metrics"].get("delivery_predictability", 0))
        + int(state["metrics"].get("stability", 0))
        + max(0, 100 - int(state["metrics"].get("technical_debt", 0)))
    ) / 3
    for customer in active_customers:
        if customer.get("delivered"):
            continue
        due_turn = int(customer.get("due_turn", 999))
        if current_turn >= due_turn and delivery_score >= 58 and capacity_budget >= demand:
            customer["delivered"] = True
            customer["satisfaction"] = _clamp_metric(int(customer.get("satisfaction", 0)) + 8)
            _apply_metric_effects(state["business_metrics"], {"customer_retention": 3}, clamp=False)
            consequences.append(f"{customer['name']} receives the committed outcome.")
        elif current_turn > due_turn:
            customer["satisfaction"] = _clamp_metric(int(customer.get("satisfaction", 0)) - 6)
            consequences.append(f"{customer['name']} is still waiting for a missed commitment.")

    for customer in active_customers:
        if int(customer.get("satisfaction", 0)) < 35:
            customer["status"] = "cancelled"
            _apply_metric_effects(state["business_metrics"], {"monthly_revenue": -int(customer.get("contract_value", 0))}, clamp=False)
            consequences.append(f"{customer['name']} cancels because satisfaction fell below the safe threshold.")

    active_value = sum(int(customer.get("contract_value", 0)) for customer in customers if customer.get("status") == "active")
    state["business_metrics"]["active_contract_value"] = active_value
    state["business_metrics"]["profit_contribution"] = (
        int(state["business_metrics"].get("monthly_revenue", 0))
        - int(state["business_metrics"].get("engineering_cost", 0))
    )
    state.setdefault("event_history", []).extend(consequences)
    return consequences


def _adjust_customer_satisfaction(state: dict[str, Any], delta: int) -> None:
    for customer in state.setdefault("customers", _initial_customers()):
        if customer.get("status") == "active":
            customer["satisfaction"] = _clamp_metric(int(customer.get("satisfaction", 0)) + delta)


def _cancel_lowest_satisfaction_customer(state: dict[str, Any]) -> dict[str, Any] | None:
    active_customers = [customer for customer in state.setdefault("customers", _initial_customers()) if customer.get("status") == "active"]
    if not active_customers:
        return None
    customer = min(active_customers, key=lambda item: int(item.get("satisfaction", 0)))
    customer["status"] = "cancelled"
    return customer


def _turn_definition(turns: list[dict[str, Any]], turn_number: int) -> dict[str, Any]:
    for turn in turns:
        if int(turn.get("turn", 0)) == turn_number:
            return turn
    return {
        "turn": turn_number,
        "title": f"Turn {turn_number}",
        "summary": "Continue managing the engineering organization.",
        "context": "Review the current organizational state and choose the next leadership move.",
        "decision_prompt": "What leadership move best serves the current state?",
        "signals": [],
        "manager_focus": [],
    }


def _events_for_turn(scenario: Scenario, turn_number: int) -> list[str]:
    return [event.get("title") for event in scenario.opening_events if int(event.get("turn", 1)) == turn_number]


def _history_entry(turn: int, scenario: Scenario | None = None, state: dict[str, Any] | None = None) -> dict[str, Any]:
    source = state if state is not None else {
        "metrics": scenario.metrics,
        "business_metrics": scenario.business_metrics,
        "team_metrics": scenario.team_metrics,
        "sre_metrics": scenario.sre_metrics,
        "goal_scores": scenario.goal_scores,
    }
    return {
        "turn": turn,
        "metrics": deepcopy(source.get("metrics", {})),
        "business_metrics": deepcopy(source.get("business_metrics", {})),
        "team_metrics": deepcopy(source.get("team_metrics", {})),
        "sre_metrics": deepcopy(source.get("sre_metrics", {})),
        "goal_scores": deepcopy(source.get("goal_scores", {})),
        "customers": deepcopy(source.get("customers", [])),
    }


def _find_decision_option(scenario: Scenario, decision_key: str) -> dict[str, Any]:
    for option in _decision_pool(scenario):
        if option.get("key") == decision_key:
            return option
    raise ValueError(f"Unknown decision option: {decision_key}")


def _apply_due_effects(state: dict[str, Any], next_turn: int) -> None:
    remaining = []
    for pending in state.get("pending_effects", []):
        if int(pending.get("due_turn", 0)) > next_turn:
            remaining.append(pending)
            continue
        _apply_metric_effects(state["metrics"], pending.get("effects", {}))
        _apply_metric_effects(state["business_metrics"], pending.get("business_effects", {}), clamp=False)
        _apply_metric_effects(state["team_metrics"], pending.get("team_effects", {}))
        _apply_metric_effects(state["sre_metrics"], pending.get("sre_effects", {}))
        _apply_dora_effects(state["dora_metrics"], pending.get("dora_effects", {}))
        _apply_metric_effects(state["goal_scores"], pending.get("goal_impact", {}))
    state["pending_effects"] = remaining


def _apply_metric_effects(metrics: dict[str, Any], effects: dict[str, int], *, clamp: bool = True) -> None:
    for metric, delta in effects.items():
        current = int(metrics.get(metric, 0))
        value = current + int(delta)
        metrics[metric] = _clamp_metric(value) if clamp else max(0, value)


def _apply_dora_effects(metrics: dict[str, str], effects: dict[str, int]) -> None:
    for metric, delta in effects.items():
        current = str(metrics.get(metric, "medium"))
        index = DORA_LEVELS.index(current) if current in DORA_LEVELS else 1
        metrics[metric] = DORA_LEVELS[max(0, min(len(DORA_LEVELS) - 1, index + int(delta)))]


def _reliability_practice(sre_metrics: dict[str, Any]) -> str:
    average = (
        int(sre_metrics.get("observability_maturity", 0))
        + int(sre_metrics.get("slo_health", 0))
        + int(sre_metrics.get("automation_level", 0))
        + (100 - int(sre_metrics.get("toil_load", 0)))
    ) / 4
    if average >= 80:
        return "advanced"
    if average >= 60:
        return "established"
    if average >= 40:
        return "emerging"
    return "ad hoc"


def _clamp_metric(value: int) -> int:
    return max(0, min(100, value))

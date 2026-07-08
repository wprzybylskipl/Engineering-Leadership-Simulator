from __future__ import annotations

import json
import os
from pathlib import Path

from fastapi.testclient import TestClient

from engineering_leadership_simulator.content.scenarios import get_default_scenario
from engineering_leadership_simulator.main import app
from engineering_leadership_simulator.pages import _turn_force_keys
from engineering_leadership_simulator.simulation import advance_turn, build_initial_state, get_decision_options, get_turn_definition
from engineering_leadership_simulator.storage import get_session_by_id


def _make_client(tmp_path: Path) -> TestClient:
    os.environ.pop("ELS_DATABASE_URL", None)
    os.environ["ELS_DATABASE_PATH"] = str(tmp_path / "els.db")
    return TestClient(app)


def test_landing_page_contains_core_copy() -> None:
    with _make_client(Path("data/test-landing")) as client:
        response = client.get("/")

    assert response.status_code == 200
    assert 'src="/static/project-logo.png"' in response.text
    assert "Start playing" in response.text
    assert "Turn-based leadership simulation under pressure" in response.text


def test_polish_locale_changes_shell_and_setup_copy() -> None:
    with _make_client(Path("data/test-landing")) as client:
        client.cookies.set("els-lang", "pl")
        landing_response = client.get("/")
        play_response = client.get("/play")

    assert landing_response.status_code == 200
    assert "Symulator Przywództwa Inżynierskiego" in landing_response.text
    assert "Zacznij grę" in landing_response.text
    assert "Symulacja przywództwa pod presją prowadzona turami" in landing_response.text
    assert play_response.status_code == 200
    assert "Nowa symulacja" in play_response.text
    assert "Rozpocznij symulację" in play_response.text


def test_play_page_renders() -> None:
    with _make_client(Path("data/test-play")) as client:
        response = client.get("/play")

    assert response.status_code == 200
    assert 'method="post" action="/simulations"' in response.text
    assert "Fast growing product team" in response.text
    assert "Mature platform organization" in response.text
    assert "Turnaround company" in response.text
    assert "Difficulty" in response.text
    assert 'max="30"' in response.text
    assert "In the simulation, you will manage the following stakeholders and external factors." in response.text
    assert "Scenario start date" not in response.text
    assert 'name="start_date"' not in response.text
    assert 'name="enabled_forces"' not in response.text
    assert "Sales team" in response.text
    assert "Grow the team and prepare for growing demand" in response.text
    assert "Improve processes to be more reliable and reduce delivery time" in response.text
    assert "Remove toil work to grow performance" in response.text


def test_scenario_cards_link_to_preselected_setup() -> None:
    with _make_client(Path("data/test-play-link")) as client:
        landing_response = client.get("/")
        play_response = client.get("/play?scenario_key=fast_growing_product_team")
        mature_response = client.get("/play?scenario_key=mature_platform_organization")

    assert landing_response.status_code == 200
    assert 'href="/play?scenario_key=fast_growing_product_team"' in landing_response.text
    assert 'href="/play?scenario_key=mature_platform_organization"' in landing_response.text
    assert 'href="/play?scenario_key=turnaround_company"' in landing_response.text
    assert "Fast growing product team" in landing_response.text

    assert play_response.status_code == 200
    assert 'value="fast_growing_product_team" selected' in play_response.text
    assert "Fast growth" in play_response.text
    assert mature_response.status_code == 200
    assert 'value="mature_platform_organization" selected' in mature_response.text
    assert "Stable but complex" in mature_response.text


def test_play_page_hero_uses_two_equal_columns() -> None:
    with _make_client(Path("data/test-play-layout")) as client:
        response = client.get("/play")

    assert response.status_code == 200
    assert "Go over the options and adjust the simulation to your needs." in response.text
    assert "Fast growing product team" in response.text


def test_game_creation_redirects_to_saved_board(tmp_path) -> None:
    with _make_client(tmp_path) as client:
        client.post(
            "/signup",
            data={"display_name": "Guest Player", "password": "secret-pass"},
            follow_redirects=True,
        )
        response = client.post(
            "/simulations",
            data={
                "scenario_key": "fast_growing_product_team",
                "turns": "99",
                "difficulty": "moderate",
                "prioritization": "68",
                "technical_judgment": "64",
                "communication": "72",
                "team_care": "66",
            },
            follow_redirects=False,
        )
        assert response.status_code in (303, 307)
        assert response.headers["location"].startswith("/simulations/")
        session_id = int(response.headers["location"].rsplit("/", 1)[-1])
        session = get_session_by_id(session_id)
        assert session is not None
        setup = json.loads(session.setup_json)
        state = json.loads(session.state_json)

        board_response = client.get(response.headers["location"])
        decision_response = client.post(
            f'{response.headers["location"]}/decisions',
            data={"decision_key": "negotiate_scope_for_reliability"},
            follow_redirects=False,
        )
        advance_response = client.post(f'{response.headers["location"]}/advance', follow_redirects=False)
        games_response = client.get("/my-simulations")

    assert board_response.status_code == 200
    assert "Fast growing product team" in board_response.text
    assert "Scenario and decisions" in board_response.text
    assert "Key simulation data" in board_response.text
    assert "Results so far" in board_response.text
    assert setup["turns"] == 30
    assert setup["difficulty"] == "moderate"
    expected_enabled_forces = [str(force["key"]) for force in get_default_scenario().forces if force.get("default_enabled", True)]
    assert setup["enabled_forces"] == expected_enabled_forces
    assert setup["leadership_state"] == {
        "prioritization": 68,
        "technical_judgment": 64,
        "communication": 72,
        "team_care": 66,
    }
    assert state["difficulty"] == setup["difficulty"]
    assert state["total_turns"] == setup["turns"]
    assert state["enabled_forces"] == setup["enabled_forces"]
    assert state["leadership_state"] == setup["leadership_state"]
    assert state["game_setup"] == setup
    assert games_response.status_code == 200
    assert "My simulations" in games_response.text
    assert response.headers["location"] in games_response.text
    assert decision_response.status_code in (303, 307)
    assert advance_response.status_code in (303, 307)


def test_topbar_shows_user_name_and_unique_url(tmp_path) -> None:
    with _make_client(tmp_path) as client:
        client.post(
            "/signup",
            data={"display_name": "Guest Player", "password": "secret-pass"},
            follow_redirects=True,
        )
        response = client.get("/play")

    assert response.status_code == 200
    assert "Guest Player" in response.text
    assert "/join/" in response.text
    assert "Unique URL" in response.text


def test_polish_late_turn_board_uses_translated_turn_copy(tmp_path) -> None:
    with _make_client(tmp_path) as client:
        client.cookies.set("els-lang", "pl")
        client.post(
            "/signup",
            data={"display_name": "Guest Player", "password": "secret-pass"},
            follow_redirects=True,
        )
        response = client.post(
            "/simulations",
            data={
                "scenario_key": "fast_growing_product_team",
                "turns": "20",
                "difficulty": "moderate",
                "prioritization": "68",
                "technical_judgment": "64",
                "communication": "72",
                "team_care": "66",
            },
            follow_redirects=False,
        )
        board_url = response.headers["location"]
        for _ in range(13):
            client.post(f"{board_url}/advance", follow_redirects=False)
        board_response = client.get(board_url)

    assert board_response.status_code == 200
    assert "Nieoczekiwany incydent u dostawcy chmury" in board_response.text
    assert "Incydent u dostawcy chmury powoduje częściową degradację" in board_response.text
    assert "Strona statusu dostawcy jest niejasna." in board_response.text
    assert "Unexpected cloud provider incident" not in board_response.text


def test_my_simulations_filters_closed_games_and_hides_open_link(tmp_path) -> None:
    with _make_client(tmp_path) as client:
        client.post(
            "/signup",
            data={"display_name": "Guest Player", "password": "secret-pass"},
            follow_redirects=True,
        )
        response = client.post(
            "/simulations",
            data={
                "scenario_key": "fast_growing_product_team",
                "turns": "1",
                "difficulty": "moderate",
                "prioritization": "68",
                "technical_judgment": "64",
                "communication": "72",
                "team_care": "66",
            },
            follow_redirects=False,
        )
        board_url = response.headers["location"]
        client.post(f"{board_url}/advance", follow_redirects=False)
        games_response = client.get("/my-simulations?status=closed")

    assert games_response.status_code == 200
    assert "Filter simulations" in games_response.text
    assert 'href="/my-simulations?status=closed"' in games_response.text
    assert "View summary" in games_response.text
    assert "Open simulation" not in games_response.text


def test_board_archive_groups_turns_and_shows_metric_tooltips(tmp_path) -> None:
    with _make_client(tmp_path) as client:
        client.post(
            "/signup",
            data={"display_name": "Guest Player", "password": "secret-pass"},
            follow_redirects=True,
        )
        response = client.post(
            "/simulations",
            data={
                "scenario_key": "fast_growing_product_team",
                "turns": "20",
                "difficulty": "moderate",
                "prioritization": "68",
                "technical_judgment": "64",
                "communication": "72",
                "team_care": "66",
            },
            follow_redirects=False,
        )
        board_url = response.headers["location"]
        client.post(
            f"{board_url}/decisions",
            data={"decision_key": "negotiate_scope_for_reliability"},
            follow_redirects=False,
        )
        pre_advance_board = client.get(board_url)
        client.post(f"{board_url}/advance", follow_redirects=False)
        updated_board = client.get(board_url)

    assert pre_advance_board.status_code == 200
    assert "Last decision outcome" not in pre_advance_board.text
    assert "Negotiate scope for reliability" not in pre_advance_board.text
    assert updated_board.status_code == 200
    assert "Turn 1 results" in updated_board.text
    assert "Technical debt" in updated_board.text
    assert 'title="Current revenue supported by the delivery model."' in updated_board.text


def test_summary_page_highlights_start_performance_and_end_status(tmp_path) -> None:
    with _make_client(tmp_path) as client:
        client.post(
            "/signup",
            data={"display_name": "Guest Player", "password": "secret-pass"},
            follow_redirects=True,
        )
        response = client.post(
            "/simulations",
            data={
                "scenario_key": "fast_growing_product_team",
                "turns": "1",
                "difficulty": "moderate",
                "prioritization": "68",
                "technical_judgment": "64",
                "communication": "72",
                "team_care": "66",
            },
            follow_redirects=False,
        )
        board_url = response.headers["location"]
        client.post(
            f"{board_url}/decisions",
            data={"decision_key": "negotiate_scope_for_reliability"},
            follow_redirects=False,
        )
        client.post(f"{board_url}/advance", follow_redirects=False)
        summary_response = client.get(f"{board_url}/summary")

    assert summary_response.status_code == 200
    assert "Turn" in summary_response.text
    assert "Value" in summary_response.text
    assert "Starting status" in summary_response.text
    assert "How you performed" in summary_response.text
    assert "Ending status" in summary_response.text


def test_turn_two_hiring_plan_options_match_prompt() -> None:
    scenario = get_default_scenario()
    state = build_initial_state(scenario)
    state["difficulty"] = "moderate"
    state["enabled_forces"] = [str(force["key"]) for force in scenario.forces]
    state = advance_turn(scenario, state)

    options = get_decision_options(scenario, state)
    option_titles = {str(option["title"]) for option in options}

    assert state["current_turn"] == 2
    assert "Hiring plan pressure" in state["current_turn_definition"]["title"]
    assert "Use the budget to hire two senior engineers" in option_titles
    assert "Prepare a CEO hiring and onboarding plan" in option_titles
    assert "Redistribute ownership before hiring" in option_titles


def test_turn_force_count_scales_with_difficulty() -> None:
    scenario = get_default_scenario()
    state = build_initial_state(scenario)
    turn = get_turn_definition(scenario, state)
    enabled_forces = [str(force["key"]) for force in scenario.forces]

    assert len(_turn_force_keys(turn, "easy", enabled_forces)) == 1
    assert len(_turn_force_keys(turn, "moderate", enabled_forces)) == 3
    assert len(_turn_force_keys(turn, "challenge_me", enabled_forces)) == 6


def test_turn_four_surfaces_sre_playbook_options() -> None:
    scenario = get_default_scenario()
    state = build_initial_state(scenario)
    for _ in range(3):
        state = advance_turn(scenario, state)

    option_titles = {str(option["title"]) for option in get_decision_options(scenario, state)}

    assert state["current_turn"] == 4
    assert "Write a deployment playbook" in option_titles
    assert "Create a system recovery playbook" in option_titles
    assert "Train the team on SRE practices" in option_titles


def test_turn_four_surfaces_devops_practices() -> None:
    scenario = get_default_scenario()
    state = build_initial_state(scenario)
    for _ in range(3):
        state = advance_turn(scenario, state)

    option_titles = {str(option["title"]) for option in get_decision_options(scenario, state)}

    assert state["current_turn"] == 4
    assert "Standardize continuous integration" in option_titles
    assert "Codify infrastructure as code" in option_titles
    assert "Automate release rollouts" in option_titles


def test_turn_five_surfaces_sales_demo_contract_option() -> None:
    scenario = get_default_scenario()
    state = build_initial_state(scenario)
    for _ in range(4):
        state = advance_turn(scenario, state)

    option_titles = {str(option["title"]) for option in get_decision_options(scenario, state)}

    assert state["current_turn"] == 5
    assert "Sales demo rescue" in state["current_turn_definition"]["title"]
    assert "Support Sales with the live demo" in option_titles
    assert "Run a demo rehearsal with Product" in option_titles
    assert "Prepare a demo support runbook" in option_titles


def test_guest_signup_shows_access_code(tmp_path) -> None:
    with _make_client(tmp_path) as client:
        response = client.post(
            "/signup",
            data={"display_name": "Guest Player", "password": "secret-pass"},
            follow_redirects=True,
        )

    assert response.status_code == 200
    assert "Guest access created" in response.text
    assert "http://testserver/join/" in response.text
    assert "Copy URL" in response.text
    assert "Continue to simulation setup" in response.text
    assert 'href="/play"' in response.text


def test_account_pages_have_setup_navigation(tmp_path) -> None:
    with _make_client(tmp_path) as client:
        signup_response = client.get("/signup")
        login_response = client.get("/login")

    assert signup_response.status_code == 200
    assert "Email optional" not in signup_response.text
    assert "Back to simulation setup" in signup_response.text
    assert 'href="/play"' in signup_response.text
    assert "Log in instead" in signup_response.text

    assert login_response.status_code == 200
    assert "Back to simulation setup" in login_response.text
    assert 'href="/play"' in login_response.text
    assert "Create account" in login_response.text


def test_admin_login_and_panel(tmp_path) -> None:
    with _make_client(tmp_path) as client:
        login_response = client.post(
            "/login",
            data={"identifier": "admin@example.com", "password": "admin1234"},
            follow_redirects=False,
        )
        assert login_response.status_code in (303, 307)

        admin_response = client.get("/admin")

    assert admin_response.status_code == 200
    assert 'src="/static/project-logo.png"' in admin_response.text
    assert "Admin panel" in admin_response.text
    assert "Users" in admin_response.text

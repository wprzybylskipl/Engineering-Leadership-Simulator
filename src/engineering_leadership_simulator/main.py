from pathlib import Path
import json
import os

from fastapi import FastAPI, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

from engineering_leadership_simulator.admin_pages import (
    build_admin_page_html,
    build_guest_created_page_html,
    build_join_page_html,
    build_login_page_html,
    build_signup_page_html,
)
from engineering_leadership_simulator.auth import (
    SESSION_COOKIE_NAME,
    generate_public_code,
    hash_password,
    sign_session_value,
    verify_password,
    verify_session_value,
)
from engineering_leadership_simulator.i18n import LOCALE_COOKIE_NAME, normalize_locale
from engineering_leadership_simulator.content.scenarios import get_default_scenario, load_scenarios
from engineering_leadership_simulator.email_templates import get_email_templates
from engineering_leadership_simulator.pages import (
    build_board_page_html,
    build_game_summary_page_html,
    build_landing_page_html,
    build_my_games_page_html,
    build_not_found_html,
    build_play_page_html,
    build_turn_results_page_html,
)
from engineering_leadership_simulator.simulation import advance_turn, apply_decision, build_initial_state
from engineering_leadership_simulator.storage import (
    create_game_session,
    create_user,
    delete_game_session,
    ensure_admin_user,
    get_session_by_id,
    get_user_by_email,
    get_user_by_id,
    get_user_by_public_code,
    get_user_password_hash,
    init_db,
    list_email_templates,
    list_sessions_for_user,
    list_sessions,
    list_users,
    seed_email_templates,
    save_turn_decision,
    update_user_last_login,
    update_user_status,
    update_game_session_configuration,
    update_game_session_state,
)

MAX_TURNS = 30

app = FastAPI(title="Engineering Leadership Simulator", version="0.1.0")

static_dir = Path(__file__).resolve().parent / "static"
app.mount("/static", StaticFiles(directory=static_dir), name="static")


@app.on_event("startup")
def startup() -> None:
    init_db()
    seed_email_templates(get_email_templates())
    admin_email = os.getenv("ADMIN_EMAIL", "admin@example.com")
    admin_password = os.getenv("ADMIN_PASSWORD", "admin1234")
    ensure_admin_user(email=admin_email, password_hash=hash_password(admin_password))


def _set_session(user_id: int) -> RedirectResponse:
    response = RedirectResponse(url="/play", status_code=303)
    response.set_cookie(
        SESSION_COOKIE_NAME,
        sign_session_value(user_id),
        httponly=True,
        samesite="lax",
        max_age=60 * 60 * 24 * 30,
    )
    return response


def _get_current_user(request: Request):
    session_value = request.cookies.get(SESSION_COOKIE_NAME)
    if not session_value:
        return None
    user_id = verify_session_value(session_value)
    if user_id is None:
        return None
    return get_user_by_id(user_id)


def _get_locale(request: Request) -> str:
    return normalize_locale(request.cookies.get(LOCALE_COOKIE_NAME) or request.query_params.get("lang"))


def _get_scenario_by_key(scenario_key: str):
    return next((scenario for scenario in load_scenarios() if scenario.key == scenario_key), get_default_scenario())


def _normalized_game_setup(
    *,
    scenario_key: str,
    turns: int,
    difficulty: str,
    speed: str | None,
    prioritization: int,
    technical_judgment: int,
    communication: int,
    team_care: int,
) -> dict[str, object]:
    scenario = _get_scenario_by_key(scenario_key)
    resolved_speed = speed or scenario.default_speed
    resolved_turns = max(1, min(int(turns), MAX_TURNS))
    active_forces = [str(force.get("key")) for force in scenario.forces if force.get("default_enabled", True) and force.get("key")]
    leadership_state = {
        "prioritization": prioritization,
        "technical_judgment": technical_judgment,
        "communication": communication,
        "team_care": team_care,
    }
    return {
        "scenario_key": scenario_key,
        "scenario_name": scenario.name,
        "turns": resolved_turns,
        "speed": resolved_speed,
        "difficulty": difficulty,
        "enabled_forces": active_forces,
        "leadership_state": leadership_state,
    }


def _apply_setup_to_state(state: dict[str, object], setup: dict[str, object]) -> dict[str, object]:
    enriched_state = dict(state)
    enriched_state["scenario_key"] = setup["scenario_key"]
    enriched_state["speed"] = setup["speed"]
    enriched_state["difficulty"] = setup["difficulty"]
    enriched_state["total_turns"] = int(setup["turns"])
    enriched_state["enabled_forces"] = list(setup["enabled_forces"])
    enriched_state["leadership_state"] = dict(setup["leadership_state"])
    enriched_state["game_setup"] = setup
    return enriched_state


def _session_is_editable(state: dict[str, object]) -> bool:
    decisions = state.get("decision_history", [])
    return int(state.get("current_turn", 1)) <= 1 and not decisions


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/")
def root(request: Request) -> HTMLResponse:
    return HTMLResponse(build_landing_page_html(locale=_get_locale(request)))


@app.get("/play")
def play(request: Request) -> HTMLResponse:
    scenario_key = request.query_params.get("scenario_key")
    return HTMLResponse(build_play_page_html(_get_current_user(request), scenario_key=scenario_key, locale=_get_locale(request)))


@app.get("/my-games")
def my_games_legacy() -> RedirectResponse:
    return RedirectResponse(url="/my-simulations", status_code=303)


@app.get("/my-simulations")
def my_simulations(request: Request) -> HTMLResponse:
    user = _get_current_user(request)
    if not user:
        return RedirectResponse(url="/login", status_code=303)
    status_filter = request.query_params.get("status", "all")
    return HTMLResponse(
        build_my_games_page_html(
            list_sessions_for_user(user.id),
            current_user=user,
            status_filter=status_filter,
            locale=_get_locale(request),
        )
    )


@app.post("/games")
def create_game_legacy(
    request: Request,
    scenario_key: str = Form(...),
    turns: int = Form(...),
    difficulty: str = Form(...),
    speed: str | None = Form(None),
    prioritization: int = Form(...),
    technical_judgment: int = Form(...),
    communication: int = Form(...),
    team_care: int = Form(...),
) -> RedirectResponse:
    return create_simulation(
        request=request,
        scenario_key=scenario_key,
        turns=turns,
        difficulty=difficulty,
        speed=speed,
        prioritization=prioritization,
        technical_judgment=technical_judgment,
        communication=communication,
        team_care=team_care,
    )


@app.post("/simulations")
def create_simulation(
    request: Request,
    scenario_key: str = Form(...),
    turns: int = Form(...),
    difficulty: str = Form(...),
    speed: str | None = Form(None),
    prioritization: int = Form(...),
    technical_judgment: int = Form(...),
    communication: int = Form(...),
    team_care: int = Form(...),
) -> RedirectResponse:
    user = _get_current_user(request)
    if not user:
        return RedirectResponse(url="/signup", status_code=303)

    setup = _normalized_game_setup(
        scenario_key=scenario_key,
        turns=turns,
        difficulty=difficulty,
        speed=speed,
        prioritization=prioritization,
        technical_judgment=technical_judgment,
        communication=communication,
        team_care=team_care,
    )
    scenario = _get_scenario_by_key(str(setup["scenario_key"]))
    state = _apply_setup_to_state(build_initial_state(scenario), setup)
    session = create_game_session(user_id=user.id, scenario_key=scenario_key, setup=setup, state=state)
    return RedirectResponse(url=f"/simulations/{session.id}", status_code=303)


@app.get("/games/{session_id}")
def game_board_legacy(session_id: int) -> RedirectResponse:
    return RedirectResponse(url=f"/simulations/{session_id}", status_code=303)


@app.get("/simulations/{session_id}")
def simulation_board(request: Request, session_id: int) -> HTMLResponse:
    user = _get_current_user(request)
    if not user:
        return HTMLResponse(build_not_found_html(locale=_get_locale(request)), status_code=404)

    session = get_session_by_id(session_id)
    if not session or (session.user_id != user.id and user.role != "admin"):
        return HTMLResponse(build_not_found_html(locale=_get_locale(request)), status_code=404)

    scenario = _get_scenario_by_key(session.scenario_key)
    setup = json.loads(session.setup_json)
    state = json.loads(session.state_json)
    total_turns = int(state.get("total_turns", setup.get("turns", scenario.default_turns)))
    if int(state.get("current_turn", 1)) >= total_turns and state.get("status") != "completed":
        state["total_turns"] = total_turns
        state["status"] = "completed"
        state["completed_at_turn"] = int(state.get("current_turn", 1))
        update_game_session_state(session.id, state)
        session = get_session_by_id(session_id)

    return HTMLResponse(build_board_page_html(session, current_user=user, locale=_get_locale(request)))


@app.get("/games/{session_id}/edit")
def edit_game_settings_legacy(session_id: int) -> RedirectResponse:
    return RedirectResponse(url=f"/simulations/{session_id}/edit", status_code=303)


@app.get("/simulations/{session_id}/edit")
def edit_simulation_settings(request: Request, session_id: int) -> HTMLResponse:
    user = _get_current_user(request)
    if not user:
        return RedirectResponse(url="/login", status_code=303)

    session = get_session_by_id(session_id)
    if not session or (session.user_id != user.id and user.role != "admin"):
        return HTMLResponse(build_not_found_html(locale=_get_locale(request)), status_code=404)

    state = json.loads(session.state_json)
    if not _session_is_editable(state):
        return RedirectResponse(url=f"/simulations/{session.id}", status_code=303)

    setup = json.loads(session.setup_json)
    return HTMLResponse(build_play_page_html(user, setup=setup, session_id=session.id, locale=_get_locale(request)))


@app.get("/games/{session_id}/summary")
def game_summary_legacy(session_id: int) -> RedirectResponse:
    return RedirectResponse(url=f"/simulations/{session_id}/summary", status_code=303)


@app.get("/simulations/{session_id}/summary")
def simulation_summary(request: Request, session_id: int) -> HTMLResponse:
    user = _get_current_user(request)
    if not user:
        return HTMLResponse(build_not_found_html(locale=_get_locale(request)), status_code=404)

    session = get_session_by_id(session_id)
    if not session or (session.user_id != user.id and user.role != "admin"):
        return HTMLResponse(build_not_found_html(locale=_get_locale(request)), status_code=404)

    return HTMLResponse(build_game_summary_page_html(session, current_user=user, locale=_get_locale(request)))


@app.get("/simulations/{session_id}/turns/{turn_number}")
def simulation_turn_results(request: Request, session_id: int, turn_number: int) -> HTMLResponse:
    user = _get_current_user(request)
    if not user:
        return HTMLResponse(build_not_found_html(locale=_get_locale(request)), status_code=404)

    session = get_session_by_id(session_id)
    if not session or (session.user_id != user.id and user.role != "admin"):
        return HTMLResponse(build_not_found_html(locale=_get_locale(request)), status_code=404)

    return HTMLResponse(build_turn_results_page_html(session, turn_number, current_user=user, locale=_get_locale(request)))


@app.post("/games/{session_id}/settings")
def update_game_settings_legacy(
    request: Request,
    session_id: int,
    scenario_key: str = Form(...),
    turns: int = Form(...),
    difficulty: str = Form(...),
    speed: str | None = Form(None),
    prioritization: int = Form(...),
    technical_judgment: int = Form(...),
    communication: int = Form(...),
    team_care: int = Form(...),
) -> RedirectResponse:
    return update_simulation_settings(
        request=request,
        session_id=session_id,
        scenario_key=scenario_key,
        turns=turns,
        difficulty=difficulty,
        speed=speed,
        prioritization=prioritization,
        technical_judgment=technical_judgment,
        communication=communication,
        team_care=team_care,
    )


@app.post("/simulations/{session_id}/settings")
def update_simulation_settings(
    request: Request,
    session_id: int,
    scenario_key: str = Form(...),
    turns: int = Form(...),
    difficulty: str = Form(...),
    speed: str | None = Form(None),
    prioritization: int = Form(...),
    technical_judgment: int = Form(...),
    communication: int = Form(...),
    team_care: int = Form(...),
) -> RedirectResponse:
    user = _get_current_user(request)
    if not user:
        return RedirectResponse(url="/login", status_code=303)

    session = get_session_by_id(session_id)
    if not session or (session.user_id != user.id and user.role != "admin"):
        raise HTTPException(status_code=404, detail="Game not found")

    current_state = json.loads(session.state_json)
    if not _session_is_editable(current_state):
        return RedirectResponse(url=f"/simulations/{session.id}", status_code=303)

    setup = _normalized_game_setup(
        scenario_key=scenario_key,
        turns=turns,
        difficulty=difficulty,
        speed=speed,
        prioritization=prioritization,
        technical_judgment=technical_judgment,
        communication=communication,
        team_care=team_care,
    )
    scenario = _get_scenario_by_key(str(setup["scenario_key"]))
    next_state = _apply_setup_to_state(build_initial_state(scenario), setup)
    update_game_session_configuration(session.id, setup, next_state)
    return RedirectResponse(url="/my-simulations", status_code=303)


@app.post("/games/{session_id}/decisions")
def submit_decision_legacy(request: Request, session_id: int, decision_key: str = Form(...)) -> RedirectResponse:
    return submit_simulation_decision(request=request, session_id=session_id, decision_key=decision_key)


@app.post("/simulations/{session_id}/decisions")
def submit_simulation_decision(request: Request, session_id: int, decision_key: str = Form(...)) -> RedirectResponse:
    user = _get_current_user(request)
    if not user:
        return RedirectResponse(url="/login", status_code=303)

    session = get_session_by_id(session_id)
    if not session or (session.user_id != user.id and user.role != "admin"):
        raise HTTPException(status_code=404, detail="Game not found")

    scenario = _get_scenario_by_key(session.scenario_key)
    state = json.loads(session.state_json)
    setup = json.loads(session.setup_json)
    state.setdefault("total_turns", int(setup.get("turns", scenario.default_turns)))
    if state.get("status") == "completed":
        return RedirectResponse(url=f"/simulations/{session.id}", status_code=303)
    turn_number = int(state.get("current_turn", 1))
    try:
        next_state = apply_decision(scenario, state, decision_key)
    except ValueError:
        return RedirectResponse(url=f"/simulations/{session.id}", status_code=303)
    save_turn_decision(
        session_id=session.id,
        turn_number=turn_number,
        decision_key=decision_key,
        payload={"state_before": state, "state_after": next_state},
    )
    update_game_session_state(session.id, next_state)
    return RedirectResponse(url=f"/simulations/{session.id}", status_code=303)


@app.post("/games/{session_id}/advance")
def advance_simulation_turn_legacy(request: Request, session_id: int) -> RedirectResponse:
    return advance_simulation_turn(request=request, session_id=session_id)


@app.post("/simulations/{session_id}/advance")
def advance_simulation_turn(request: Request, session_id: int) -> RedirectResponse:
    user = _get_current_user(request)
    if not user:
        return RedirectResponse(url="/login", status_code=303)

    session = get_session_by_id(session_id)
    if not session or (session.user_id != user.id and user.role != "admin"):
        raise HTTPException(status_code=404, detail="Simulation not found")

    scenario = _get_scenario_by_key(session.scenario_key)
    state = json.loads(session.state_json)
    setup = json.loads(session.setup_json)
    state.setdefault("total_turns", int(setup.get("turns", scenario.default_turns)))
    if state.get("status") == "completed":
        return RedirectResponse(url=f"/simulations/{session.id}", status_code=303)

    completed_turn = int(state.get("current_turn", 1))
    next_state = advance_turn(scenario, state)
    update_game_session_state(session.id, next_state)
    return RedirectResponse(url=f"/simulations/{session.id}/turns/{completed_turn}", status_code=303)


@app.post("/games/{session_id}/delete")
def remove_game_legacy(request: Request, session_id: int) -> RedirectResponse:
    return remove_simulation(request=request, session_id=session_id)


@app.post("/simulations/{session_id}/delete")
def remove_simulation(request: Request, session_id: int) -> RedirectResponse:
    user = _get_current_user(request)
    if not user:
        return RedirectResponse(url="/login", status_code=303)

    session = get_session_by_id(session_id)
    if not session or (session.user_id != user.id and user.role != "admin"):
        raise HTTPException(status_code=404, detail="Game not found")

    delete_game_session(session.id)
    return RedirectResponse(url="/my-simulations", status_code=303)


@app.get("/signup")
def signup_form(request: Request) -> HTMLResponse:
    return HTMLResponse(build_signup_page_html(locale=_get_locale(request)))


@app.post("/signup")
def signup(
    request: Request,
    display_name: str = Form(...),
    password: str = Form(...),
) -> RedirectResponse:
    public_code = generate_public_code()
    user = create_user(
        email=None,
        display_name=display_name.strip(),
        password_hash=hash_password(password),
        auth_type="guest",
        public_code=public_code,
    )
    update_user_last_login(user.id)
    join_url = str(request.url_for("join_form", public_code=public_code))
    response = HTMLResponse(build_guest_created_page_html(public_code, join_url, locale=_get_locale(request)))
    response.set_cookie(
        SESSION_COOKIE_NAME,
        sign_session_value(user.id),
        httponly=True,
        samesite="lax",
        max_age=60 * 60 * 24 * 30,
    )
    return response


@app.get("/login")
def login_form(request: Request) -> HTMLResponse:
    return HTMLResponse(build_login_page_html(locale=_get_locale(request)))


@app.post("/login")
def login(identifier: str = Form(...), password: str = Form(...)) -> RedirectResponse:
    user = get_user_by_email(identifier.strip()) or get_user_by_public_code(identifier.strip())
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    password_hash = get_user_password_hash(user.id)
    if not password_hash or not verify_password(password, password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    update_user_last_login(user.id)
    return _set_session(user.id)


@app.get("/logout")
def logout() -> RedirectResponse:
    response = RedirectResponse(url="/", status_code=303)
    response.delete_cookie(SESSION_COOKIE_NAME)
    return response


@app.get("/join/{public_code}")
def join_form(request: Request, public_code: str) -> HTMLResponse:
    user = get_user_by_public_code(public_code)
    if not user:
        return HTMLResponse(build_not_found_html(locale=_get_locale(request)), status_code=404)
    return HTMLResponse(build_join_page_html(public_code, locale=_get_locale(request)))


@app.post("/join/{public_code}")
def join(public_code: str, password: str = Form(...)) -> RedirectResponse:
    user = get_user_by_public_code(public_code)
    if not user:
        raise HTTPException(status_code=404, detail="Guest access not found")
    password_hash = get_user_password_hash(user.id)
    if not password_hash or not verify_password(password, password_hash):
        raise HTTPException(status_code=401, detail="Invalid guest password")
    update_user_last_login(user.id)
    return _set_session(user.id)


@app.get("/admin")
def admin(request: Request) -> HTMLResponse:
    user = _get_current_user(request)
    if not user or user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return HTMLResponse(
        build_admin_page_html(
            users=list_users(),
            sessions=list_sessions(),
            templates=list_email_templates(),
            locale=_get_locale(request),
        )
    )


@app.post("/admin/users/{user_id}/toggle")
def admin_toggle_user(request: Request, user_id: int) -> RedirectResponse:
    user = _get_current_user(request)
    if not user or user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    target = get_user_by_id(user_id)
    if not target:
        raise HTTPException(status_code=404, detail="User not found")
    new_status = "suspended" if target.status == "active" else "active"
    update_user_status(user_id, new_status)
    return RedirectResponse(url="/admin", status_code=303)

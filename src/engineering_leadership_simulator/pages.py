from __future__ import annotations

import json
from html import escape

from engineering_leadership_simulator.i18n import LOCALE_COOKIE_NAME, current_locale, set_locale, t, translate_option, translate_scenario_value, translate_turn_value
from engineering_leadership_simulator.content.scenarios import Scenario, get_default_scenario, load_scenarios
from engineering_leadership_simulator.simulation import build_initial_state, get_decision_options, get_turn_definition
from engineering_leadership_simulator.storage import GameSessionRecord, UserRecord


def build_landing_page_html(*, locale: str = "en") -> str:
    set_locale(locale)
    scenario = get_default_scenario()
    scenarios = load_scenarios()
    scenario_list_html = _scenario_preview_list_html(scenarios)
    business_signals = [
        ("Enterprise prospect asks for SSO by Friday", "Negotiate phased scope or commit a spike"),
        ("Sales promises a custom dashboard", "Protect roadmap or create a discovery lane"),
        ("Customer success escalates renewal risk", "Triages support debt or pause feature work"),
        ("Finance requests lower cloud spend this month", "Optimize cost or defer until after launch"),
        ("Product asks to move beta two weeks earlier", "Cut scope or challenge the timeline"),
        ("CEO wants a board-ready delivery forecast", "Expose uncertainty or publish a firm date"),
        ("Marketing schedules a campaign demo", "Demo a reliable slice or accept demo risk"),
        ("Partner team needs an integration estimate", "Commit capacity or request technical discovery"),
        ("VIP account requests audit exports", "Build custom path or invest in platform capability"),
        ("New market launch needs localization", "Sequence market work or split the team"),
        ("Procurement asks for security evidence", "Staff compliance work or delay the deal"),
        ("Support reports a churn-risk customer", "Create escalation rotation or keep ad hoc handling"),
        ("Product owner adds workflow automation", "Reprioritize backlog or push back on scope"),
        ("Revenue team requests usage analytics", "Ship lightweight metrics or design a durable model"),
        ("Account manager needs migration help", "Allocate engineering time or train support"),
        ("Legal asks for retention controls", "Treat as compliance blocker or schedule later"),
        ("Investor update needs traction numbers", "Prepare data story or focus on delivery"),
        ("Operations asks for admin bulk actions", "Build internal tooling or keep manual process"),
        ("Customer advisory board requests roadmap clarity", "Share trade-offs or promise target dates"),
        ("Expansion deal depends on permission groups", "Generalize permissions or add account-specific rules"),
        ("Sales asks for a one-off import path", "Automate safely or run a controlled manual import"),
        ("Product wants experiment flags this sprint", "Build minimal flags or wait for observability"),
        ("Leadership asks for hiring plan impact", "Model capacity honestly or overcommit delivery"),
        ("Design requests polish before launch", "Improve UX quality or protect backend stability"),
        ("Customer success wants office hours", "Reserve team capacity or keep interrupts informal"),
        ("Channel partner needs API documentation", "Document current API or delay partner rollout"),
        ("Finance flags low margin on enterprise plan", "Reduce toil or revisit support commitments"),
        ("Product requests mobile parity", "Split delivery or define a narrower release"),
        ("Sales asks to accept a risky SLA", "Negotiate reliability terms or fund SRE work"),
        ("Executive sponsor wants launch confidence", "Show readiness gaps or claim green status"),
    ]
    system_signals = [
        ("Latency spike detected in the core service", "Contain incident or pause feature deploys"),
        ("Error budget burn reaches 70 percent", "Slow releases or accept reliability risk"),
        ("Database migration locks a hot table", "Rollback quickly or finish under observation"),
        ("Queue backlog doubles after campaign traffic", "Scale workers or shed noncritical work"),
        ("Payment webhook failures increase", "Patch integration or investigate root cause"),
        ("CI pipeline turns flaky on main branch", "Stop the line or tolerate reruns"),
        ("Feature flag service times out", "Fail closed or degrade gracefully"),
        ("On-call reports alert fatigue", "Tune alerts or rotate responders more often"),
        ("Cache hit rate drops after deploy", "Rollback cache change or optimize configuration"),
        ("Security advisory affects a dependency", "Patch immediately or assess exploitability first"),
        ("Search index lag exceeds customer SLA", "Prioritize recovery or communicate delay"),
        ("Memory leak appears in worker pool", "Restart tactically or assign root-cause owner"),
        ("Release train misses test coverage gate", "Hold release or accept defect risk"),
        ("Third-party API returns intermittent 500s", "Add fallback path or wait for provider"),
        ("SLO dashboard shows regional degradation", "Route traffic or investigate capacity"),
        ("Authentication errors rise after config change", "Rollback config or hotfix token handling"),
        ("Background job retries saturate database", "Throttle jobs or add infrastructure capacity"),
        ("Logging volume exceeds budget", "Sample logs or preserve observability"),
        ("Staging data drift hides production bug", "Refresh fixtures or test directly in prod-like env"),
        ("Incident postmortem action remains overdue", "Fund prevention or keep roadmap velocity"),
        ("Legacy service has no clear owner", "Assign ownership or defer modernization"),
        ("Deployment frequency drops for two weeks", "Reduce batch size or add process checkpoints"),
        ("Mean recovery time worsens after incidents", "Practice response or invest in automation"),
        ("Load test fails at enterprise target", "Optimize path or renegotiate launch promise"),
        ("Secrets rotation breaks one integration", "Fix automation or rotate manually"),
        ("Backup restore test exposes gap", "Stop feature work or accept operational risk"),
        ("Monitoring misses a customer-visible outage", "Improve signals or rely on support reports"),
        ("Schema change creates compatibility risk", "Add migration guardrails or coordinate release"),
        ("Support tool runs privileged queries manually", "Automate safely or keep controlled access"),
        ("Critical path has no rollback plan", "Design rollback or proceed with manual fallback"),
    ]
    return _render_shell(
        body_class="page-home",
        topbar_note=t("Turn-based leadership simulation under pressure"),
        inner=f"""
      <main class="hero hero-home">
        <section class="hero-copy">
          <p class="eyebrow">{t("Lead the system, not just the sprint")}</p>
          <h1>{t("Make the hard trade-offs that shape engineering teams.")}</h1>
          <p class="lede">
            {t("Every turn tests how you balance delivery, reliability, technical debt, team morale, and stakeholder pressure. The simulation starts with a dated scenario and a fixed campaign length so the player can return at their own pace.")}
          </p>

          <div class="feature-grid">
            <div class="feature-card">
              <span class="feature-label">{t("Measure")}</span>
              <strong>{t("Leadership skill")}</strong>
              <span>{t("Prioritization, judgment, delegation, and incident response.")}</span>
            </div>
            <div class="feature-card">
              <span class="feature-label">{t("Simulate")}</span>
              <strong>{t("Organizational pressure")}</strong>
              <span>{t("Requests, outages, morale shifts, and compound consequences.")}</span>
            </div>
            <div class="feature-card">
              <span class="feature-label">{t("Learn")}</span>
              <strong>{t("Real trade-offs")}</strong>
              <span>{t("Short-term wins can create long-term failures or resilience.")}</span>
            </div>
          </div>

          <div class="actions">
            <a class="start-button" href="/play">{t("Start playing")}</a>
            <a class="ghost-link" href="/signup">{t("Create account")}</a>
          </div>
        </section>

        <aside class="hero-panel">
          <div class="status-card status-card-large">
              <div class="status-header">{t("Available scenarios")}</div>
            <div class="scenario-preview-list">
              {scenario_list_html}
            </div>
          </div>

          <div class="signal-strip terminal-feed-card">
            <div class="terminal-feed-header">
              <span>{t("Live inflow")}</span>
              <em>{t("request / event / decision")}</em>
            </div>
            <div class="terminal-feed-log" data-terminal-log aria-live="polite">
              <div class="terminal-entry terminal-business">
                <span>{t("Business request")}</span>
                <strong>Ship the next feature by Friday</strong>
                <small>{t("Decision:")} negotiate scope or protect reliability</small>
              </div>
              <div class="terminal-entry terminal-system">
                <span>{t("System event")}</span>
                <strong>Latency spike detected in the core service</strong>
                <small>{t("Decision:")} contain incident or pause feature deploys</small>
              </div>
            </div>
          </div>
        </aside>
      </main>
      <script type="application/json" id="terminal-signal-data">
        {_terminal_signal_json(business_signals, system_signals)}
      </script>
      <script>
        (() => {{
          const dataNode = document.getElementById("terminal-signal-data");
          if (!dataNode) return;

          const feeds = JSON.parse(dataNode.textContent);
          const log = document.querySelector("[data-terminal-log]");
          if (!log) return;

          const sources = [
            {{ name: "business", label: "Business request", className: "terminal-business", index: 0 }},
            {{ name: "system", label: "System event", className: "terminal-system", index: 0 }},
          ];
          let sourceIndex = 0;

          const trimLog = () => {{
            while (log.children.length > 5) {{
              log.removeChild(log.firstElementChild);
            }}
            log.scrollTop = log.scrollHeight;
          }};

          const typeEntry = () => {{
            const source = sources[sourceIndex];
            const items = feeds[source.name] || [];
            if (items.length === 0) return;

            const item = items[source.index];
            const entry = document.createElement("div");
            entry.className = `terminal-entry ${{source.className}} active`;
            entry.innerHTML = `<span>${{source.label}}</span><strong></strong><small>Decision: analyzing inflow...</small>`;
            log.appendChild(entry);
            trimLog();

            const line = entry.querySelector("strong");
            const decision = entry.querySelector("small");
            let charIndex = 0;
            const writeChar = () => {{
              line.textContent = item.signal.slice(0, charIndex);
              log.scrollTop = log.scrollHeight;

              if (charIndex < item.signal.length) {{
                charIndex += 1;
                window.setTimeout(writeChar, 18 + Math.random() * 22);
                return;
              }}

              entry.classList.remove("active");
              decision.textContent = `Decision: ${{item.decision}}`;
              source.index = (source.index + 1) % items.length;
              sourceIndex = (sourceIndex + 1) % sources.length;
              window.setTimeout(typeEntry, 1250);
            }};

            writeChar();
          }};

          window.setTimeout(typeEntry, 400);
        }})();
      </script>
""",
    )


def build_play_page_html(
    current_user: UserRecord | None = None,
    *,
    scenario_key: str | None = None,
    setup: dict[str, object] | None = None,
    session_id: int | None = None,
    locale: str = "en",
) -> str:
    set_locale(locale)
    scenarios = load_scenarios()
    default = get_default_scenario()
    selected_setup = setup
    if selected_setup is None:
        selected_scenario = _find_scenario(scenario_key or default.key)
        selected_setup = _default_setup(selected_scenario)
    else:
        selected_scenario = _find_scenario(str(selected_setup.get("scenario_key", default.key)))
    leadership_state = selected_setup.get("leadership_state", {})
    options = "\n".join(_scenario_option_html(scenario, scenario.key == selected_scenario.key) for scenario in scenarios)
    active_force_keys = {str(force_key) for force_key in selected_setup.get("enabled_forces", [])}
    force_cards = "\n".join(_force_info_html(force, active_force_keys=active_force_keys) for force in selected_scenario.forces)
    strategic_goals = "\n".join(
        _strategic_goal_html(index, goal) for index, goal in enumerate(selected_scenario.strategic_goals, start=1)
    )
    story = selected_scenario.story
    scenario_teaser = translate_scenario_value(str(story.get("first_week_brief", selected_scenario.description)))
    account_html = _account_access_html(current_user)
    user_menu_html = _user_menu_html(current_user)
    form_action = f"/simulations/{session_id}/settings" if session_id is not None else "/simulations"
    heading = t("Simulation settings") if session_id is not None else t("New simulation")
    submit_label = t("Save simulation settings") if session_id is not None else t("Start simulation")
    selected_difficulty = str(selected_setup.get("difficulty", selected_scenario.default_difficulty))
    return _render_shell(
        body_class="page-setup theme-atlas",
        topbar_note=heading,
        current_user=current_user,
        inner=f"""
      <main class="setup-page">
        <nav class="breadcrumb" aria-label="Breadcrumb">
          <a href="/">{t("Home")}</a>
          <span>/</span>
          <span>{heading}</span>
        </nav>

        <section class="setup-hero">
          <div>
            <p class="lede">
              {t("Go over the options and adjust the simulation to your needs.")}
            </p>
          </div>
            <div class="setup-intro-card">
            <strong>{translate_scenario_value(selected_scenario.name)}</strong>
            <p>
              {translate_scenario_value(str(story.get("opening", selected_scenario.description)))}
            </p>
          </div>
        </section>

        <form class="setup-card" method="post" action="{form_action}">
          {user_menu_html}
          {account_html}

          <div class="setup-block">
            <span class="panel-label">{t("Scenario")}</span>
            <p class="setup-help">{t("Choose the company context for this run.")}</p>
            <select class="setup-input scenario-select" name="scenario_key">
              {options}
            </select>
            <div class="setup-scenario">
              <strong>{translate_scenario_value(selected_scenario.name)}</strong>
              <p>{translate_scenario_value(selected_scenario.description)}</p>
              <p class="setup-scenario-intro">{t("The management board has set up the following goals for you to achieve.")}</p>
              <div class="strategic-goal-list">
                {strategic_goals}
              </div>
            </div>
          </div>

          <div class="setup-block">
            <span class="panel-label">{t("Turns")}</span>
            <p class="setup-help">{t("Default campaign length is {turns} turns, capped at 30 turns max.", turns=selected_scenario.default_turns)}</p>
            <input class="setup-input" name="turns" type="number" value="{min(int(selected_setup.get("turns", selected_scenario.default_turns)), 30)}" min="1" max="30" step="1" />
          </div>

          <div class="setup-block">
            <span class="panel-label">{t("Difficulty")}</span>
            <p class="setup-help">{t("Pick the challenge level for this run.")}</p>
            <select class="setup-input" name="difficulty">
              <option value="easy"{" selected" if selected_difficulty == "easy" else ""}>{t("Easy")}</option>
              <option value="moderate"{" selected" if selected_difficulty == "moderate" else ""}>{t("Moderate")}</option>
              <option value="challenge_me"{" selected" if selected_difficulty == "challenge_me" else ""}>{t("Challenge me")}</option>
            </select>
          </div>

          <div class="setup-block">
            <span class="panel-label">{t("Leadership state")}</span>
            <p class="setup-help">{t("Preset values are on a 0 to 100 scale and can be adjusted.")}</p>
            <div class="slider-grid">
              <label class="slider-field">
                <span>{t("Prioritization")}</span>
                <input name="prioritization" type="range" min="0" max="100" value="{leadership_state.get("prioritization", 68)}" />
              </label>
              <label class="slider-field">
                <span>{t("Technical judgment")}</span>
                <input name="technical_judgment" type="range" min="0" max="100" value="{leadership_state.get("technical_judgment", 64)}" />
              </label>
              <label class="slider-field">
                <span>{t("Communication")}</span>
                <input name="communication" type="range" min="0" max="100" value="{leadership_state.get("communication", 72)}" />
              </label>
              <label class="slider-field">
                <span>{t("Team care")}</span>
                <input name="team_care" type="range" min="0" max="100" value="{leadership_state.get("team_care", 66)}" />
              </label>
            </div>
          </div>

          <div class="setup-block">
            <span class="panel-label">{t("Forces acting on the team")}</span>
            <p class="setup-help">{t("In the simulation, you will manage the following stakeholders and external factors.")}</p>
            <div class="checkbox-grid force-info-grid">
              {force_cards}
            </div>
          </div>

          <div class="setup-block">
            <span class="panel-label">{t("On the next day you may expect")}</span>
            <p class="scenario-context">
              {scenario_teaser}
            </p>
          </div>

          <div class="actions">
            <button class="start-button" type="submit">{submit_label}</button>
          </div>
        </form>
      </main>
""",
    )


def build_board_page_html(
    session: GameSessionRecord | None = None,
    current_user: UserRecord | None = None,
    *,
    locale: str = "en",
) -> str:
    set_locale(locale)
    scenario = _find_scenario(session.scenario_key) if session else get_default_scenario()
    setup = json.loads(session.setup_json) if session else _default_setup(scenario)
    state = json.loads(session.state_json) if session else _initial_state(scenario)
    current_turn = int(state.get("current_turn", 1))
    total_turns = int(state.get("total_turns", setup.get("turns", scenario.default_turns)))
    scenario_label = translate_scenario_value(str(setup.get("scenario_name", scenario.name)))
    turn = get_turn_definition(scenario, state)
    force_logos = _force_logos_by_name(scenario)
    events_html = _turn_step_html(
        scenario.key,
        turn,
        force_logos,
        str(state.get("difficulty", setup.get("difficulty", scenario.default_difficulty))),
        list(state.get("enabled_forces", setup.get("enabled_forces", []))),
        locale=locale,
    )
    is_completed = state.get("status") == "completed"
    decisions_html = "\n".join(
        _decision_option_html(option, session.id if session else None) for option in get_decision_options(scenario, state)
    ) or _no_decisions_html(is_completed)
    metrics = state.get("metrics", scenario.metrics)
    business_metrics = state.get("business_metrics", scenario.business_metrics)
    team_metrics = state.get("team_metrics", scenario.team_metrics)
    dora_metrics = state.get("dora_metrics", scenario.dora_metrics)
    sre_metrics = state.get("sre_metrics", scenario.sre_metrics)
    goal_scores = state.get("goal_scores", scenario.goal_scores)
    progress_value = min(100, max(0, int((current_turn / max(total_turns, 1)) * 100)))
    trend_points = _trend_points(state.get("metric_history", []), metrics)
    goal_progress_html = _goal_progress_cards_html(scenario, state.get("metric_history", []), goal_scores)
    chart_labels = _chart_labels(state.get("metric_history", []))
    decision_log_html = _decision_log_html(state.get("decision_history", []), session.id if session else None, current_turn)
    capacity_income_html = _capacity_income_html(metrics, business_metrics, team_metrics)
    commitments_html = _commitments_backlog_html(state.get("customers", []))
    operational_metrics_html = _operational_metrics_html(metrics, team_metrics)
    business_execution_html = _business_execution_html(metrics, business_metrics, team_metrics, state.get("customers", []))
    system_metrics_html = _organization_metrics_html(business_metrics, team_metrics, dora_metrics, sre_metrics)
    points_remaining = int(state.get("turn_management_points_remaining", 10))
    current_turn_actions_html = _current_turn_actions_html(state.get("decision_history", []), current_turn)
    completion_html = _completion_html(is_completed, session.id if session else None, total_turns)
    return _render_shell(
        body_class="page-board theme-atlas",
        topbar_note=t("Turn {current_turn} of {total_turns}", current_turn=current_turn, total_turns=total_turns),
        current_user=current_user,
        inner=f"""
      <main class="board-shell">
        <section class="simulation-progress" aria-label="Simulation progress">
          <div class="simulation-progress-copy">
            <span>{t("Simulation progress")}</span>
            <strong>{progress_value}% {t("complete")}</strong>
          </div>
          <div class="simulation-progress-track" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="{progress_value}">
            <span class="simulation-progress-fill" style="width: {progress_value}%"></span>
          </div>
        </section>

        <section class="board-summary">
          <div class="board-summary-layout">
            <div class="board-summary-copy">
              <p class="game-number">{scenario_label}</p>
              <p class="lede">{translate_scenario_value(scenario.description)}</p>
            </div>
            <aside class="board-summary-data board-mini-card">
              <span class="panel-label">{t("Key simulation data")}</span>
              <div class="key-data-grid">
                <div class="turn-data"><span>{t("Turn")}</span><strong>{current_turn}/{total_turns}</strong></div>
                <div><span>{t("Difficulty")}</span><strong>{str(setup.get("difficulty", scenario.default_difficulty)).replace("_", " ").title()}</strong></div>
              </div>
            </aside>
          </div>
        </section>

        <section class="board-mini-card strategic-progress-panel">
          <div class="strategic-progress-header">
            <div>
              <span class="panel-label">{t("Strategic goals")}</span>
              <h2>{t("Target, current achievement, and turn-by-turn change")}</h2>
            </div>
          </div>
          <div class="strategic-progress-grid">
            {goal_progress_html}
          </div>
        </section>

        <section class="board-section">
          <div class="board-section-heading">
            <span class="panel-label">{t("Current turn")}</span>
            <h2>{t("Scenario and decisions")}</h2>
          </div>

          <div class="current-turn-grid">
            <section class="board-mini-card scenario-step-panel">
              <span class="panel-label">{t("Turn")} {current_turn}</span>
              <h2>{translate_turn_value(scenario.key, current_turn, "title", str(turn.get("title", "Leadership decision")), locale=locale)}</h2>
              <p>{translate_turn_value(scenario.key, current_turn, "context", str(turn.get("context", scenario.description)), locale=locale)}</p>
              <div class="step-list">{events_html}</div>
            </section>

            <section class="board-mini-card decision-panel">
              <span class="panel-label">{t("Decision needed")}</span>
              <h2>{translate_turn_value(scenario.key, current_turn, "decision_prompt", str(turn.get("decision_prompt", "Choose your leadership response for this week")), locale=locale)}</h2>
              <div class="decision-panel-status">
                <strong>{points_remaining}/10 {t("management points left")}</strong>
                <span>{t("Each move consumes leadership attention and coordination. End the turn to resolve commitments, backlog pressure, and income outcomes.")}</span>
              </div>
              {current_turn_actions_html}
              {completion_html}
              <div class="decision-list">{decisions_html}</div>
              <form method="post" action="/simulations/{session.id}/advance">
                <button class="start-button board-action-endturn" type="submit">{t("End turn")}</button>
              </form>
            </section>
          </div>

          <section class="board-mini-card">
            <span class="panel-label">{t("Turn archive")}</span>
            <div class="decision-log">{decision_log_html}</div>
          </section>

          <div class="decision-confirm" data-decision-confirm hidden>
            <div class="decision-confirm-backdrop" data-decision-cancel></div>
            <section class="decision-confirm-panel" role="dialog" aria-modal="true" aria-labelledby="decision-confirm-title">
              <span class="panel-label">{t("Confirm turn decision")}</span>
              <h2 id="decision-confirm-title">{t("Apply this decision?")}</h2>
              <p data-decision-confirm-copy></p>
              <div class="decision-confirm-actions">
                <button class="ghost-link" type="button" data-decision-cancel>{t("Review options")}</button>
                <button class="start-button" type="button" data-decision-submit>{t("Confirm decision")}</button>
              </div>
            </section>
          </div>
          <script>
            (() => {{
              const modal = document.querySelector("[data-decision-confirm]");
              if (!modal) return;

              let pendingForm = null;
              const copy = modal.querySelector("[data-decision-confirm-copy]");
              const close = () => {{
                pendingForm = null;
                modal.hidden = true;
              }};

              document.querySelectorAll(".decision-form").forEach((form) => {{
                form.addEventListener("submit", (event) => {{
                  if (form.dataset.confirmed === "true") return;
                  event.preventDefault();
                  pendingForm = form;
                  copy.textContent = form.dataset.decisionTitle || "This decision";
                  modal.hidden = false;
                }});
              }});

              modal.querySelectorAll("[data-decision-cancel]").forEach((button) => {{
                button.addEventListener("click", close);
              }});

              modal.querySelector("[data-decision-submit]").addEventListener("click", () => {{
                if (!pendingForm) return;
                pendingForm.dataset.confirmed = "true";
                pendingForm.submit();
              }});

              window.addEventListener("keydown", (event) => {{
                if (event.key === "Escape" && !modal.hidden) close();
              }});
            }})();
          </script>
        </section>

        <section class="board-section">
          <div class="board-section-heading">
            <span class="panel-label">{t("Facts and metrics")}</span>
            <h2>{t("Operational performance, business execution, and system health")}</h2>
          </div>

          <div class="facts-grid">
            <section class="board-mini-card">
              <span class="panel-label">{t("Operational health")}</span>
              <div class="metric-reading-grid">{operational_metrics_html}</div>
            </section>

            <section class="board-mini-card">
              <span class="panel-label">{t("Capacity and income snapshot")}</span>
              <div class="capacity-income-grid">{capacity_income_html}</div>
            </section>

            <section class="board-mini-card">
              <span class="panel-label">{t("Business execution")}</span>
              <div class="metric-reading-grid">{business_execution_html}</div>
            </section>

            <section class="board-mini-card">
              <span class="panel-label">{t("Results so far")}</span>
              <div class="result-chart" aria-label="Simulation metric progress">
                <svg viewBox="0 0 320 170" role="img">
                  <path class="chart-grid-line" d="M36 28H300M36 82H300M36 136H300" />
                  <path class="chart-axis" d="M36 18V146H304" />
                  <text class="chart-axis-label" x="160" y="168">Turn (X-axis)</text>
                  <text class="chart-axis-label chart-axis-label-y" x="8" y="14">Value (Y-axis)</text>
                  <text class="chart-label" x="6" y="32">100</text>
                  <text class="chart-label" x="12" y="86">50</text>
                  <text class="chart-label" x="18" y="140">0</text>
                  {chart_labels}
                  <polyline class="chart-line chart-line-stability" points="{trend_points["stability"]}" />
                  <polyline class="chart-line chart-line-trust" points="{trend_points["trust"]}" />
                  <polyline class="chart-line chart-line-morale" points="{trend_points["morale"]}" />
                  <polyline class="chart-line chart-line-technical-debt" points="{trend_points["technical_debt"]}" />
                </svg>
              </div>
              <p class="board-footnote">{t("Trend over turns for stability, trust, morale, and technical debt. Higher is better except technical debt.")}</p>
              <div class="chart-legend">
                <span title="{t("Operational resilience under customer and release pressure.")}"><i class="legend-stability"></i>{t("Stability")}</span>
                <span title="{t("How much the business trusts engineering commitments.")}"><i class="legend-trust"></i>{t("Trust")}</span>
                <span title="{t("Energy, resilience, and willingness to absorb change.")}"><i class="legend-morale"></i>{t("Morale")}</span>
                <span title="{t("Accumulated drag from past shortcuts and unresolved work.")}"><i class="legend-technical-debt"></i>{t("Technical debt")}</span>
              </div>
            </section>

            <section class="board-mini-card">
              <span class="panel-label">{t("Commitments and backlog")}</span>
              <div class="customer-grid">{commitments_html}</div>
            </section>

            <section class="board-mini-card">
              <span class="panel-label">{t("Engineering system")}</span>
              <div class="org-metrics-grid">{system_metrics_html}</div>
            </section>
          </div>
        </section>
      </main>
""",
    )


def build_game_summary_page_html(session: GameSessionRecord, current_user: UserRecord | None = None, *, locale: str = "en") -> str:
    set_locale(locale)
    scenario = _find_scenario(session.scenario_key)
    start_state = build_initial_state(scenario)
    setup = json.loads(session.setup_json)
    state = json.loads(session.state_json)
    metrics = state.get("metrics", scenario.metrics)
    goal_scores = state.get("goal_scores", scenario.goal_scores)
    trend_points = _trend_points(state.get("metric_history", []), metrics)
    chart_labels = _chart_labels(state.get("metric_history", []))
    decision_log_html = _decision_log_html(state.get("decision_history", []), session.id)
    goals_html = _goal_cards_html(scenario, goal_scores)
    skill_html = _skill_judgement_html(state)
    outcome = _summary_judgement_text(start_state, state, scenario)
    start_snapshot_html = _summary_status_snapshot_html(t("Starting status"), start_state)
    performance_snapshot_html = _summary_performance_snapshot_html(start_state, state)
    end_snapshot_html = _summary_status_snapshot_html(t("Ending status"), state)
    customers_html = _customer_contracts_html(state.get("customers", []))
    return _render_shell(
        body_class="page-board theme-atlas",
        topbar_note=t("Simulation results"),
        current_user=current_user,
        inner=f"""
      <main class="board-shell">
        <section class="board-summary">
          <div class="board-summary-copy">
            <p class="game-number">{translate_scenario_value(str(setup.get("scenario_name", scenario.name)))} {t("results")}</p>
            <p class="lede">{outcome}</p>
          </div>
        </section>

        <section class="board-mini-card summary-status-panel">
          <div class="summary-status-grid">
            {start_snapshot_html}
            {performance_snapshot_html}
            {end_snapshot_html}
          </div>
        </section>

        <section class="game-board-grid">
          <div class="game-board-left">
            <section class="board-mini-card">
              <span class="panel-label">{t("Metric history")}</span>
              <div class="result-chart result-chart-large" aria-label="Final simulation metric progress">
                <svg viewBox="0 0 320 170" role="img">
                  <path class="chart-grid-line" d="M36 28H300M36 82H300M36 136H300" />
                  <path class="chart-axis" d="M36 18V146H304" />
                  <text class="chart-axis-label" x="160" y="168">Turn</text>
                  <text class="chart-axis-label chart-axis-label-y" x="8" y="14">Value</text>
                  <text class="chart-label" x="6" y="32">100</text>
                  <text class="chart-label" x="12" y="86">50</text>
                  <text class="chart-label" x="18" y="140">0</text>
                  {chart_labels}
                  <polyline class="chart-line chart-line-stability" points="{trend_points["stability"]}" />
                  <polyline class="chart-line chart-line-trust" points="{trend_points["trust"]}" />
                  <polyline class="chart-line chart-line-morale" points="{trend_points["morale"]}" />
                  <polyline class="chart-line chart-line-technical-debt" points="{trend_points["technical_debt"]}" />
                </svg>
              </div>
              <div class="chart-legend">
                <span title="Operational resilience under customer and release pressure."><i class="legend-stability"></i>Stability</span>
                <span title="How much the business trusts engineering commitments."><i class="legend-trust"></i>Trust</span>
                <span title="Energy, resilience, and willingness to absorb change."><i class="legend-morale"></i>Morale</span>
                <span title="Accumulated drag from past shortcuts and unresolved work."><i class="legend-technical-debt"></i>Technical debt</span>
              </div>
            </section>

            <section class="board-mini-card decision-log-panel">
              <span class="panel-label">{t("Decisions and consequences")}</span>
              <div class="decision-log">{decision_log_html}</div>
            </section>
          </div>

          <aside class="game-board-right">
            <section class="board-mini-card">
              <span class="panel-label">{t("Goal achievement")}</span>
              <div class="goal-grid">{goals_html}</div>
            </section>
            <section class="board-mini-card">
              <span class="panel-label">{t("Managerial skill judgement")}</span>
              <div class="skill-grid">{skill_html}</div>
            </section>
            <section class="board-mini-card">
              <span class="panel-label">{t("Customer contracts")}</span>
              <div class="customer-grid">{customers_html}</div>
            </section>
          </aside>
        </section>
      </main>
""",
    )


def build_turn_results_page_html(session: GameSessionRecord, turn_number: int, current_user: UserRecord | None = None, *, locale: str = "en") -> str:
    set_locale(locale)
    scenario = _find_scenario(session.scenario_key)
    setup = json.loads(session.setup_json)
    state = json.loads(session.state_json)
    result = _turn_result_data(state, scenario, turn_number)
    if result is None:
        return build_not_found_html()

    decisions_html = "".join(
        f"""
        <article class="decision-log-item">
          <span>{decision.get("cost", 0)}/10 points</span>
          <strong>{translate_option(str(decision.get("decision_key", "")), "title", str(decision.get("title", "Decision")))}</strong>
          <p>{translate_option(str(decision.get("decision_key", "")), "result", str(decision.get("summary") or decision.get("result", "")))}</p>
        </article>
        """
        for decision in result["decisions"]
    )
    metric_delta_html = _turn_delta_cards_html(result["metric_deltas"])
    goal_delta_html = _turn_delta_cards_html(result["goal_deltas"])
    business_delta_html = _turn_delta_cards_html(result["business_deltas"])
    return _render_shell(
        body_class="page-board theme-atlas",
        topbar_note=t("Turn {turn_number} results", turn_number=turn_number),
        current_user=current_user,
        inner=f"""
      <main class="board-shell">
        <nav class="breadcrumb" aria-label="Breadcrumb">
          <a href="/my-simulations">{t("My simulations")}</a>
          <span>/</span>
          <a href="/simulations/{session.id}">{translate_scenario_value(str(setup.get("scenario_name", scenario.name)))}</a>
          <span>/</span>
          <span>{t("Turn {turn_number} results", turn_number=turn_number)}</span>
        </nav>

        <section class="board-summary">
          <div class="board-summary-copy">
            <p class="game-number">{t("Turn {turn_number} results", turn_number=turn_number)}</p>
            <p class="lede">{result["headline"]}</p>
          </div>
        </section>

        <section class="game-board-grid">
          <div class="game-board-left">
            <section class="board-mini-card">
              <span class="panel-label">{t("Decisions taken")}</span>
              <div class="decision-log">{decisions_html}</div>
            </section>
            <section class="board-mini-card">
              <span class="panel-label">{t("Operational and morale changes")}</span>
              <div class="turn-delta-grid">{metric_delta_html}</div>
            </section>
          </div>

          <aside class="game-board-right">
            <section class="board-mini-card">
              <span class="panel-label">{t("Strategic goal movement")}</span>
              <div class="turn-delta-grid">{goal_delta_html}</div>
            </section>
            <section class="board-mini-card">
              <span class="panel-label">{t("Financial and capacity changes")}</span>
              <div class="turn-delta-grid">{business_delta_html}</div>
            </section>
            <section class="board-mini-card">
              <div class="actions">
                <a class="start-button" href="/simulations/{session.id}">Return to simulation</a>
              </div>
            </section>
          </aside>
        </section>
      </main>
""",
    )


def build_my_games_page_html(
    sessions: list[GameSessionRecord],
    current_user: UserRecord | None = None,
    *,
    status_filter: str = "all",
    locale: str = "en",
) -> str:
    set_locale(locale)
    normalized_filter = status_filter.lower().strip() if status_filter else "all"
    filtered_sessions = [session for session in sessions if _matches_session_filter(session, normalized_filter)]
    rows = "\n".join(_game_list_row_html(session) for session in filtered_sessions)
    active_count = sum(1 for session in sessions if not _session_is_finished(session))
    closed_count = sum(1 for session in sessions if _session_is_finished(session))
    empty_state = """
      <section class="board-mini-card">
        <span class="panel-label">No simulations yet</span>
        <p class="scenario-context">Start a new simulation from the game setup page.</p>
        <div class="actions">
          <a class="start-button" href="/play">Start simulation</a>
        </div>
      </section>
    """
    content = rows if rows else empty_state
    filter_controls = _game_list_filters_html(normalized_filter, len(sessions), active_count, closed_count)
    return _render_shell(
        body_class="page-board theme-atlas",
        topbar_note="My simulations",
        current_user=current_user,
        inner=f"""
      <main class="board-shell">
        <nav class="breadcrumb" aria-label="Breadcrumb">
          <a href="/">Home</a>
          <span>/</span>
          <span>My simulations</span>
        </nav>

        <section class="board-summary">
          <div class="board-summary-copy">
            <p class="lede">Resume simulations you already started, or create a new one from setup.</p>
          </div>
        </section>

        {filter_controls}

        <section class="my-games-list">
          {content}
        </section>
      </main>
""",
    )


def build_not_found_html(*, locale: str = "en") -> str:
    set_locale(locale)
    return _render_shell(
        body_class="page-home",
        topbar_note="Board not found",
        current_user=None,
        inner="""
      <main class="hero hero-home">
        <section class="hero-copy">
          <p class="eyebrow">Invalid board</p>
          <h1>This preview was not found.</h1>
          <p class="lede">
            Return to the overview or open the setup screen to continue.
          </p>
          <div class="actions">
            <a class="start-button" href="/">Back to overview</a>
          </div>
        </section>
      </main>
""",
    )


def _scenario_option_html(scenario: Scenario, selected: bool) -> str:
    selected_attr = " selected" if selected else ""
    return (
        f'<option value="{scenario.key}"{selected_attr}>'
        f"{translate_scenario_value(scenario.name)} - {translate_scenario_value(scenario.subtitle)}"
        "</option>"
    )


def _force_info_html(force: dict[str, object], *, active_force_keys: set[str]) -> str:
    name = translate_scenario_value(str(force.get("name", "Simulation force")))
    key = force.get("key", name)
    logo = force.get("logo")
    description = translate_scenario_value(str(force.get("description", force.get("need", ""))))
    active = str(key) in active_force_keys
    status_text = t("Enabled by default") if force.get("default_enabled", True) else t("Optional in scenario")
    state_text = t("Active") if active else t("Inactive")
    logo_html = f'<img class="force-logo" src="{logo}" alt="" />' if logo else ""
    return f"""
      <article class="check-card force-card force-info-card">
        {logo_html}
        <span class="force-card-copy">
          <strong>{name}</strong>
          <em>{status_text} · {state_text}</em>
          <em>{description}</em>
        </span>
      </article>
    """


def _strategic_goal_html(index: int, goal: dict[str, object]) -> str:
    return f"""
      <article class="strategic-goal">
        <span class="strategic-goal-number">{t("Goal")} {index}</span>
        <strong>{translate_scenario_value(str(goal.get("title", "Strategic goal")))}</strong>
        <span>{translate_scenario_value(str(goal.get("description", "")))}</span>
      </article>
    """


def _scenario_preview_list_html(scenarios: list[Scenario]) -> str:
    return "".join(
        f"""
        <a class="scenario-preview-item" href="/play?scenario_key={escape(scenario.key, quote=True)}">
          <span>{escape(translate_scenario_value(scenario.subtitle))}</span>
          <strong>{escape(translate_scenario_value(scenario.name))}</strong>
          <p>{escape(translate_scenario_value(scenario.description))}</p>
        </a>
        """
        for scenario in scenarios
    )


def _account_access_html(current_user: UserRecord | None) -> str:
    if current_user is not None:
        return ""
    return """
          <div class="account-strip">
            <span>{}</span>
            <div class="account-links">
              <a href="/signup">{}</a>
              <a href="/login">{}</a>
            </div>
          </div>
    """.format(t("Account access"), t("Create account"), t("Log in"))


def _user_menu_html(current_user: UserRecord | None) -> str:
    if current_user is None:
        return ""
    safe_name = escape(current_user.display_name)
    if current_user.public_code:
        join_url = f"/join/{escape(current_user.public_code, quote=True)}"
        details_html = f"""
            <span class="panel-label">{t("Unique URL")}</span>
            <a href="{join_url}">{join_url}</a>
        """
    else:
        details_html = """
            <span class="panel-label">{}</span>
            <p class="user-menu-note">{}</p>
        """.format(t("Unique URL"), t("No unique URL is available for this account yet."))
    return f"""
          <details class="user-menu">
            <summary class="user-menu-summary">{safe_name}</summary>
            <div class="user-menu-panel">
              {details_html}
            </div>
          </details>
    """


def _find_scenario(scenario_key: str) -> Scenario:
    return next((scenario for scenario in load_scenarios() if scenario.key == scenario_key), get_default_scenario())


def _force_logos_by_name(scenario: Scenario) -> dict[str, str]:
    return {
        str(force.get("name")): str(force.get("logo"))
        for force in scenario.forces
        if force.get("name") and force.get("logo")
    }


def _default_setup(scenario: Scenario) -> dict[str, object]:
    return {
        "scenario_key": scenario.key,
        "scenario_name": scenario.name,
        "turns": scenario.default_turns,
        "speed": scenario.default_speed,
        "difficulty": scenario.default_difficulty,
        "enabled_forces": [force.get("key") for force in scenario.forces if force.get("default_enabled", True)],
        "leadership_state": {
            "prioritization": 68,
            "technical_judgment": 64,
            "communication": 72,
            "team_care": 66,
        },
    }


def _initial_state(scenario: Scenario) -> dict[str, object]:
    return build_initial_state(scenario)


def _terminal_signal_json(
    business_signals: list[tuple[str, str]], system_signals: list[tuple[str, str]]
) -> str:
    return json.dumps(
        {
            "business": [{"signal": signal, "decision": decision} for signal, decision in business_signals],
            "system": [{"signal": signal, "decision": decision} for signal, decision in system_signals],
        }
    )


def _event_step_html(event: dict[str, object], current_turn: int, force_logos: dict[str, str]) -> str:
    turn = event.get("turn", 1)
    current_class = " current" if int(turn) == current_turn else ""
    source_raw = str(event.get("source", "Scenario"))
    source = translate_scenario_value(source_raw)
    logo = force_logos.get(source_raw)
    logo_html = f'<img class="scenario-step-logo" src="{logo}" alt="" />' if logo else ""
    return f"""
      <article class="scenario-step{current_class}">
        <div class="scenario-step-header">
          {logo_html}
          <div>
            <span>{source}</span>
            <strong>{event.get("title", "Leadership pressure")}</strong>
          </div>
        </div>
        <p>{event.get("prompt", "")}</p>
      </article>
    """


def _turn_step_html(
    scenario_key: str,
    turn: dict[str, object],
    force_logos: dict[str, str],
    difficulty: str,
    enabled_forces: list[str],
    *,
    locale: str = "en",
) -> str:
    turn_number = int(turn.get("turn", 1))
    primary_force = str(turn.get("primary_force", "")).replace("_", " ").title()
    force_keys = _turn_force_keys(turn, difficulty, enabled_forces)
    leading_force_name = translate_scenario_value(
        _force_key_to_name(str(force_keys[0])) if force_keys else _force_key_to_name(str(turn.get("primary_force", "")))
    )
    logo = force_logos.get(leading_force_name)
    logo_html = f'<img class="scenario-step-logo" src="{logo}" alt="" />' if logo else ""
    signals = "".join(
        f"<li>{translate_turn_value(scenario_key, turn_number, f'signal_{index}', str(signal), locale=locale)}</li>"
        for index, signal in enumerate(turn.get("signals", []), start=1)
    )
    focus = ", ".join(
        translate_scenario_value(str(item).replace("_", " ").lower()) for item in turn.get("manager_focus", [])
    )
    force_chips = "".join(
        f'<span class="scenario-force-chip" title="{t("Force shaping this turn")}">{translate_scenario_value(_force_key_to_name(force_key) or str(force_key).replace("_", " ").title())}</span>'
        for force_key in force_keys
    )
    return f"""
      <article class="scenario-step current">
        <div class="scenario-step-header">
          {logo_html}
          <div>
            <span>{leading_force_name or primary_force or "Scenario"}</span>
            <strong>{translate_turn_value(scenario_key, turn_number, "summary", str(turn.get("summary", "Review the current situation.")), locale=locale)}</strong>
          </div>
        </div>
        <p>{translate_turn_value(scenario_key, turn_number, "expected_tradeoff", str(turn.get("expected_tradeoff", "")), locale=locale)}</p>
        <ul class="signal-list">{signals}</ul>
        <div class="scenario-force-summary">
          <span class="panel-label">{t("Forces this turn")} ({len(force_keys)})</span>
          <div class="scenario-force-list">{force_chips}</div>
        </div>
        <p class="board-footnote">{t("Manager focus")}: {focus}</p>
      </article>
    """


def _turn_force_keys(turn: dict[str, object], difficulty: str, enabled_forces: list[str]) -> list[str]:
    desired_counts = {"easy": 1, "moderate": 3, "challenge_me": 6}
    desired_count = desired_counts.get(difficulty, 3)
    base_forces = [str(turn.get("primary_force", ""))] + [str(force) for force in turn.get("secondary_forces", [])]
    selected: list[str] = []
    for force_key in base_forces:
        if force_key and force_key not in selected:
            selected.append(force_key)
        if len(selected) >= desired_count:
            return selected
    for force_key in enabled_forces:
        if force_key and force_key not in selected:
            selected.append(force_key)
        if len(selected) >= desired_count:
            break
    return selected


def _force_key_to_name(force_key: str) -> str:
    names = {
        "sales_team": "Sales team",
        "delivery_team": "Delivery team",
        "support_team": "Support team",
        "product_owner": "Product owner",
        "company_strategy": "Company strategy",
        "external_factors": "Unforeseen external factors",
    }
    return names.get(force_key, "")


def _decision_option_html(option: dict[str, object], session_id: int | None) -> str:
    action = f"/simulations/{session_id}/decisions" if session_id is not None else "#"
    title = str(option["title"])
    translated_title = translate_option(str(option["key"]), "title", title)
    translated_body = translate_option(str(option["key"]), "body", str(option.get("body", "")))
    escaped_title = escape(translated_title, quote=True)
    matched_forces = [t(str(force).replace("_", " ").title()) for force in option.get("matched_forces", [])]
    force_chips = "".join(f"<span>{force}</span>" for force in matched_forces)
    disabled_attr = "" if option.get("can_afford", True) else " disabled"
    afford_text = (
        t("{cost}/10 management points", cost=option.get("cost", 0))
        if option.get("can_afford", True)
        else t("Needs {cost}/10 management points", cost=option.get("cost", 0))
    )
    size_label = t("Small investment") if option.get("decision_size") == "small" else t("Primary move")
    return f"""
      <form class="decision-form" method="post" action="{action}" data-decision-title="{escaped_title}">
        <input type="hidden" name="decision_key" value="{option["key"]}" />
        <button class="decision-option" type="submit"{disabled_attr}>
        <strong>{translated_title}</strong>
        <span>{translated_body}</span>
        <div class="decision-impact">
          <span>{size_label}</span>
          <span>{afford_text}</span>
          {force_chips}
        </div>
        </button>
      </form>
    """


def _no_decisions_html(is_completed: bool) -> str:
    message = t("The campaign is complete. Review the results and decision log below.") if is_completed else t("No decision is available for this turn.")
    return f'<p class="scenario-context">{message}</p>'


def _completion_html(is_completed: bool, session_id: int | None, total_turns: int) -> str:
    if not is_completed:
        return ""
    summary_link = f'<a class="ghost-link" href="/simulations/{session_id}/summary">Open results summary</a>' if session_id else ""
    return """
      <div class="completion-banner">
        <strong>{completed}</strong>
        <span>{campaign}</span>
        {summary_link}
      </div>
    """.format(
        summary_link=summary_link,
        completed=t("Simulation completed"),
        campaign=t("The {turns}-turn campaign has ended. Use the results summary to review your leadership pattern.", turns=total_turns),
    )


def _game_list_row_html(session: GameSessionRecord) -> str:
    setup = json.loads(session.setup_json)
    state = json.loads(session.state_json)
    scenario = _find_scenario(session.scenario_key)
    scenario_name = setup.get("scenario_name", session.scenario_key)
    turns = setup.get("turns", "?")
    difficulty = str(setup.get("difficulty", "")).replace("_", " ").title()
    cadence = str(setup.get("speed", "weekly")).title()
    decisions = state.get("decision_history", [])
    can_edit = int(state.get("current_turn", 1)) <= 1 and not decisions
    is_finished = _session_is_finished(session)
    status_label = _session_status_label(session)
    status_class = "closed" if is_finished else "active"
    goal_scores = state.get("goal_scores", scenario.goal_scores)
    goals_html = _game_list_goals_html(scenario, goal_scores)
    action_links = []
    if not is_finished:
        action_links.append(f'<a class="ghost-link" href="/simulations/{session.id}">Open simulation</a>')
    if is_finished:
        action_links.append(f'<a class="ghost-link" href="/simulations/{session.id}/summary">View summary</a>')
    if can_edit and not is_finished:
        action_links.append(f'<a class="ghost-link" href="/simulations/{session.id}/edit">Edit settings</a>')
    actions_html = "".join(action_links)
    return f"""
      <article class="game-list-row game-list-row-{status_class}">
        <div class="game-list-copy">
          <span class="panel-label">Simulation #{session.id}</span>
          <strong>{scenario_name}</strong>
          <div class="game-list-meta">
            <span class="game-list-status game-list-status-{status_class}">Status: {status_label}</span>
            <span>Forces: {len(setup.get("enabled_forces", []))}</span>
          </div>
          <p>Turn {session.current_turn} of {turns} · {difficulty} · {cadence} cadence · Updated {session.last_activity_at}</p>
          <div class="game-list-goals">
            {goals_html}
          </div>
          <div class="game-list-actions">
            {actions_html}
            <form method="post" action="/simulations/{session.id}/delete" data-action-confirm data-confirm-title="Remove simulation?" data-confirm-copy="This cannot be undone.">
              <button class="ghost-link danger-link" type="submit">Remove</button>
            </form>
          </div>
        </div>
      </article>
    """


def _goal_cards_html(scenario: Scenario, goal_scores: dict[str, int]) -> str:
    return "".join(
        f"""
        <div class="goal-card">
          <span>{goal.get("title", goal.get("key", "Goal"))}</span>
          <strong>{int(goal_scores.get(goal.get("key"), 0))}%</strong>
        </div>
        """
        for goal in scenario.strategic_goals
    )


def _goal_progress_cards_html(
    scenario: Scenario,
    metric_history: list[dict[str, object]],
    goal_scores: dict[str, int],
) -> str:
    return "".join(
        f"""
        <article class="strategic-progress-card">
          <span>{goal.get("title", goal.get("key", "Goal"))}</span>
          <div class="strategic-progress-stats">
            <strong>{int(goal_scores.get(goal.get("key"), 0))}% now</strong>
            <em>Target 100%</em>
          </div>
          <div class="strategic-progress-chart">
            <svg viewBox="0 0 320 120" role="img" aria-label="{goal.get("title", "Goal")} trend">
              <path class="chart-grid-line" d="M20 18H300M20 58H300M20 98H300" />
              <path class="chart-axis" d="M20 12V104H304" />
              <text class="chart-axis-label" x="160" y="118">Turn (X-axis)</text>
              <text class="chart-axis-label chart-axis-label-y" x="8" y="12">Value (Y-axis)</text>
              <text class="chart-label" x="2" y="22">100</text>
              <text class="chart-label" x="8" y="62">50</text>
              <text class="chart-label" x="14" y="102">0</text>
              <polyline class="chart-line chart-line-goal" points="{_goal_polyline(metric_history, str(goal.get("key", "")))}" />
            </svg>
          </div>
        </article>
        """
        for goal in scenario.strategic_goals
    )


def _game_list_goals_html(scenario: Scenario, goal_scores: dict[str, int]) -> str:
    return "".join(
        f"""
        <article class="game-list-goal">
          <span>{goal.get("title", goal.get("key", "Goal"))}</span>
          <strong>{int(goal_scores.get(goal.get("key"), 0))}% achieved</strong>
        </article>
        """
        for goal in scenario.strategic_goals
    )


def _session_is_finished(session: GameSessionRecord) -> bool:
    state = json.loads(session.state_json)
    return str(state.get("status", "")).lower() == "completed"


def _session_status_label(session: GameSessionRecord) -> str:
    return "Closed" if _session_is_finished(session) else "In progress"


def _matches_session_filter(session: GameSessionRecord, status_filter: str) -> bool:
    if status_filter in {"", "all"}:
        return True
    is_finished = _session_is_finished(session)
    if status_filter in {"closed", "completed"}:
        return is_finished
    if status_filter in {"active", "in_progress", "progress"}:
        return not is_finished
    return True


def _game_list_filters_html(status_filter: str, total: int, active_count: int, closed_count: int) -> str:
    options = [
        ("all", "All", total),
        ("active", "In progress", active_count),
        ("closed", "Closed", closed_count),
    ]
    chips = []
    for value, label, count in options:
        selected = " selected" if status_filter == value else ""
        chips.append(
            f'<a class="game-filter-chip{selected}" href="/my-simulations?status={value}">{label} <span>{count}</span></a>'
        )
    return f"""
      <section class="board-mini-card game-list-filters">
        <span class="panel-label">Filter simulations</span>
        <div class="game-filter-chip-row">
          {''.join(chips)}
        </div>
      </section>
    """


def _turn_results_links_html(session_id: int | None, decision_history: list[dict[str, object]]) -> str:
    if session_id is None:
        return ""
    turns = sorted({int(decision.get("turn", 0)) for decision in decision_history if int(decision.get("turn", 0)) > 0}, reverse=True)
    if not turns:
        return ""
    links = "".join(
        f'<a class="ghost-link" href="/simulations/{session_id}/turns/{turn_number}">Turn {turn_number} results</a>'
        for turn_number in turns[:6]
    )
    return f'<div class="turn-results-links">{links}</div>'


def _current_turn_actions_html(decision_history: list[dict[str, object]], current_turn: int) -> str:
    current_actions = [decision for decision in decision_history if int(decision.get("turn", 0)) == current_turn]
    if not current_actions:
        return '<p class="decision-panel-note">No action taken yet this turn. Pick the most important move and end the turn when you are done.</p>'
    count = len(current_actions)
    return (
        f'<div class="current-turn-actions"><span class="panel-label">Actions recorded this turn</span>'
        f'<p class="decision-panel-note">{count} decision{"s" if count != 1 else ""} recorded. End the turn to resolve the outcome.</p></div>'
    )


def _capacity_income_html(
    metrics: dict[str, int],
    business_metrics: dict[str, int],
    team_metrics: dict[str, int],
) -> str:
    items = [
        ("Team capacity", f'{team_metrics.get("team_capacity", 0)}', "Usable engineering throughput after overhead and friction."),
        ("Backlog pressure", f'{metrics.get("support_load", 0)}', "Interrupts, support demand, and operational load."),
        ("Monthly revenue", f'${business_metrics.get("monthly_revenue", 0)}k', "Current revenue supported by the delivery model."),
        ("Profit contribution", f'${business_metrics.get("profit_contribution", 0)}k', "Revenue left after engineering cost is absorbed."),
    ]
    return "".join(
        f"""
        <div class="capacity-income-item" title="{escape(note, quote=True)}">
          <span>{label}</span>
          <strong>{value}</strong>
        </div>
        """
        for label, value, note in items
    )


def _operational_metrics_html(metrics: dict[str, int], team_metrics: dict[str, int]) -> str:
    items = [
        ("Delivery reliability", int(metrics.get("delivery_predictability", 0)), "Commitment confidence and planning discipline."),
        ("Stability", int(metrics.get("stability", 0)), "Service resilience under customer and release pressure."),
        ("Team morale", int(metrics.get("morale", 0)), "Energy, resilience, and willingness to absorb change."),
        ("Stakeholder trust", int(metrics.get("trust", 0)), "How much the business believes engineering commitments."),
        ("Technical debt", int(metrics.get("technical_debt", 0)), "Higher values mean more drag and future delivery risk."),
        ("Burnout risk", int(team_metrics.get("burnout_risk", 0)), "Sustained overload risk inside the team."),
    ]
    return "".join(_metric_reading_card_html(label, value, note) for label, value, note in items)


def _business_execution_html(
    metrics: dict[str, int],
    business_metrics: dict[str, int],
    team_metrics: dict[str, int],
    customers: list[dict[str, object]],
) -> str:
    active_customers = [customer for customer in customers if customer.get("status") == "active"]
    open_commitments = len([customer for customer in active_customers if not customer.get("delivered")])
    items = [
        ("Backlog pressure", int(metrics.get("support_load", 0)), "Interrupts, support demand, and operational load."),
        ("Team capacity", int(team_metrics.get("team_capacity", 0)), "Usable engineering throughput after overhead and friction."),
        ("Monthly revenue", int(business_metrics.get("monthly_revenue", 0)), "Current revenue supported by the delivery model."),
        ("Profit contribution", int(business_metrics.get("profit_contribution", 0)), "Revenue left after engineering cost is absorbed."),
        ("Open commitments", open_commitments, "Customer promises still waiting to be delivered."),
        ("Active contracts", len(active_customers), "Current customers still protected by the operating model."),
    ]
    return "".join(_metric_reading_card_html(label, value, note) for label, value, note in items)


def _metric_reading_card_html(label: str, value: int, note: str) -> str:
    return f"""
    <article class="metric-reading-card" title="{escape(note, quote=True)}">
      <span>{label}</span>
      <strong>{value}</strong>
      <em>{_metric_status_text(label, value)}</em>
      <p>{note}</p>
    </article>
    """


def _metric_status_text(label: str, value: int) -> str:
    if label in {"Technical debt", "Burnout risk", "Backlog pressure"}:
        if value >= 70:
            return "High risk"
        if value >= 45:
            return "Watch closely"
        return "Contained"
    if label == "Open commitments":
        if value >= 4:
            return "Heavy load"
        if value >= 2:
            return "Manageable load"
        return "Light load"
    if label == "Profit contribution":
        if value >= 80:
            return "Strong contribution"
        if value >= 40:
            return "Healthy"
        return "Fragile"
    if label == "Monthly revenue":
        return "Protected" if value >= 120 else "Exposed"
    if label == "Active contracts":
        return "Stable base" if value >= 2 else "Concentrated risk"
    if value >= 70:
        return "Strong"
    if value >= 45:
        return "Mixed"
    return "At risk"


def _turn_result_data(state: dict[str, object], scenario: Scenario, turn_number: int) -> dict[str, object] | None:
    decisions = [decision for decision in state.get("decision_history", []) if int(decision.get("turn", 0)) == turn_number]
    if not decisions:
        return None
    history = state.get("metric_history", [])
    before_entry = next((entry for entry in history if int(entry.get("turn", 0)) == turn_number), None)
    after_entry = next((entry for entry in history if int(entry.get("turn", 0)) == turn_number + 1), history[-1] if history else None)
    if before_entry is None or after_entry is None:
        return None
    return {
        "decisions": decisions,
        "headline": decisions[-1].get("summary") or decisions[-1].get("result", ""),
        "metric_deltas": _delta_map(
            before_entry.get("metrics", {}),
            after_entry.get("metrics", {}),
            ["stability", "trust", "morale", "technical_debt", "delivery_predictability", "support_load"],
        ),
        "goal_deltas": _delta_map(
            before_entry.get("goal_scores", {}),
            after_entry.get("goal_scores", {}),
            ["scale_the_team", "improve_delivery_reliability", "remove_toil"],
        ),
        "business_deltas": _delta_map(
            {
                **before_entry.get("business_metrics", {}),
                **before_entry.get("team_metrics", {}),
            },
            {
                **after_entry.get("business_metrics", {}),
                **after_entry.get("team_metrics", {}),
            },
            ["monthly_revenue", "profit_contribution", "team_capacity", "headcount"],
        ),
    }


def _delta_map(before: dict[str, object], after: dict[str, object], keys: list[str]) -> list[dict[str, object]]:
    rows = []
    for key in keys:
        before_value = int(before.get(key, 0))
        after_value = int(after.get(key, 0))
        rows.append(
            {
                "key": key,
                "label": _metric_label(key),
                "note": _metric_help_text(key),
                "before": before_value,
                "after": after_value,
                "delta": after_value - before_value,
            }
        )
    return rows


def _turn_delta_cards_html(rows: list[dict[str, object]]) -> str:
    return "".join(
        f"""
        <article class="turn-delta-card {'positive' if int(row["delta"]) > 0 else 'negative' if int(row["delta"]) < 0 else 'neutral'}" title="{escape(str(row.get('note', '')), quote=True)}">
          <span>{row["label"]}</span>
          <strong>{row["after"]}</strong>
          <em>{row["before"]} to {row["after"]} ({_signed_delta(int(row["delta"]))})</em>
        </article>
        """
        for row in rows
    )


def _commitments_backlog_html(customers: list[dict[str, object]]) -> str:
    if not customers:
        return '<p class="scenario-context">No customer commitments are tracked yet.</p>'
    return "".join(
        f"""
        <article class="customer-card customer-{"cancelled" if customer.get("status") == "cancelled" else "active"}">
          <div>
            <strong>{customer.get("name", "Customer")}</strong>
            <span>Due turn {customer.get("due_turn", "-")} · Demand {customer.get("capacity_demand", 0)}</span>
            <p>{customer.get("commitment", "Commitment not defined")}</p>
          </div>
          <dl>
            <div><dt>Status</dt><dd>{str(customer.get("status", "active")).title()}</dd></div>
            <div><dt>Satisfaction</dt><dd>{customer.get("satisfaction", 0)}</dd></div>
          </dl>
        </article>
        """
        for customer in customers
    )


def _organization_metrics_html(
    business_metrics: dict[str, int],
    team_metrics: dict[str, int],
    dora_metrics: dict[str, str],
    sre_metrics: dict[str, object],
) -> str:
    items = [
        ("Revenue", f"${business_metrics.get('monthly_revenue', 0)}k", "Current revenue supported by the delivery model."),
        ("Eng cost", f"${business_metrics.get('engineering_cost', 0)}k", "Engineering cost that must be covered by the business model."),
        ("Profit", f"${business_metrics.get('profit_contribution', 0)}k", "Revenue left after engineering cost is absorbed."),
        ("Headcount", str(team_metrics.get("headcount", 0)), "Number of people currently on the team."),
        ("Capacity", f"{team_metrics.get('team_capacity', 0)}", "Usable engineering throughput after overhead and friction."),
        ("Toil", f"{sre_metrics.get('toil_load', 0)}", "Repeated manual work and operational drag."),
        ("Deploy freq", str(dora_metrics.get("deployment_frequency", "medium")).title(), "How often the team can safely ship."),
        ("Lead time", str(dora_metrics.get("lead_time", "medium")).title(), "How long it takes to get changes into production."),
        ("Failure rate", str(dora_metrics.get("change_failure_rate", "medium")).title(), "How often releases introduce problems."),
        ("Recovery", str(dora_metrics.get("recovery_time", "medium")).title(), "How quickly the team recovers from incidents."),
        ("SLO health", f"{sre_metrics.get('slo_health', 0)}", "How reliably the service meets its target."),
        ("SRE practice", str(sre_metrics.get("reliability_practice", "emerging")).title(), "How mature the reliability operating model is."),
    ]
    return "".join(f'<div title="{escape(note, quote=True)}"><span>{label}</span><strong>{value}</strong></div>' for label, value, note in items)


def _decision_log_html(
    decision_history: list[dict[str, object]],
    session_id: int | None = None,
    hide_turn_number: int | None = None,
) -> str:
    if not decision_history:
        return '<p class="scenario-context">No decisions have been taken yet.</p>'

    grouped: dict[int, list[dict[str, object]]] = {}
    for decision in decision_history:
        turn_number = int(decision.get("turn", 0))
        if turn_number <= 0:
            continue
        if hide_turn_number is not None and turn_number == hide_turn_number:
            continue
        grouped.setdefault(turn_number, []).append(decision)

    rows = []
    for turn_number in sorted(grouped, reverse=True):
        turn_link = (
            f'<a class="ghost-link turn-archive-link" href="/simulations/{session_id}/turns/{turn_number}">Turn {turn_number} results</a>'
            if session_id is not None
            else ""
        )
        decision_rows = "".join(_decision_log_item_html(decision) for decision in grouped[turn_number])
        rows.append(
            f"""
            <article class="turn-archive-group">
              <div class="turn-archive-header">
                <span>Turn {turn_number}</span>
                {turn_link}
              </div>
              <div class="decision-log turn-archive-decisions">{decision_rows}</div>
            </article>
            """
        )
    return "".join(rows)


def _decision_log_item_html(decision: dict[str, object]) -> str:
    consequences = decision.get("consequences", [])
    consequence_html = ""
    if consequences:
        items = "".join(f"<li>{item}</li>" for item in consequences)
        consequence_html = f'<div class="decision-consequence"><strong>Consequences</strong><ul>{items}</ul></div>'
    return f"""
      <article class="decision-log-item">
        <span>Turn {decision.get("turn")}</span>
        <strong>{decision.get("title")}</strong>
        <p>{decision.get("summary") or decision.get("result", "")}</p>
        {consequence_html}
      </article>
    """


def _customer_contracts_html(customers: list[dict[str, object]]) -> str:
    if not customers:
        return '<p class="scenario-context">No customer contracts are tracked yet.</p>'
    rows = []
    for customer in customers:
        status = str(customer.get("status", "active")).title()
        status_class = "cancelled" if status.lower() == "cancelled" else "active"
        delivered = "Yes" if customer.get("delivered") else "No"
        rows.append(
            f"""
            <article class="customer-card customer-{status_class}">
              <div>
                <strong>{customer.get("name", "Customer")}</strong>
                <span>{customer.get("segment", "Customer")} · {status}</span>
                <p>{customer.get("commitment", "Commitment not defined")}</p>
              </div>
              <dl>
                <div><dt>Value</dt><dd>${customer.get("contract_value", 0)}k</dd></div>
                <div><dt>Demand</dt><dd>{customer.get("capacity_demand", 0)}</dd></div>
                <div><dt>Due</dt><dd>Turn {customer.get("due_turn", "-")}</dd></div>
                <div><dt>Delivered</dt><dd>{delivered}</dd></div>
                <div><dt>Satisfaction</dt><dd>{customer.get("satisfaction", 0)}</dd></div>
              </dl>
            </article>
            """
        )
    return "".join(rows)


def _summary_judgement_text(start_state: dict[str, object], end_state: dict[str, object], scenario: Scenario) -> str:
    start_metrics = start_state.get("metrics", {})
    end_metrics = end_state.get("metrics", {})
    start_goals = start_state.get("goal_scores", {})
    end_goals = end_state.get("goal_scores", {})
    start_goal_average = _average_int(start_goals.values()) if isinstance(start_goals, dict) else 0
    end_goal_average = _average_int(end_goals.values()) if isinstance(end_goals, dict) else 0
    end_customers = end_state.get("customers", [])
    end_active_contracts = len([customer for customer in end_customers if customer.get("status") == "active"]) if isinstance(end_customers, list) else 0
    end_cancelled_contracts = len([customer for customer in end_customers if customer.get("status") == "cancelled"]) if isinstance(end_customers, list) else 0
    stability_delta = int(end_metrics.get("stability", 0)) - int(start_metrics.get("stability", 0))
    trust_delta = int(end_metrics.get("trust", 0)) - int(start_metrics.get("trust", 0))
    morale_delta = int(end_metrics.get("morale", 0)) - int(start_metrics.get("morale", 0))
    debt_delta = int(end_metrics.get("technical_debt", 0)) - int(start_metrics.get("technical_debt", 0))
    if end_goal_average >= 72 and end_cancelled_contracts == 0:
        return (
            f"Strong finish for {scenario.name}: goal progress reached {end_goal_average}% "
            f"({_signed_delta(end_goal_average - start_goal_average)} from start), stability changed by "
            f"{_signed_delta(stability_delta)}, trust by {_signed_delta(trust_delta)}, morale by {_signed_delta(morale_delta)}, "
            f"and technical debt by {_signed_delta(debt_delta)} while {end_active_contracts} customer contracts stayed active."
        )
    if end_goal_average >= 55:
        return (
            f"Mixed finish for {scenario.name}: the team reached {end_goal_average}% average goal progress "
            f"({_signed_delta(end_goal_average - start_goal_average)} from start) but ended with "
            f"{end_cancelled_contracts} cancelled contract(s), {_signed_delta(stability_delta)} stability change, "
            f"{_signed_delta(trust_delta)} trust change, and {_signed_delta(debt_delta)} technical debt change."
        )
    return (
        f"Difficult finish for {scenario.name}: goal progress closed at {end_goal_average}% "
        f"({_signed_delta(end_goal_average - start_goal_average)} from start) and the board still faces "
        f"{end_cancelled_contracts} cancelled contract(s), {_signed_delta(stability_delta)} stability change, "
        f"{_signed_delta(morale_delta)} morale change, and {_signed_delta(debt_delta)} technical debt change."
    )


def _summary_status_snapshot_html(label: str, state: dict[str, object]) -> str:
    metrics = state.get("metrics", {})
    goals = state.get("goal_scores", {})
    customers = state.get("customers", [])
    active_contracts = len([customer for customer in customers if customer.get("status") == "active"]) if isinstance(customers, list) else 0
    cancelled_contracts = len([customer for customer in customers if customer.get("status") == "cancelled"]) if isinstance(customers, list) else 0
    rows = [
        ("Stability", int(metrics.get("stability", 0))),
        ("Trust", int(metrics.get("trust", 0))),
        ("Morale", int(metrics.get("morale", 0))),
        ("Technical debt", int(metrics.get("technical_debt", 0))),
        ("Goal average", _average_int(goals.values()) if isinstance(goals, dict) else 0),
        ("Active contracts", active_contracts),
        ("Cancelled contracts", cancelled_contracts),
    ]
    values_html = "".join(
        f"""
        <div class="summary-status-value">
          <span>{item_label}</span>
          <strong>{value}</strong>
        </div>
        """
        for item_label, value in rows
    )
    if label == "Starting status":
        note = "Opening baseline before the first decision is taken."
    else:
        note = "Final state after the last submitted turn."
    headline = _summary_status_headline(state)
    return f"""
      <article class="summary-status-card">
        <span class="panel-label">{label}</span>
        <h2>{headline}</h2>
        <p>{note}</p>
        <div class="summary-status-values">{values_html}</div>
      </article>
    """


def _summary_performance_snapshot_html(start_state: dict[str, object], end_state: dict[str, object]) -> str:
    start_metrics = start_state.get("metrics", {})
    end_metrics = end_state.get("metrics", {})
    start_goals = start_state.get("goal_scores", {})
    end_goals = end_state.get("goal_scores", {})
    changes = [
        ("Stability", int(end_metrics.get("stability", 0)) - int(start_metrics.get("stability", 0))),
        ("Trust", int(end_metrics.get("trust", 0)) - int(start_metrics.get("trust", 0))),
        ("Morale", int(end_metrics.get("morale", 0)) - int(start_metrics.get("morale", 0))),
        ("Technical debt", int(end_metrics.get("technical_debt", 0)) - int(start_metrics.get("technical_debt", 0))),
        (
            "Goal average",
            (_average_int(end_goals.values()) if isinstance(end_goals, dict) else 0)
            - (_average_int(start_goals.values()) if isinstance(start_goals, dict) else 0),
        ),
    ]
    performance_html = "".join(
        f"""
        <div class="summary-status-value summary-status-change {'positive' if delta > 0 else 'negative' if delta < 0 else 'neutral'}">
          <span>{label}</span>
          <strong>{_signed_delta(delta)}</strong>
        </div>
        """
        for label, delta in changes
    )
    overall_delta = _average_int(end_goals.values()) - _average_int(start_goals.values()) if isinstance(start_goals, dict) and isinstance(end_goals, dict) else 0
    if overall_delta > 0:
        performance_note = f"Goal progress improved by {abs(overall_delta)} points overall."
    elif overall_delta < 0:
        performance_note = f"Goal progress slipped by {abs(overall_delta)} points overall."
    else:
        performance_note = "Goal progress stayed flat overall."
    return f"""
      <article class="summary-status-card summary-status-card-performance">
        <span class="panel-label">How you performed</span>
        <h2>Net movement</h2>
        <p>{performance_note}</p>
        <div class="summary-status-values">{performance_html}</div>
      </article>
    """


def _summary_status_headline(state: dict[str, object]) -> str:
    goals = state.get("goal_scores", {})
    metrics = state.get("metrics", {})
    customers = state.get("customers", [])
    average_goal = _average_int(goals.values()) if isinstance(goals, dict) else 0
    cancelled = len([customer for customer in customers if customer.get("status") == "cancelled"]) if isinstance(customers, list) else 0
    stability = int(metrics.get("stability", 0))
    trust = int(metrics.get("trust", 0))
    if average_goal >= 72 and cancelled == 0 and stability >= 70 and trust >= 60:
        return "Operationally stronger and commercially intact"
    if average_goal >= 55:
        return "Meaningful progress with trade-offs still visible"
    return "The organization still needs recovery work"


def _skill_judgement_html(state: dict[str, object]) -> str:
    metrics = state.get("metrics", {})
    team = state.get("team_metrics", {})
    business = state.get("business_metrics", {})
    goals = state.get("goal_scores", {})
    customers = state.get("customers", [])
    active_customers = [customer for customer in customers if customer.get("status") == "active"] if isinstance(customers, list) else []
    customer_score = _average_int(customer.get("satisfaction", 0) for customer in active_customers) if active_customers else 30
    scores = [
        ("Strategic leadership", _average_int(goals.values()) if isinstance(goals, dict) else 0),
        ("Delivery judgement", _average_int([metrics.get("delivery_predictability", 0), 100 - int(metrics.get("technical_debt", 0))])),
        ("Team stewardship", _average_int([metrics.get("morale", 0), 100 - int(team.get("burnout_risk", 0))])),
        ("Customer/business judgement", _average_int([metrics.get("trust", 0), customer_score, min(100, int(business.get("profit_contribution", 0)) // 7)])),
    ]
    return "".join(
        f"""
        <article class="skill-card">
          <span>{label}</span>
          <strong>{score}%</strong>
          <p>{_score_judgement(score)}</p>
        </article>
        """
        for label, score in scores
    )


def _average_int(values) -> int:
    numbers = [int(value) for value in values]
    if not numbers:
        return 0
    return int(sum(numbers) / len(numbers))


def _score_judgement(score: int) -> str:
    if score >= 75:
        return "Strong"
    if score >= 55:
        return "Developing"
    return "At risk"


def _metric_label(metric_key: str) -> str:
    labels = {
        "stability": "Stability",
        "morale": "Morale",
        "technical_debt": "Technical debt",
        "trust": "Trust",
        "delivery_predictability": "Delivery",
        "incident_risk": "Incident risk",
        "support_load": "Backlog",
        "strategic_alignment": "Alignment",
        "monthly_revenue": "Revenue",
        "engineering_cost": "Cost",
        "profit_contribution": "Profit",
        "headcount": "Headcount",
        "team_capacity": "Capacity",
        "onboarding_health": "Onboarding",
        "management_load": "Mgmt load",
        "burnout_risk": "Burnout",
        "engineering_focus": "Focus",
        "observability_maturity": "Observability",
        "slo_health": "SLO health",
        "automation_level": "Automation",
        "toil_load": "Toil",
        "scale_the_team": "Scale team",
        "improve_delivery_reliability": "Reliability goal",
        "remove_toil": "Remove toil goal",
    }
    return labels.get(metric_key, metric_key.replace("_", " ").title())


def _metric_help_text(metric_key: str) -> str:
    notes = {
        "stability": "Operational resilience under customer and release pressure.",
        "morale": "Energy, resilience, and willingness to absorb change.",
        "technical_debt": "Accumulated drag from past shortcuts and unresolved work.",
        "trust": "How much the business trusts engineering commitments.",
        "delivery_predictability": "Commitment confidence and planning discipline.",
        "incident_risk": "Likelihood of customer-visible incidents and escalations.",
        "support_load": "Interrupts, support demand, and operational load.",
        "strategic_alignment": "How closely the team is working on the right business priorities.",
        "monthly_revenue": "Current revenue supported by the delivery model.",
        "engineering_cost": "Engineering cost that must be covered by the business model.",
        "profit_contribution": "Revenue left after engineering cost is absorbed.",
        "headcount": "Number of people currently on the team.",
        "team_capacity": "Usable engineering throughput after overhead and friction.",
        "onboarding_health": "How quickly new people become productive.",
        "management_load": "Coordination and people-management overhead.",
        "burnout_risk": "Risk the team is overextended for too long.",
        "engineering_focus": "Time the team can spend on meaningful work instead of interruptions.",
        "observability_maturity": "How easy it is to understand what the system is doing.",
        "slo_health": "How reliably the service meets its target.",
        "automation_level": "How much recurring work is handled automatically.",
        "toil_load": "Repeated manual work and operational drag.",
        "scale_the_team": "Progress toward adding durable engineering capacity.",
        "improve_delivery_reliability": "Progress toward consistent planning and delivery.",
        "remove_toil": "Progress toward eliminating repetitive low-value work.",
    }
    return notes.get(metric_key, _metric_label(metric_key))


def _signed_delta(delta: int) -> str:
    return f"+{delta}" if delta > 0 else str(delta)


def _trend_points(metric_history: list[dict[str, object]], metrics: dict[str, int]) -> dict[str, str]:
    history = metric_history or [{"turn": 1, "metrics": metrics}]
    return {
        "stability": _metric_polyline(history, "stability"),
        "trust": _metric_polyline(history, "trust"),
        "morale": _metric_polyline(history, "morale"),
        "technical_debt": _metric_polyline(history, "technical_debt"),
    }


def _goal_polyline(metric_history: list[dict[str, object]], goal_key: str) -> str:
    history = metric_history or [{"turn": 1, "goal_scores": {goal_key: 0}}]
    if len(history) == 1:
        score = int(history[0].get("goal_scores", {}).get(goal_key, 0))
        y = 104 - score
        return f"20,{y} 300,{y}"

    last_index = max(1, len(history) - 1)
    points = []
    for index, entry in enumerate(history):
        score = int(entry.get("goal_scores", {}).get(goal_key, 0))
        x = 20 + int((280 / last_index) * index)
        y = 104 - score
        points.append(f"{x},{y}")
    return " ".join(points)


def _metric_polyline(metric_history: list[dict[str, object]], metric_key: str) -> str:
    if len(metric_history) == 1:
        metric = int(metric_history[0]["metrics"][metric_key])
        y = 150 - metric
        return f"36,{y} 300,{y}"

    last_index = max(1, len(metric_history) - 1)
    points = []
    for index, entry in enumerate(metric_history):
        metric = int(entry["metrics"][metric_key])
        x = 36 + int((264 / last_index) * index)
        y = 150 - metric
        points.append(f"{x},{y}")
    return " ".join(points)


def _chart_labels(metric_history: list[dict[str, object]]) -> str:
    history = metric_history or [{"turn": 1}]
    last_index = max(1, len(history) - 1)
    labels = []
    for index, entry in enumerate(history):
        if index not in {0, len(history) - 1} and len(history) > 6 and index % 3 != 0:
            continue
        x = 36 + int((264 / last_index) * index)
        labels.append(f'<text class="chart-label" x="{x - 5}" y="162">{entry.get("turn", index + 1)}</text>')
    return "".join(labels)


def _language_toggle_html() -> str:
    locale = current_locale()
    current_label = t("English") if locale == "en" else t("Polish")
    english_checked = ' true' if locale == "en" else ' false'
    polish_checked = ' true' if locale == "pl" else ' false'
    return f"""
      <div class="language-toggle" data-language-toggle-root>
        <button class="language-toggle-button" type="button" data-language-toggle-button aria-haspopup="menu" aria-expanded="false" aria-label="{t("Language")}">
          <span data-language-toggle-label>{current_label}</span>
          <span class="language-toggle-caret" aria-hidden="true"></span>
        </button>
        <div class="language-toggle-menu" data-language-toggle-menu hidden role="menu" aria-label="{t("Language")}">
          <button class="language-toggle-option" type="button" data-language-option="en" role="menuitemradio" aria-checked="{english_checked.strip()}">{t("English")}</button>
          <button class="language-toggle-option" type="button" data-language-option="pl" role="menuitemradio" aria-checked="{polish_checked.strip()}">{t("Polish")}</button>
        </div>
      </div>
    """


def _render_shell(*, body_class: str, topbar_note: str, inner: str, current_user: UserRecord | None = None) -> str:
    return f"""<!doctype html>
<html lang="{current_locale()}">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>{t("Engineering Leadership Simulator")}</title>
    <meta name="description" content="{t("A leadership simulation about shipping, stability, team health, and business pressure.")}" />
    <link rel="stylesheet" href="/static/styles.css" />
  </head>
  <body class="{body_class}" data-theme-pending>
    <script>
      (() => {{
        const savedTheme = localStorage.getItem("els-theme") || "dark";
        document.body.classList.toggle("theme-light", savedTheme === "light");
        document.body.removeAttribute("data-theme-pending");
      }})();
    </script>
    <div class="page-shell">
      <div class="aurora aurora-one"></div>
      <div class="aurora aurora-two"></div>
      <div class="aurora aurora-three"></div>
      <header class="topbar">
        <a class="brand" href="/">
          <img class="brand-mark" src="/static/project-logo.png" alt="" />
          <span>{t("Engineering Leadership Simulator")}</span>
        </a>
        <nav class="topbar-nav" aria-label="{t("Main navigation")}">
          <a href="/my-simulations">{t("My simulations")}</a>
          <a href="/play">{t("New simulation")}</a>
          <span class="topbar-note">{topbar_note}</span>
          {_user_menu_html(current_user)}
          {_language_toggle_html()}
          <button class="theme-toggle" type="button" data-theme-toggle aria-label="{t("Switch color theme")}">{t("Light")}</button>
        </nav>
      </header>
{inner}
      <div class="action-confirm" data-action-confirm-modal hidden>
        <div class="action-confirm-backdrop" data-action-confirm-cancel></div>
        <section class="action-confirm-panel" role="dialog" aria-modal="true" aria-labelledby="action-confirm-title">
          <span class="panel-label">{t("Confirm action")}</span>
          <h2 id="action-confirm-title">{t("Remove simulation?")}</h2>
          <p data-action-confirm-copy>{t("This cannot be undone.")}</p>
          <div class="action-confirm-actions">
            <button class="ghost-link" type="button" data-action-confirm-cancel>{t("Cancel")}</button>
            <button class="ghost-link danger-link" type="button" data-action-confirm-submit>{t("Remove")}</button>
          </div>
        </section>
      </div>
    </div>
    <script>
      (() => {{
        const applyTheme = (theme) => {{
          const isLight = theme === "light";
          document.body.classList.toggle("theme-light", isLight);
          document.querySelectorAll("[data-theme-toggle]").forEach((button) => {{
            button.textContent = isLight ? "{t("Dark")}" : "{t("Light")}";
            button.setAttribute("aria-label", isLight ? "{t("Switch to dark mode")}" : "{t("Switch to light mode")}");
          }});
        }};

        const savedTheme = localStorage.getItem("els-theme") || "dark";
        applyTheme(savedTheme);

        document.querySelectorAll("[data-theme-toggle]").forEach((button) => {{
          button.addEventListener("click", () => {{
            const nextTheme = document.body.classList.contains("theme-light") ? "dark" : "light";
            localStorage.setItem("els-theme", nextTheme);
            applyTheme(nextTheme);
          }});
        }});

        document.querySelectorAll("[data-language-toggle-root]").forEach((root) => {{
          const button = root.querySelector("[data-language-toggle-button]");
          const menu = root.querySelector("[data-language-toggle-menu]");
          const options = root.querySelectorAll("[data-language-option]");
          if (!button || !menu) return;

          const closeMenu = () => {{
            root.classList.remove("is-open");
            button.setAttribute("aria-expanded", "false");
            menu.hidden = true;
          }};

          const openMenu = () => {{
            root.classList.add("is-open");
            button.setAttribute("aria-expanded", "true");
            menu.hidden = false;
          }};

          button.addEventListener("click", (event) => {{
            event.preventDefault();
            event.stopPropagation();
            if (root.classList.contains("is-open")) {{
              closeMenu();
            }} else {{
              openMenu();
            }}
          }});

          options.forEach((option) => {{
            option.addEventListener("click", () => {{
              const selected = option.dataset.languageOption === "pl" ? "pl" : "en";
              document.cookie = "{LOCALE_COOKIE_NAME}=" + selected + "; path=/; max-age=31536000; samesite=lax";
              window.location.reload();
            }});
          }});

          menu.addEventListener("click", (event) => {{
            event.stopPropagation();
          }});

          document.addEventListener("click", (event) => {{
            if (!root.contains(event.target)) {{
              closeMenu();
            }}
          }});

          document.addEventListener("keydown", (event) => {{
            if (event.key === "Escape") {{
              closeMenu();
            }}
          }});
        }});

        const actionModal = document.querySelector("[data-action-confirm-modal]");
        let pendingActionForm = null;
        if (actionModal) {{
          const titleNode = actionModal.querySelector("#action-confirm-title");
          const copyNode = actionModal.querySelector("[data-action-confirm-copy]");
          const closeActionModal = () => {{
            actionModal.hidden = true;
            pendingActionForm = null;
          }};

          document.querySelectorAll("form[data-action-confirm]").forEach((form) => {{
            form.addEventListener("submit", (event) => {{
              if (form.dataset.confirmed === "true") return;
              event.preventDefault();
              pendingActionForm = form;
              titleNode.textContent = form.dataset.confirmTitle || "Confirm action";
              copyNode.textContent = form.dataset.confirmCopy || "Are you sure you want to continue?";
              actionModal.hidden = false;
            }});
          }});

          actionModal.querySelectorAll("[data-action-confirm-cancel]").forEach((button) => {{
            button.addEventListener("click", closeActionModal);
          }});

          actionModal.querySelector("[data-action-confirm-submit]").addEventListener("click", () => {{
            if (!pendingActionForm) return;
            pendingActionForm.dataset.confirmed = "true";
            pendingActionForm.requestSubmit();
            closeActionModal();
          }});

          document.addEventListener("keydown", (event) => {{
            if (event.key === "Escape" && !actionModal.hidden) {{
              closeActionModal();
            }}
          }});
        }}
      }})();
    </script>
  </body>
</html>
"""

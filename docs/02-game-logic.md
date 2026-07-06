# Game Logic

## Core Loop
Each turn represents a sprint or a week.

Turn flow:
1. Present business request or priority shift
2. Generate system and team events
3. Let the player choose actions
4. Resolve consequences
5. Update state and score

## Player Cadence
The game should support asynchronous play.

Cadence rules:
- A player can make at least one decision per real-world week.
- A player can also return more frequently, including daily.
- Each decision advances the simulation by exactly one in-game week.
- Real-world time between logins does not need to match in-game time exactly.

This means the player controls pace, but every submitted decision still resolves one weekly simulation step.

## Campaign Setup
Before the first turn, the player should configure the run.

Setup fields:
- Scenario selection
- Scenario date
- Play speed, with at least `weekly` and `daily`
- Total number of turns
- Difficulty level

Default campaign length:
- 20 turns

The date anchors the scenario in time and gives the story a concrete starting point.

## Scenario Files
Scenarios should live in structured content files, not in the page code.

Each scenario file should define:
- Scenario key
- Scenario name
- Scenario description
- Default start date
- Default turn count
- Default play speed
- Default difficulty
- Starting metrics

Default scenario:
- Fast growing product team

Recommended scenario storage:

```text
src/engineering_leadership_simulator/content/scenarios/
  fast_growing_product_team/
    scenario.json
    turns.json
    decisions.json
    consequences.json
```

Purpose:
- `scenario.json`: company context, strategic goals, starting metrics, stakeholders, forces, success criteria
- `turns.json`: what each round is about, what information appears to the player, and which events are active
- `decisions.json`: choices available to the player, grouped by turn or event
- `consequences.json`: what happens after decisions are made, including immediate and delayed effects

This keeps scenario authoring manageable once the game has 20 turns and multiple decision paths.

The default scenario now starts this structure at:

```text
src/engineering_leadership_simulator/content/scenarios/fast_growing_product_team/
  README.md
  turns.json
```

The first `turns.json` defines all 20 campaign turns at the scenario-design level. It describes what each round is about, which forces are active, which management skill is tested, what signals the player sees, and what trade-off the decision should expose.

## Default Scenario: Fast Growing Product Team
The first playable scenario is `fast_growing_product_team`.

Company:
- Name: Northstar Analytics
- Stage: Series B scale-up
- Product: B2B analytics platform for revenue teams
- Engineering team: 18 people across backend, frontend, data, QA, engineering management, and product engineering leadership

Starting situation:
- The company has product-market fit and is signing larger customers faster than the platform was designed to support.
- The system still reflects startup speed: a core monolith, fragile reporting pipeline, limited observability, and incomplete test coverage.
- Engineering is perceived as the bottleneck by Sales, Support, Product, and company leadership.

Player role:
- The player leads the product engineering team.
- The player makes weekly leadership decisions that affect delivery, reliability, morale, technical debt, and stakeholder trust.
- The default campaign is 20 turns.

Strategic goals for the manager:
- Grow the team and prepare for growing demand.
- Improve processes to be more reliable and reduce delivery time.
- Remove toil work to grow performance.

First week:
- Sales asks for a committed enterprise export date before a strategic customer call.
- Support escalates repeated dashboard timeouts from customer accounts.
- The Product Owner wants to protect a Friday roadmap demo while engineers are being pulled into escalations.

Core conflict:
- The business needs enterprise features to close deals.
- The team needs reliability work, focus, and technical debt reduction.
- Most choices should improve one pressure while worsening or delaying another.

Starting metrics:
- Stability: 61
- Morale: 74
- Technical debt: 68
- Stakeholder trust: 57
- Delivery predictability: 52
- Incident risk: 63
- Support load: 71
- Strategic alignment: 58

Scenario success criteria:
- Complete 20 turns without any core metric reaching a critical threshold.
- Improve stakeholder trust while keeping technical debt from increasing.
- Reduce incident risk and support load by the end of the campaign.
- Preserve team morale while still making credible business commitments.

## Simulation State
The simulation should track a small number of core state groups.

Technical state:
- Technical debt
- Stability
- Incident risk
- Deployment throughput

Team state:
- Morale
- Burnout risk
- Capacity
- Trust in leadership

Business state:
- Stakeholder trust
- Delivery predictability
- Pressure level
- Feature throughput

## Board View
The main play screen should present the game as a board-like dashboard.

The board view should show:
- Current company story and scenario title
- Current week or turn number
- Core metrics
- Recent events
- Current business request
- Available actions
- Progress over time

The goal is to let the player understand the state of the company quickly and make a weekly decision with enough context.

## Default Board
The first implemented board should be the Atlas board.

Atlas is the initial reference layout for:
- Clean metrics presentation
- Clear action areas
- Strong visual hierarchy
- Readable progress tracking

Other board styles can return later after the gameplay loop is proven.

## Leadership Skill Model
The game should score the player on a leadership rubric.

Recommended dimensions:
- Prioritization
- Technical judgment
- Incident handling
- Delegation
- Communication
- Systems thinking
- Team care
- Risk management

Each action should influence one or more dimensions.

## Actions
Player actions should be framed as leadership decisions, not just feature choices.

Example action groups:
- Delivery decisions
- Engineering decisions
- Operational decisions
- Team decisions

Example actions:
- Ship feature as planned
- Reduce scope
- Delay delivery for stability work
- Refactor legacy code
- Add tests
- Roll back production
- Improve observability
- Reassign team members

## Consequences
Every decision should have trade-offs.

Example pattern:
- Short-term gain in delivery
- Medium-term cost in debt or risk
- Possible morale impact
- Possible change to stakeholder trust

The system should support:
- Immediate effects
- Delayed effects
- Compounding effects
- State-triggered effects

## Events
Events should be a mix of:
- Random
- State-driven
- Scenario-driven
- Consequence-driven

Examples:
- Production outage
- Key engineer leaves
- Security vulnerability
- Traffic spike
- Dependency failure
- CEO asks for acceleration
- Audit request

## Failure And Ending Conditions
The game can end by failure or completion.

Failure triggers:
- Stability reaches critical threshold
- Morale collapses
- Stakeholder trust reaches zero
- Debt becomes unsustainable

Optional success triggers for later:
- Survive a fixed number of turns
- Reach a target leadership score
- Stabilize a distressed company

## MVP Rule Scope
For the first version, keep the logic simple:
- 5 to 10 scenarios
- A small metric set
- Clear action effects
- No hidden complex economy
- No advanced AI opponent

## Session And Persistence
The simulation should persist between visits.

Required MVP concepts:
- User account
- Saved game state
- Current turn number
- Last decision timestamp
- Reminder eligibility

The player should be able to leave and return later without losing progress.

## Game Start Storage Flow
When the player submits setup, the backend should create a saved game session.

Flow:
1. Load the selected scenario template from structured content.
2. Copy the player's setup choices into `setup_json`.
3. Generate the initial playable state into `state_json`.
4. Store the row in `game_sessions`.
5. Redirect the player to `/games/{session_id}`.

`setup_json` stores player-specific configuration:
- Scenario key and scenario name
- Scenario start date
- Total turns
- Play speed
- Difficulty
- Enabled forces
- Initial leadership slider values

`state_json` stores current game progress:
- Current turn
- Current metrics
- Active events
- Decision history
- Event history

The board should render from the saved session, not directly from setup form fields.

## Scenario Structure
Every scenario should define:
- Starting company type
- Initial story
- Initial state values
- Early pressure points
- Expected difficulty curve
- Initial scenario date
- Default campaign length
- Default play speed
- Default difficulty

## Engineering Forces
The simulation should include configurable forces acting on the engineering team.

Forces:
- Sales team
- Delivery team
- Support team
- Product owner
- Company strategy
- Unforeseen external factors

These forces should be available as setup checkboxes so the player can decide which pressures will be active in the simulation.

This gives the player context before the first decision and establishes the tone of the campaign.

Default scenario force pressure:
- Sales team: high pressure for enterprise delivery commitments.
- Delivery team: medium-high pressure for stable scope and predictable planning.
- Support team: high pressure from repeated customer escalations.
- Product owner: medium pressure to keep the roadmap narrative coherent.
- Company strategy: medium-high pressure to move upmarket safely.
- Unforeseen external factors: medium pressure from unpredictable incidents, security advisories, or availability problems.

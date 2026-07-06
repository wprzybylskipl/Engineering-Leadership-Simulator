from __future__ import annotations

from textwrap import dedent


def get_email_templates() -> list[tuple[str, str, str]]:
    return [
        (
            "welcome",
            "Welcome to Engineering Leadership Simulator",
            dedent(
                """
                Hi {name},

                Your account is ready.

                You can return to your active game at any time and continue from the last saved turn.

                Best,
                Engineering Leadership Simulator
                """
            ).strip(),
        ),
        (
            "inactivity_reminder",
            "Your engineering leadership simulation is waiting",
            dedent(
                """
                Hi {name},

                Your current game has been waiting for your next decision.
                When you return, the exact board state will be restored so you can continue from where you left off.

                Current campaign:
                - Scenario: {scenario_name}
                - Turn: {turn}
                - Last activity: {last_activity}

                Best,
                Engineering Leadership Simulator
                """
            ).strip(),
        ),
        (
            "weekly_digest",
            "Your latest simulation progress",
            dedent(
                """
                Hi {name},

                Here is your latest progress summary.

                - Scenario: {scenario_name}
                - Current turn: {turn}
                - Difficulty: {difficulty}
                - Updated at: {updated_at}

                Best,
                Engineering Leadership Simulator
                """
            ).strip(),
        ),
    ]

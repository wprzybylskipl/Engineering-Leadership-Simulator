# Processed Feedback

1. Route simulation `/5`
   - Add strategic goal charts with X-axis showing turns and Y-axis showing value.

2. Turn archive
   - Group decisions by turn.
   - Place the turn results button next to each grouped turn.
   - Remove the turn results section from the bottom of the page.

3. Scenario expansion
   - Add a situation to the "Fast growing product team" scenario where the sales team asks for demo support.
   - If chosen, the outcome should be winning a contract.
   - The scenario should create high pressure, more income, and additional challenges.

4. Difficulty tuning
   - Investigate why "challenge me" difficulty always uses only one force per turn.
   - Expected scaling:
     - Easy: 1 force per turn
     - Moderate: 2 to 3 forces per turn
     - Challenge me: up to 5 to 6 forces per turn

5. Turn result and game board metrics
   - Improve turn result metric display for:
     - Revenue
     - Profit
     - Capacity
     - Headcount
     - Stability
     - Morale
     - Trust
     - Debt
   - Use clearer labels, including "technical debt" instead of "debt" where appropriate.
   - Add hover text/tooltips with a short explanation for each metric.
   - Apply the same treatment on the game board route `/simulation/:id`.

6. Scenario selection
   - Rename the default scenario label to "Fast growth" for the "Fast growing product team" scenario.
   - Make each scenario in the Available scenarios section clickable.
   - Clicking a scenario should open a new simulation setup preselected with that scenario.
   - Apply the same click-through behavior to all remaining scenarios.

7. Account info
   - Add a lightweight user info element to the left of the light/dark mode toggle.
   - Show the user name as the label.
   - Clicking it should reveal details including the unique URL for that user.

8. Copyable unique URL
   - User profiles now expose a copyable unique URL in the account menu instead of requiring the link itself to be clickable.

9. Scenario start date removal
   - Removed the scenario start date from the game setup form, board summary, setup state, and scenario content.

10. Turn result timing
    - Removed the immediate post-decision feedback panel from the board so turn results only appear after the turn is submitted.

11. Summary page refresh
   - Updated the summary chart labels to `Turn` and `Value`.
   - Added a clearer final judgement that compares the opening baseline, performance delta, and final state.
   - Added start, performance, and end status panels to make the result more tangible.

12. My simulations page cleanup
   - Removed the unnecessary `Open simulation` button from closed simulations.
   - Added status-based visual treatment and filter chips for in-progress vs closed simulations.
   - Moved the row actions below the simulation description/goals so the buttons render as a separate lower row.

13. Setup simplification and turn cap
   - Capped simulations at 30 turns in setup and backend normalization.
   - Removed editable force checkboxes from setup and replaced them with read-only scenario force information.

14. New scenarios and logic review
   - Added `Mature platform organization` and `Turnaround company` to the main scenario catalog.
   - Added 20-turn playable turn scripts for both scenarios so they can be selected from the homepage and opened in setup.
   - Reviewed the simulation flow for stuck states; no blocking path was found, but the two new scenarios currently reuse the shared decision pool and turn cadence, so they are playable first-pass scenarios rather than fully bespoke campaign arcs yet.

15. Turn 5 demo options
   - Added turn-5-specific demo choices that directly address the live demo pressure.
   - Promoted the runbook option into the visible small-choice lane so it appears alongside the live demo and rehearsal paths.
   - Updated the turn 5 prompt to mention rehearsal and support planning explicitly.

16. Setup-page stakeholder copy
   - Updated the setup helper text to describe the stakeholders and external factors the player manages in the simulation.
   - Applied the change in both English and Polish.

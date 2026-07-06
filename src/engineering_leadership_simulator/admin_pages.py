from __future__ import annotations

from html import escape

from engineering_leadership_simulator.storage import GameSessionRecord, UserRecord


def _theme_toggle_html() -> str:
    return '<button class="theme-toggle theme-toggle-floating" type="button" data-theme-toggle aria-label="Switch color theme">Light</button>'


def _theme_init_html() -> str:
    return """
    <script>
      (() => {
        const savedTheme = localStorage.getItem("els-theme") || "dark";
        document.body.classList.toggle("theme-light", savedTheme === "light");
        document.body.removeAttribute("data-theme-pending");
      })();
    </script>
    """


def _theme_script_html() -> str:
    return """
    <script>
      (() => {
        const applyTheme = (theme) => {
          const isLight = theme === "light";
          document.body.classList.toggle("theme-light", isLight);
          document.querySelectorAll("[data-theme-toggle]").forEach((button) => {
            button.textContent = isLight ? "Dark" : "Light";
            button.setAttribute("aria-label", isLight ? "Switch to dark mode" : "Switch to light mode");
          });
        };

        const savedTheme = localStorage.getItem("els-theme") || "dark";
        applyTheme(savedTheme);

        document.querySelectorAll("[data-theme-toggle]").forEach((button) => {
          button.addEventListener("click", () => {
            const nextTheme = document.body.classList.contains("theme-light") ? "dark" : "light";
            localStorage.setItem("els-theme", nextTheme);
            applyTheme(nextTheme);
          });
        });
      })();
    </script>
    """


def build_admin_page_html(*, users: list[UserRecord], sessions: list[GameSessionRecord], templates: list[dict[str, str]]) -> str:
    users_rows = "\n".join(
        f"""
        <tr>
          <td>{user.display_name}</td>
          <td>{user.email or 'Guest'}</td>
          <td>{user.role}</td>
          <td>{user.status}</td>
          <td>{user.auth_type}</td>
          <td>{user.public_code or '-'}</td>
          <td>
            <form method="post" action="/admin/users/{user.id}/toggle">
              <button class="mini-button" type="submit">{'Suspend' if user.status == 'active' else 'Activate'}</button>
            </form>
          </td>
        </tr>
        """
        for user in users
    )
    session_rows = "\n".join(
        f"""
        <tr>
          <td>#{session.id}</td>
          <td>{session.user_id}</td>
          <td>{session.scenario_key}</td>
          <td>{session.current_turn}</td>
          <td>{session.status}</td>
          <td>{session.last_activity_at}</td>
        </tr>
        """
        for session in sessions
    )
    template_rows = "\n".join(
        f"""
        <article class="template-card">
          <span class="panel-label">{template['template_key']}</span>
          <strong>{template['subject']}</strong>
          <p>{template['body']}</p>
        </article>
        """
        for template in templates
    )

    return f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Admin Panel - Engineering Leadership Simulator</title>
    <link rel="stylesheet" href="/static/styles.css" />
  </head>
  <body class="page-board theme-atlas" data-theme-pending>
    {_theme_init_html()}
    <div class="page-shell">
      <header class="topbar">
        <a class="brand" href="/"><img class="brand-mark" src="/static/project-logo.png" alt="" /><span>Engineering Leadership Simulator</span></a>
        <nav class="topbar-nav" aria-label="Admin navigation">
          <div class="topbar-note">Admin panel</div>
          {_theme_toggle_html()}
        </nav>
      </header>
      <main class="admin-layout">
        <section class="board-summary">
          <div>
            <p class="eyebrow">Admin panel</p>
            <h1>Operations and usage overview</h1>
            <p class="lede">Use this screen to watch users, sessions, and the current state of the simulation.</p>
          </div>
        </section>

        <section class="board-mini-card">
          <span class="panel-label">Users</span>
          <table class="admin-table">
            <thead>
              <tr><th>Name</th><th>Email</th><th>Role</th><th>Status</th><th>Type</th><th>Code</th><th>Actions</th></tr>
            </thead>
            <tbody>{users_rows}</tbody>
          </table>
        </section>

        <section class="board-mini-card">
          <span class="panel-label">Games being played</span>
          <table class="admin-table">
            <thead>
              <tr><th>Session</th><th>User</th><th>Scenario</th><th>Turn</th><th>Status</th><th>Updated</th></tr>
            </thead>
            <tbody>{session_rows}</tbody>
          </table>
        </section>

        <section class="board-mini-card">
          <span class="panel-label">Email templates</span>
          <div class="template-grid">{template_rows}</div>
        </section>
      </main>
    </div>
    {_theme_script_html()}
  </body>
</html>
"""


def build_signup_page_html() -> str:
    return f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Create account</title>
    <link rel="stylesheet" href="/static/styles.css" />
  </head>
  <body class="page-home" data-theme-pending>
    {_theme_init_html()}
    <div class="page-shell">
      {_theme_toggle_html()}
      <main class="auth-page">
        <section class="setup-card">
          <p class="eyebrow">Create account</p>
          <h1>Start with an email or a guest code</h1>
          <p class="lede">If you do not want to share an email, create a guest profile with a private access code and password.</p>
          <form class="auth-form" method="post">
            <label class="config-field"><span>Name</span><input name="display_name" required /></label>
            <label class="config-field"><span>Email optional</span><input name="email" type="email" /></label>
            <label class="config-field"><span>Password</span><input name="password" type="password" required /></label>
            <button class="start-button" type="submit">Create account</button>
          </form>
          <div class="auth-actions">
            <a class="ghost-link" href="/play">Back to simulation setup</a>
            <a class="ghost-link" href="/login">Log in instead</a>
          </div>
        </section>
      </main>
    </div>
    {_theme_script_html()}
  </body>
</html>
"""


def build_login_page_html() -> str:
    return f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Log in</title>
    <link rel="stylesheet" href="/static/styles.css" />
  </head>
  <body class="page-home" data-theme-pending>
    {_theme_init_html()}
    <div class="page-shell">
      {_theme_toggle_html()}
      <main class="auth-page">
        <section class="setup-card">
          <p class="eyebrow">Log in</p>
          <h1>Resume your saved simulation</h1>
          <form class="auth-form" method="post">
            <label class="config-field"><span>Email or guest code</span><input name="identifier" required /></label>
            <label class="config-field"><span>Password</span><input name="password" type="password" required /></label>
            <button class="start-button" type="submit">Log in</button>
          </form>
          <div class="auth-actions">
            <a class="ghost-link" href="/play">Back to simulation setup</a>
            <a class="ghost-link" href="/signup">Create account</a>
          </div>
        </section>
      </main>
    </div>
    {_theme_script_html()}
  </body>
</html>
"""


def build_guest_created_page_html(public_code: str, join_url: str) -> str:
    safe_public_code = escape(public_code)
    safe_join_url = escape(join_url, quote=True)
    return f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Guest access created</title>
    <link rel="stylesheet" href="/static/styles.css" />
  </head>
  <body class="page-home" data-theme-pending>
    {_theme_init_html()}
    <div class="page-shell">
      {_theme_toggle_html()}
      <main class="auth-page">
        <section class="setup-card">
          <p class="eyebrow">Guest access created</p>
          <h1>Save this access code</h1>
          <p class="lede">Use this link to return without sharing an email address.</p>
          <div class="guest-code-box">
            <strong>{safe_public_code}</strong>
            <div class="copy-link-row">
              <input id="guestJoinUrl" value="{safe_join_url}" readonly />
              <button class="mini-button copy-button" type="button" data-copy-target="guestJoinUrl">Copy URL</button>
            </div>
            <p class="copy-status" id="copyStatus" aria-live="polite"></p>
          </div>
          <div class="auth-actions">
            <a class="start-button" href="/play">Continue to simulation setup</a>
            <a class="ghost-link" href="/">Back to home</a>
          </div>
        </section>
      </main>
    </div>
    <script>
      const copyButton = document.querySelector("[data-copy-target]");
      const copyStatus = document.getElementById("copyStatus");
      copyButton?.addEventListener("click", async () => {{
        const input = document.getElementById(copyButton.dataset.copyTarget);
        input.select();
        input.setSelectionRange(0, input.value.length);

        try {{
          await navigator.clipboard.writeText(input.value);
          copyStatus.textContent = "Copied to clipboard.";
        }} catch (error) {{
          document.execCommand("copy");
          copyStatus.textContent = "URL selected and copied.";
        }}
      }});
    </script>
    {_theme_script_html()}
  </body>
</html>
"""


def build_join_page_html(public_code: str) -> str:
    return f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Join simulation</title>
    <link rel="stylesheet" href="/static/styles.css" />
  </head>
  <body class="page-home" data-theme-pending>
    {_theme_init_html()}
    <div class="page-shell">
      {_theme_toggle_html()}
      <main class="auth-page">
        <section class="setup-card">
          <p class="eyebrow">Join simulation</p>
          <h1>Enter your guest password</h1>
          <p class="lede">This guest link is tied to a private code.</p>
          <form class="auth-form" method="post">
            <label class="config-field"><span>Guest password</span><input name="password" type="password" required /></label>
            <button class="start-button" type="submit">Join simulation</button>
          </form>
          <p class="guest-code-note">Access code: {public_code}</p>
          <div class="auth-actions">
            <a class="ghost-link" href="/play">Back to simulation setup</a>
            <a class="ghost-link" href="/">Back to home</a>
          </div>
        </section>
      </main>
    </div>
    {_theme_script_html()}
  </body>
</html>
"""

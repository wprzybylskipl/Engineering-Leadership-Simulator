from __future__ import annotations

from html import escape

from engineering_leadership_simulator.i18n import current_locale, set_locale, t
from engineering_leadership_simulator.storage import GameSessionRecord, UserRecord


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


def _theme_toggle_html() -> str:
    return f'<button class="theme-toggle theme-toggle-floating" type="button" data-theme-toggle aria-label="{t("Switch color theme")}">{t("Light")}</button>'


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

        document.querySelectorAll("[data-language-toggle-root]").forEach((root) => {
          const button = root.querySelector("[data-language-toggle-button]");
          const menu = root.querySelector("[data-language-toggle-menu]");
          const options = root.querySelectorAll("[data-language-option]");
          if (!button || !menu) return;

          const closeMenu = () => {
            root.classList.remove("is-open");
            button.setAttribute("aria-expanded", "false");
            menu.hidden = true;
          };

          const openMenu = () => {
            root.classList.add("is-open");
            button.setAttribute("aria-expanded", "true");
            menu.hidden = false;
          };

          button.addEventListener("click", (event) => {
            event.preventDefault();
            event.stopPropagation();
            if (root.classList.contains("is-open")) {
              closeMenu();
            } else {
              openMenu();
            }
          });

          options.forEach((option) => {
            option.addEventListener("click", () => {
              const selected = option.dataset.languageOption === "pl" ? "pl" : "en";
              document.cookie = "els-lang=" + selected + "; path=/; max-age=31536000; samesite=lax";
              window.location.reload();
            });
          });

          menu.addEventListener("click", (event) => {
            event.stopPropagation();
          });

          document.addEventListener("click", (event) => {
            if (!root.contains(event.target)) {
              closeMenu();
            }
          });

          document.addEventListener("keydown", (event) => {
            if (event.key === "Escape") {
              closeMenu();
            }
          });
        });
      })();
    </script>
    """


def build_admin_page_html(*, users: list[UserRecord], sessions: list[GameSessionRecord], templates: list[dict[str, str]], locale: str = "en") -> str:
    set_locale(locale)
    users_rows = "\n".join(
        f"""
        <tr>
          <td>{user.display_name}</td>
          <td>{user.email or t("Guest")}</td>
          <td>{user.role}</td>
          <td>{user.status}</td>
          <td>{user.auth_type}</td>
          <td>{user.public_code or '-'}</td>
          <td>
            <form method="post" action="/admin/users/{user.id}/toggle">
              <button class="mini-button" type="submit">{t("Suspend") if user.status == "active" else t("Activate")}</button>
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
<html lang="{current_locale()}">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>{t("Admin Panel")} - {t("Engineering Leadership Simulator")}</title>
    <link rel="stylesheet" href="/static/styles.css" />
  </head>
  <body class="page-board theme-atlas" data-theme-pending>
    {_theme_init_html()}
    <div class="page-shell">
      <header class="topbar">
        <a class="brand" href="/"><img class="brand-mark" src="/static/project-logo.png" alt="" /><span>Engineering Leadership Simulator</span></a>
        <nav class="topbar-nav" aria-label="Admin navigation">
          <div class="topbar-note">{t("Admin panel")}</div>
          {_language_toggle_html()}
          {_theme_toggle_html()}
        </nav>
      </header>
      <main class="admin-layout">
        <section class="board-summary">
          <div>
            <p class="eyebrow">{t("Admin panel")}</p>
            <h1>{t("Operations and usage overview")}</h1>
            <p class="lede">{t("Use this screen to watch users, sessions, and the current state of the simulation.")}</p>
          </div>
        </section>

        <section class="board-mini-card">
          <span class="panel-label">{t("Users")}</span>
          <table class="admin-table">
            <thead>
              <tr><th>{t("Name")}</th><th>{t("Email")}</th><th>{t("Role")}</th><th>{t("Status")}</th><th>{t("Type")}</th><th>{t("Code")}</th><th>{t("Actions")}</th></tr>
            </thead>
            <tbody>{users_rows}</tbody>
          </table>
        </section>

        <section class="board-mini-card">
          <span class="panel-label">{t("Games being played")}</span>
          <table class="admin-table">
            <thead>
              <tr><th>{t("Session")}</th><th>{t("User")}</th><th>{t("Scenario")}</th><th>{t("Turn")}</th><th>{t("Status")}</th><th>{t("Updated")}</th></tr>
            </thead>
            <tbody>{session_rows}</tbody>
          </table>
        </section>

        <section class="board-mini-card">
          <span class="panel-label">{t("Email templates")}</span>
          <div class="template-grid">{template_rows}</div>
        </section>
      </main>
    </div>
    {_theme_script_html()}
  </body>
</html>
"""


def build_signup_page_html(*, locale: str = "en") -> str:
    set_locale(locale)
    return f"""<!doctype html>
<html lang="{current_locale()}">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>{t("Create account")}</title>
    <link rel="stylesheet" href="/static/styles.css" />
  </head>
  <body class="page-home" data-theme-pending>
    {_theme_init_html()}
    <div class="page-shell">
      {_language_toggle_html()}
      {_theme_toggle_html()}
      <main class="auth-page">
        <section class="setup-card">
          <p class="eyebrow">{t("Create account")}</p>
          <h1>{t("Create a private account")}</h1>
          <p class="lede">{t("Use a display name and password. You will get a private access code after signup.")}</p>
          <form class="auth-form" method="post">
            <label class="config-field"><span>{t("Name")}</span><input name="display_name" required /></label>
            <label class="config-field"><span>{t("Password")}</span><input name="password" type="password" required /></label>
            <button class="start-button" type="submit">{t("Create account")}</button>
          </form>
          <div class="auth-actions">
            <a class="ghost-link" href="/play">{t("Back to simulation setup")}</a>
            <a class="ghost-link" href="/login">{t("Log in instead")}</a>
          </div>
        </section>
      </main>
    </div>
    {_theme_script_html()}
  </body>
</html>
"""


def build_login_page_html(*, locale: str = "en") -> str:
    set_locale(locale)
    return f"""<!doctype html>
<html lang="{current_locale()}">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Log in</title>
    <link rel="stylesheet" href="/static/styles.css" />
  </head>
  <body class="page-home" data-theme-pending>
    {_theme_init_html()}
    <div class="page-shell">
      {_language_toggle_html()}
      {_theme_toggle_html()}
      <main class="auth-page">
        <section class="setup-card">
          <p class="eyebrow">{t("Log in")}</p>
          <h1>{t("Resume your saved simulation")}</h1>
          <form class="auth-form" method="post">
            <label class="config-field"><span>{t("Email or guest code")}</span><input name="identifier" required /></label>
            <label class="config-field"><span>{t("Password")}</span><input name="password" type="password" required /></label>
            <button class="start-button" type="submit">{t("Log in")}</button>
          </form>
          <div class="auth-actions">
            <a class="ghost-link" href="/play">{t("Back to simulation setup")}</a>
            <a class="ghost-link" href="/signup">{t("Create account")}</a>
          </div>
        </section>
      </main>
    </div>
    {_theme_script_html()}
  </body>
</html>
"""


def build_guest_created_page_html(public_code: str, join_url: str, *, locale: str = "en") -> str:
    set_locale(locale)
    safe_public_code = escape(public_code)
    safe_join_url = escape(join_url, quote=True)
    return f"""<!doctype html>
<html lang="{current_locale()}">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Guest access created</title>
    <link rel="stylesheet" href="/static/styles.css" />
  </head>
  <body class="page-home" data-theme-pending>
    {_theme_init_html()}
    <div class="page-shell">
      {_language_toggle_html()}
      {_theme_toggle_html()}
      <main class="auth-page">
        <section class="setup-card">
          <p class="eyebrow">{t("Guest access created")}</p>
          <h1>{t("Save this access code")}</h1>
          <p class="lede">{t("Use this link to return without sharing an email address.")}</p>
          <div class="guest-code-box">
            <strong>{safe_public_code}</strong>
            <div class="copy-link-row">
              <input id="guestJoinUrl" value="{safe_join_url}" readonly />
              <button class="mini-button copy-button" type="button" data-copy-target="guestJoinUrl">{t("Copy URL")}</button>
            </div>
            <p class="copy-status" id="copyStatus" aria-live="polite"></p>
          </div>
          <div class="auth-actions">
            <a class="start-button" href="/play">{t("Continue to simulation setup")}</a>
            <a class="ghost-link" href="/">{t("Back to home")}</a>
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


def build_join_page_html(public_code: str, *, locale: str = "en") -> str:
    set_locale(locale)
    return f"""<!doctype html>
<html lang="{current_locale()}">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Join simulation</title>
    <link rel="stylesheet" href="/static/styles.css" />
  </head>
  <body class="page-home" data-theme-pending>
    {_theme_init_html()}
    <div class="page-shell">
      {_language_toggle_html()}
      {_theme_toggle_html()}
      <main class="auth-page">
        <section class="setup-card">
          <p class="eyebrow">{t("Join simulation")}</p>
          <h1>{t("Enter your guest password")}</h1>
          <p class="lede">{t("This guest link is tied to a private code.")}</p>
          <form class="auth-form" method="post">
            <label class="config-field"><span>{t("Guest password")}</span><input name="password" type="password" required /></label>
            <button class="start-button" type="submit">{t("Join simulation")}</button>
          </form>
          <p class="guest-code-note">{t("Access code:")} {public_code}</p>
          <div class="auth-actions">
            <a class="ghost-link" href="/play">{t("Back to simulation setup")}</a>
            <a class="ghost-link" href="/">{t("Back to home")}</a>
          </div>
        </section>
      </main>
    </div>
    {_theme_script_html()}
  </body>
</html>
"""

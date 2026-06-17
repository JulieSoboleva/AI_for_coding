from flask import Blueprint, Response

home_bp = Blueprint("home", __name__)

LANDING_HTML = """<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Case 3 — User Management</title>
  <style>
    :root {
      color-scheme: light dark;
      --bg: #f6f8fa;
      --card: #ffffff;
      --text: #1f2328;
      --muted: #656d76;
      --accent: #0969da;
      --border: #d0d7de;
    }
    @media (prefers-color-scheme: dark) {
      :root {
        --bg: #0d1117;
        --card: #161b22;
        --text: #e6edf3;
        --muted: #8b949e;
        --accent: #58a6ff;
        --border: #30363d;
      }
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      min-height: 100vh;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.6;
    }
    main {
      max-width: 640px;
      margin: 0 auto;
      padding: 3rem 1.5rem;
    }
    .card {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 2rem;
    }
    h1 {
      margin: 0 0 0.5rem;
      font-size: 1.75rem;
      font-weight: 600;
    }
    .subtitle {
      margin: 0 0 1.5rem;
      color: var(--muted);
      font-size: 0.95rem;
    }
    p { margin: 0 0 1rem; }
    ul {
      margin: 0 0 1.5rem;
      padding-left: 1.25rem;
      color: var(--muted);
    }
    li { margin-bottom: 0.25rem; }
    code {
      font-family: ui-monospace, Consolas, monospace;
      font-size: 0.9em;
      background: var(--bg);
      padding: 0.1em 0.35em;
      border-radius: 4px;
    }
    .actions {
      display: flex;
      gap: 0.75rem;
      flex-wrap: wrap;
    }
    a.button {
      display: inline-block;
      padding: 0.6rem 1.1rem;
      background: var(--accent);
      color: #fff;
      text-decoration: none;
      border-radius: 8px;
      font-weight: 500;
      font-size: 0.95rem;
    }
    a.button:hover { opacity: 0.9; }
    a.link {
      display: inline-block;
      padding: 0.6rem 1.1rem;
      color: var(--accent);
      text-decoration: none;
      border: 1px solid var(--border);
      border-radius: 8px;
      font-size: 0.95rem;
    }
    a.link:hover { background: var(--bg); }
  </style>
</head>
<body>
  <main>
    <div class="card">
      <h1>Case 3 — User Management</h1>
      <p class="subtitle">AI for Coding · учебный REST API</p>

      <p>
        Модульный проект на Flask и SQLite: управление пользователями,
        фоновая активация, демонстрация потокобезопасности и безопасной
        работы с базой данных.
      </p>

      <ul>
        <li><code>POST /users</code> — создание пользователя</li>
        <li><code>GET /users/{id}</code> — получение по ID</li>
        <li><code>POST /users/{id}/activate</code> — фоновая активация</li>
      </ul>

      <div class="actions">
        <a class="button" href="/docs">Открыть документацию API</a>
        <a class="link" href="/openapi.yaml">OpenAPI 3.1 (YAML)</a>
      </div>
    </div>
  </main>
</body>
</html>
"""


@home_bp.route("/", methods=["GET"])
def index():
    return Response(LANDING_HTML, mimetype="text/html; charset=utf-8")

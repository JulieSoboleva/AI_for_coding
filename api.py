"""Точка входа API (обратная совместимость). Предпочтительно: python main.py"""

from main import app

__all__ = ["app"]

if __name__ == "__main__":
    from database import init_db

    init_db()
    app.run(host="0.0.0.0", port=8080, debug=False)

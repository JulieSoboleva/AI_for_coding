from pathlib import Path

from flask import Blueprint, Response, send_file

docs_bp = Blueprint("docs", __name__)

OPENAPI_PATH = Path(__file__).resolve().parent.parent / "openapi.yaml"

SWAGGER_UI_HTML = """<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <title>API Documentation</title>
  <link rel="stylesheet" href="https://unpkg.com/swagger-ui-dist@5/swagger-ui.css">
</head>
<body>
  <div id="swagger-ui"></div>
  <script src="https://unpkg.com/swagger-ui-dist@5/swagger-ui-bundle.js"></script>
  <script>
    SwaggerUIBundle({
      url: "/openapi.yaml",
      dom_id: "#swagger-ui",
    });
  </script>
</body>
</html>
"""


@docs_bp.route("/openapi.yaml", methods=["GET"])
def openapi_spec():
    return send_file(OPENAPI_PATH, mimetype="application/yaml")


@docs_bp.route("/docs", methods=["GET"])
def swagger_ui():
    return Response(SWAGGER_UI_HTML, mimetype="text/html; charset=utf-8")

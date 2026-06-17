#!/usr/bin/env python3
"""Smoke-test всех HTTP-эндпоинтов проекта.

Использование:
  python check_endpoints.py
  python check_endpoints.py --base-url http://localhost:8080
  python check_endpoints.py --base-url http://your-server:8080
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.request
from typing import Any, Callable


Validator = Callable[[int, str, dict[str, Any] | None], None]


class CheckResult:
    def __init__(self, name: str, ok: bool, detail: str) -> None:
        self.name = name
        self.ok = ok
        self.detail = detail


def http_request(
    method: str,
    url: str,
    body: dict[str, Any] | None = None,
    timeout: float = 10.0,
) -> tuple[int, str, dict[str, Any] | None]:
    data = None
    headers = {"Accept": "application/json, text/html, application/yaml, */*"}
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"

    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read().decode("utf-8", errors="replace")
        parsed: dict[str, Any] | None = None
        if "application/json" in resp.headers.get("Content-Type", ""):
            parsed = json.loads(raw)
        return resp.status, raw, parsed


def check(
    name: str,
    method: str,
    path: str,
    base_url: str,
    expected_status: int,
    body: dict[str, Any] | None = None,
    validator: Validator | None = None,
) -> CheckResult:
    url = f"{base_url.rstrip('/')}{path}"
    try:
        status, raw, parsed = http_request(method, url, body=body)
    except urllib.error.HTTPError as exc:
        status = exc.code
        raw = exc.read().decode("utf-8", errors="replace")
        parsed = None
        if "application/json" in exc.headers.get("Content-Type", ""):
            try:
                parsed = json.loads(raw)
            except json.JSONDecodeError:
                pass
    except urllib.error.URLError as exc:
        return CheckResult(name, False, f"connection error: {exc.reason}")

    if status != expected_status:
        return CheckResult(name, False, f"expected {expected_status}, got {status}: {raw[:200]}")

    if validator is not None:
        try:
            validator(status, raw, parsed)
        except AssertionError as exc:
            return CheckResult(name, False, str(exc))

    return CheckResult(name, True, f"{status} OK")


def main() -> int:
    parser = argparse.ArgumentParser(description="Проверка всех эндпоинтов API")
    parser.add_argument(
        "--base-url",
        default="http://localhost:8080",
        help="Базовый URL сервера (по умолчанию: http://localhost:8080)",
    )
    args = parser.parse_args()
    base_url = args.base_url

    created_user_id: int | None = None
    results: list[CheckResult] = []

    def save_user_id(_status: int, _raw: str, parsed: dict[str, Any] | None) -> None:
        nonlocal created_user_id
        assert parsed is not None, "ожидался JSON"
        assert "id" in parsed, "в ответе нет поля id"
        created_user_id = int(parsed["id"])

    def validate_home(_status: int, raw: str, _parsed: dict[str, Any] | None) -> None:
        assert "User Management" in raw

    def validate_docs(_status: int, raw: str, _parsed: dict[str, Any] | None) -> None:
        assert "swagger-ui" in raw

    def validate_openapi(_status: int, raw: str, _parsed: dict[str, Any] | None) -> None:
        assert raw.startswith("openapi:")

    def validate_user(_status: int, _raw: str, parsed: dict[str, Any] | None) -> None:
        assert parsed is not None, "ожидался JSON"
        assert parsed.get("name", "").startswith("smoke_")
        assert "new" in parsed.get("tags", [])

    def validate_activate(_status: int, _raw: str, parsed: dict[str, Any] | None) -> None:
        assert parsed is not None, "ожидался JSON"
        assert parsed.get("status") == "processing"
        assert "active" in parsed

    def validate_slow(_status: int, _raw: str, parsed: dict[str, Any] | None) -> None:
        assert parsed == {"status": "processing"}

    def validate_wrong(_status: int, _raw: str, parsed: dict[str, Any] | None) -> None:
        assert parsed == {"error": "division by zero"}

    results.append(check("GET /", "GET", "/", base_url, 200, validator=validate_home))
    results.append(check("GET /docs", "GET", "/docs", base_url, 200, validator=validate_docs))
    results.append(
        check("GET /openapi.yaml", "GET", "/openapi.yaml", base_url, 200, validator=validate_openapi)
    )
    results.append(
        check(
            "POST /users",
            "POST",
            "/users",
            base_url,
            201,
            body={"name": f"smoke_{int(time.time())}", "tags": ["test"]},
            validator=save_user_id,
        )
    )

    if created_user_id is None:
        results.append(CheckResult("GET /users/{id}", False, "пропущен: нет user id"))
        results.append(CheckResult("POST /users/{id}/activate", False, "пропущен: нет user id"))
    else:
        results.append(
            check(
                "GET /users/{id}",
                "GET",
                f"/users/{created_user_id}",
                base_url,
                200,
                validator=validate_user,
            )
        )
        results.append(
            check(
                "POST /users/{id}/activate",
                "POST",
                f"/users/{created_user_id}/activate",
                base_url,
                202,
                validator=validate_activate,
            )
        )

    results.append(check("GET /slow", "GET", "/slow", base_url, 202, validator=validate_slow))
    results.append(check("GET /wrong", "GET", "/wrong", base_url, 500, validator=validate_wrong))

    passed = 0
    failed = 0
    print(f"Base URL: {base_url}\n")
    for item in results:
        mark = "PASS" if item.ok else "FAIL"
        print(f"[{mark}] {item.name} — {item.detail}")
        if item.ok:
            passed += 1
        else:
            failed += 1

    print(f"\nИтого: {passed} passed, {failed} failed")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())

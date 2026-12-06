from __future__ import annotations

from fastapi import FastAPI

import main


def test_full_fastapi_application_imports_and_composes_core_routes():
    application = main.application

    assert isinstance(application, FastAPI)
    paths = {route.path for route in application.routes}
    assert "/api/system/ping" in paths
    assert "/api/session/refresh" in paths
    assert any(path.startswith("/api/entities") for path in paths)
    assert any(path.startswith("/api/analyze") for path in paths)

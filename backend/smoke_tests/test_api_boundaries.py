from __future__ import annotations

from types import SimpleNamespace

import pytest
from fastapi import Depends, FastAPI
from httpx import ASGITransport, AsyncClient
from pydantic import BaseModel

from app.permissions.checker import get_current_user, require_role
from app.permissions.enums import PermissionRole
from app.routes.system.ping import router as ping_router
from app.routes.system.routes_info import router as routes_info_router


class ExampleInput(BaseModel):
    name: str
    quantity: int


def build_smoke_app() -> FastAPI:
    app = FastAPI()
    app.include_router(ping_router, prefix="/api/system")
    app.include_router(routes_info_router, prefix="/api/system")

    @app.post("/api/examples")
    async def create_example(body: ExampleInput):
        return {"name": body.name, "quantity": body.quantity}

    @app.get("/api/admin-only")
    async def admin_only(user=Depends(require_role(PermissionRole.ADMIN))):
        return {"role": user.role.value}

    return app


@pytest.fixture
async def client():
    app = build_smoke_app()
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://testserver",
    ) as test_client:
        yield app, test_client


@pytest.mark.anyio
async def test_ping_endpoint_reports_backend_alive(client):
    _, test_client = client
    response = await test_client.get("/api/system/ping")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "message": "Backend is alive"}


@pytest.mark.anyio
async def test_unknown_route_returns_framework_404(client):
    _, test_client = client
    response = await test_client.get("/api/does-not-exist")

    assert response.status_code == 404
    assert response.json()["detail"] == "Not Found"


@pytest.mark.anyio
async def test_representative_post_accepts_valid_json(client):
    _, test_client = client
    response = await test_client.post(
        "/api/examples",
        json={"name": "sample", "quantity": 2},
    )

    assert response.status_code == 200
    assert response.json() == {"name": "sample", "quantity": 2}


@pytest.mark.anyio
async def test_representative_post_rejects_invalid_json(client):
    _, test_client = client
    response = await test_client.post(
        "/api/examples",
        json={"name": "sample", "quantity": "not-an-integer"},
    )

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"][-1] == "quantity"


@pytest.mark.anyio
async def test_protected_route_rejects_missing_cookie(client):
    _, test_client = client
    response = await test_client.get("/api/admin-only")

    assert response.status_code == 401
    assert response.json()["detail"] == "Not authenticated"


@pytest.mark.anyio
async def test_role_dependency_allows_configured_role(client):
    app, test_client = client
    app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(
        role=PermissionRole.ADMIN
    )

    response = await test_client.get("/api/admin-only")

    assert response.status_code == 200
    assert response.json() == {"role": "ADMIN"}


@pytest.mark.anyio
async def test_role_dependency_forbids_other_role(client):
    app, test_client = client
    app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(
        role=PermissionRole.WORKER
    )

    response = await test_client.get("/api/admin-only")

    assert response.status_code == 403
    assert response.json()["detail"] == "Forbidden"


@pytest.mark.anyio
async def test_routes_info_describes_registered_response_model(client):
    _, test_client = client
    response = await test_client.get("/api/system/routes-info")

    assert response.status_code == 200
    ping = next(item for item in response.json() if item["path"].endswith("/ping"))
    assert ping["methods"] == ["GET"]
    assert ping["output_schema"] == "PingResponse"
    assert ping["output_schema_fields"] == {
        "status": "string",
        "message": "string",
    }

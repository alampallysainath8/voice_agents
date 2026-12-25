"""FastAPI route integration tests using httpx.AsyncClient."""

from __future__ import annotations

import httpx
import pytest

from backend.app.main import create_app


@pytest.mark.asyncio
async def test_health_agent_and_dashboard_routes(isolated_db: None) -> None:
    app = create_app()
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r_health = await client.get("/api/health")
        assert r_health.status_code == 200
        assert r_health.json()["database"] == "connected"

        r_ava = await client.get("/api/agents/ava")
        assert r_ava.status_code == 200
        assert r_ava.json()["name"] == "AVA"
        assert len(r_ava.json()["tools"]) == 11

        r_sum = await client.get("/api/dashboard/summary")
        assert r_sum.status_code == 200
        summary = r_sum.json()
        assert summary["total_products"] == 12
        assert summary["total_orders"] == 2
        assert summary["out_of_stock_products"] == 1

        r_sess = await client.post("/api/sessions", json={"customer_id": "CUST-1001"})
        assert r_sess.status_code == 201
        sid = r_sess.json()["session_id"]

        r_detail = await client.get(f"/api/sessions/{sid}")
        assert r_detail.status_code == 200
        assert r_detail.json()["status"] == "active"

        r_track = await client.get("/api/dashboard/orders/ORD-1002/track")
        assert r_track.status_code == 200
        assert r_track.json()["carrier"] == "FedEx"


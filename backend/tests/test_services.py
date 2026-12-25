"""Unit tests for NovaMart catalog, order, policy, and support services."""

from __future__ import annotations

import pytest

from backend.app.core.exceptions import InsufficientStockError, OrderStateError
from backend.app.db.session import get_db_context
from backend.app.services.catalog_service import CatalogService
from backend.app.services.order_service import OrderService
from backend.app.services.policy_service import PolicyService
from backend.app.services.support_service import SupportService


@pytest.mark.asyncio
async def test_catalog_search_recommend_and_compare(isolated_db: None) -> None:
    async with get_db_context() as session:
        svc = CatalogService(session)
        laptops = await svc.list_products(category="laptop")
        assert len(laptops) >= 2

        recs = await svc.recommend(category="headphones", max_price=250.0)
        assert len(recs) == 1
        assert recs[0]["sku"] == "NM-AUD-002"

        comp = await svc.compare(["NM-LAP-001", "NM-LAP-002"])
        assert len(comp["products"]) == 2
        assert "ram" in comp["spec_matrix"]

        inv = await svc.check_inventory("NM-ACC-002")
        assert inv["availability"] == "out_of_stock"


@pytest.mark.asyncio
async def test_order_lifecycle_and_stock_integrity(isolated_db: None) -> None:
    async with get_db_context() as session:
        cat = CatalogService(session)
        orders = OrderService(session)

        before = (await cat.get_by_sku("NM-LAP-003")).stock_qty
        order = await orders.create_order(
            customer_id="CUST-1001",
            shipping_address="100 Demo Way, Austin, TX",
            items=[{"sku": "NM-LAP-003", "quantity": 2}],
        )
        assert order.status == "confirmed"
        assert order.total_amount == 1398.00
        assert (await cat.get_by_sku("NM-LAP-003")).stock_qty == before - 2

        # Modify quantity from 2 -> 1
        modified = await orders.modify_order(
            order.order_id,
            shipping_address="200 Updated Rd, Austin, TX",
            items=[{"sku": "NM-LAP-003", "quantity": 1}],
        )
        assert modified.total_amount == 699.00
        assert (await cat.get_by_sku("NM-LAP-003")).stock_qty == before - 1

        # Cancel restores remaining stock
        cancelled = await orders.cancel_order(order.order_id)
        assert cancelled.status == "cancelled"
        assert (await cat.get_by_sku("NM-LAP-003")).stock_qty == before


@pytest.mark.asyncio
async def test_shipped_order_cannot_be_cancelled_and_out_of_stock_rejected(
    isolated_db: None,
) -> None:
    async with get_db_context() as session:
        orders = OrderService(session)
        with pytest.raises(OrderStateError):
            await orders.cancel_order("ORD-1002")

        with pytest.raises(InsufficientStockError):
            await orders.create_order(
                customer_id="CUST-1001",
                shipping_address="100 Demo Way",
                items=[{"sku": "NM-ACC-002", "quantity": 1}],
            )


@pytest.mark.asyncio
async def test_policies_and_support_ticket(isolated_db: None) -> None:
    async with get_db_context() as session:
        policies = await PolicyService(session).get_policy("return")
        assert len(policies) == 1
        assert policies[0].policy_key == "returns"

        ticket = await SupportService(session).create_ticket(
            customer_id="CUST-1002",
            order_id="ORD-1002",
            subject="Late delivery check",
            description="Customer requested courier update.",
            category="delivery",
            priority="high",
        )
        assert ticket.ticket_id.startswith("TKT-")
        assert ticket.status == "open"


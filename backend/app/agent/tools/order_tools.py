"""LangChain tools for placing, modifying, cancelling, and tracking NovaMart orders."""

from __future__ import annotations

import json
from typing import Any

from langchain_core.tools import tool

from backend.app.core.exceptions import NovaMartError
from backend.app.db.session import get_db_context
from backend.app.services.order_service import OrderService


@tool
async def create_order(
    customer_id: str,
    shipping_address: str,
    items: list[dict[str, Any]],
) -> str:
    """Place a new order. items must be a list like [{"sku": "NM-LAP-001", "quantity": 1}]."""
    try:
        async with get_db_context() as session:
            service = OrderService(session)
            order = await service.create_order(
                customer_id=customer_id,
                shipping_address=shipping_address,
                items=items,
            )
            return json.dumps(
                {
                    "order_id": order.order_id,
                    "status": order.status,
                    "total_amount": order.total_amount,
                    "shipping_address": order.shipping_address,
                    "estimated_delivery": (
                        order.estimated_delivery.strftime("%Y-%m-%d")
                        if order.estimated_delivery
                        else None
                    ),
                }
            )
    except NovaMartError as exc:
        return json.dumps({"error": str(exc)})


@tool
async def modify_order(
    order_id: str,
    shipping_address: str | None = None,
    items: list[dict[str, Any]] | None = None,
) -> str:
    """Modify an eligible pending/confirmed order's shipping address or item list."""
    try:
        async with get_db_context() as session:
            service = OrderService(session)
            order = await service.modify_order(
                order_id=order_id,
                shipping_address=shipping_address,
                items=items,
            )
            return json.dumps(
                {
                    "order_id": order.order_id,
                    "status": order.status,
                    "total_amount": order.total_amount,
                    "shipping_address": order.shipping_address,
                    "items": [
                        {"sku": i.sku, "quantity": i.quantity, "unit_price": i.unit_price}
                        for i in order.items
                    ],
                }
            )
    except NovaMartError as exc:
        return json.dumps({"error": str(exc)})


@tool
async def cancel_order(order_id: str) -> str:
    """Cancel an eligible pending/confirmed order and restore reserved inventory."""
    try:
        async with get_db_context() as session:
            service = OrderService(session)
            order = await service.cancel_order(order_id)
            return json.dumps(
                {
                    "order_id": order.order_id,
                    "status": order.status,
                    "message": f"Order {order.order_id} has been cancelled and stock restored.",
                }
            )
    except NovaMartError as exc:
        return json.dumps({"error": str(exc)})


@tool
async def track_order(order_id: str) -> str:
    """Track delivery status, carrier, tracking number, and estimated delivery date."""
    try:
        async with get_db_context() as session:
            service = OrderService(session)
            info = await service.track_order(order_id)
            return json.dumps(info)
    except NovaMartError as exc:
        return json.dumps({"error": str(exc)})


ORDER_TOOLS = [create_order, modify_order, cancel_order, track_order]


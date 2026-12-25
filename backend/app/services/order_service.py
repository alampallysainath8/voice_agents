"""Order management service with atomic inventory reservation/restoration."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.exceptions import (
    InsufficientStockError,
    NotFoundError,
    OrderStateError,
    ValidationError,
)
from backend.app.db.models import Customer, Order, OrderItem, Product

MODIFIABLE_STATUSES = {"pending", "confirmed"}


def _generate_order_id() -> str:
    return f"ORD-{uuid.uuid4().hex[:6].upper()}"


class OrderService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_orders(self, customer_id: str | None = None, limit: int = 50) -> list[Order]:
        stmt = select(Order).order_by(Order.created_at.desc()).limit(limit)
        if customer_id:
            stmt = stmt.where(Order.customer_id == customer_id.strip().upper())
        result = await self.session.scalars(stmt)
        return list(result.all())

    async def get_order(self, order_id: str) -> Order:
        order = await self.session.get(Order, order_id.strip().upper())
        if order is None:
            raise NotFoundError(f"Order '{order_id}' was not found.")
        return order

    async def create_order(
        self,
        customer_id: str,
        shipping_address: str,
        items: list[dict[str, Any]],
    ) -> Order:
        if not items:
            raise ValidationError("Order must contain at least one item.")

        cid = customer_id.strip().upper()
        customer = await self.session.get(Customer, cid)
        if customer is None:
            raise NotFoundError(f"Customer '{customer_id}' was not found.")

        order_items: list[OrderItem] = []
        total = 0.0

        for entry in items:
            sku = str(entry["sku"]).strip().upper()
            qty = int(entry["quantity"])
            if qty < 1:
                raise ValidationError(f"Quantity for SKU '{sku}' must be at least 1.")

            product = await self.session.get(Product, sku)
            if product is None or not product.is_active:
                raise NotFoundError(f"Product '{sku}' was not found.")
            if product.stock_qty < qty:
                raise InsufficientStockError(
                    f"Insufficient stock for {product.name} ({sku}). "
                    f"Requested {qty}, available {product.stock_qty}."
                )

            product.stock_qty -= qty
            total += round(product.price * qty, 2)
            order_items.append(OrderItem(sku=sku, quantity=qty, unit_price=product.price))

        now = datetime.now(UTC)
        order = Order(
            order_id=_generate_order_id(),
            customer_id=cid,
            status="confirmed",
            total_amount=round(total, 2),
            shipping_address=shipping_address.strip() or customer.address,
            estimated_delivery=now + timedelta(days=4),
            items=order_items,
        )
        self.session.add(order)
        await self.session.commit()
        await self.session.refresh(order)
        return order

    async def modify_order(
        self,
        order_id: str,
        shipping_address: str | None = None,
        items: list[dict[str, Any]] | None = None,
    ) -> Order:
        order = await self.get_order(order_id)
        if order.status not in MODIFIABLE_STATUSES:
            raise OrderStateError(
                f"Order {order.order_id} is currently '{order.status}' and cannot be modified. "
                "I can open a support ticket if you need assistance."
            )

        if shipping_address:
            order.shipping_address = shipping_address.strip()

        if items is not None:
            if not items:
                raise ValidationError("Modified order must contain at least one item.")

            # Restore old inventory first within the same transaction
            for existing_item in list(order.items):
                prod = await self.session.get(Product, existing_item.sku)
                if prod is not None:
                    prod.stock_qty += existing_item.quantity
            order.items.clear()
            await self.session.flush()

            new_total = 0.0
            for entry in items:
                sku = str(entry["sku"]).strip().upper()
                qty = int(entry["quantity"])
                if qty < 1:
                    raise ValidationError(f"Quantity for SKU '{sku}' must be at least 1.")

                prod = await self.session.get(Product, sku)
                if prod is None or not prod.is_active:
                    raise NotFoundError(f"Product '{sku}' was not found.")
                if prod.stock_qty < qty:
                    raise InsufficientStockError(
                        f"Insufficient stock for {prod.name} ({sku}). "
                        f"Requested {qty}, available {prod.stock_qty}."
                    )

                prod.stock_qty -= qty
                new_total += round(prod.price * qty, 2)
                order.items.append(OrderItem(sku=sku, quantity=qty, unit_price=prod.price))

            order.total_amount = round(new_total, 2)

        order.updated_at = datetime.now(UTC)
        await self.session.commit()
        await self.session.refresh(order)
        return order

    async def cancel_order(self, order_id: str) -> Order:
        order = await self.get_order(order_id)
        if order.status == "cancelled":
            raise OrderStateError(f"Order {order.order_id} is already cancelled.")
        if order.status not in MODIFIABLE_STATUSES:
            raise OrderStateError(
                f"Order {order.order_id} is already '{order.status}' and cannot be cancelled. "
                "Please use our 30-day return policy or create a support ticket."
            )

        for item in order.items:
            prod = await self.session.get(Product, item.sku)
            if prod is not None:
                prod.stock_qty += item.quantity

        order.status = "cancelled"
        order.updated_at = datetime.now(UTC)
        await self.session.commit()
        await self.session.refresh(order)
        return order

    async def track_order(self, order_id: str) -> dict[str, Any]:
        order = await self.get_order(order_id)
        return {
            "order_id": order.order_id,
            "status": order.status,
            "total_amount": order.total_amount,
            "shipping_address": order.shipping_address,
            "carrier": order.carrier or "Pending dispatch",
            "tracking_number": order.tracking_number or "Not assigned yet",
            "estimated_delivery": (
                order.estimated_delivery.strftime("%Y-%m-%d") if order.estimated_delivery else None
            ),
            "modifiable": order.status in MODIFIABLE_STATUSES,
            "items": [
                {"sku": i.sku, "quantity": i.quantity, "unit_price": i.unit_price}
                for i in order.items
            ],
        }

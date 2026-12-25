"""Dashboard and Swagger-friendly business REST endpoints for NovaMart."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.exceptions import NotFoundError, ValidationError
from backend.app.db.models import Order, Product, SupportTicket, VoiceSession
from backend.app.db.session import get_db
from backend.app.schemas.common import (
    CreateOrderIn,
    CreateTicketIn,
    DashboardSummaryOut,
    ModifyOrderIn,
    OrderOut,
    PolicyOut,
    ProductOut,
    SupportTicketOut,
)
from backend.app.services.catalog_service import CatalogService
from backend.app.services.order_service import OrderService
from backend.app.services.policy_service import PolicyService
from backend.app.services.support_service import SupportService

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard & Business API"])


@router.get("/summary", response_model=DashboardSummaryOut)
async def dashboard_summary(db: AsyncSession = Depends(get_db)) -> DashboardSummaryOut:
    """High-level NovaMart operational counts."""
    total_products = await db.scalar(select(func.count()).select_from(Product)) or 0
    low_stock = (
        await db.scalar(
            select(func.count()).select_from(Product).where(Product.stock_qty.between(1, 5))
        )
        or 0
    )
    out_of_stock = (
        await db.scalar(select(func.count()).select_from(Product).where(Product.stock_qty == 0))
        or 0
    )
    total_orders = await db.scalar(select(func.count()).select_from(Order)) or 0
    active_orders = (
        await db.scalar(
            select(func.count())
            .select_from(Order)
            .where(Order.status.notin_(["delivered", "cancelled"]))
        )
        or 0
    )
    open_tickets = (
        await db.scalar(
            select(func.count()).select_from(SupportTicket).where(SupportTicket.status == "open")
        )
        or 0
    )
    total_sessions = await db.scalar(select(func.count()).select_from(VoiceSession)) or 0
    active_sessions = (
        await db.scalar(
            select(func.count()).select_from(VoiceSession).where(VoiceSession.status == "active")
        )
        or 0
    )

    return DashboardSummaryOut(
        total_products=total_products,
        low_stock_products=low_stock,
        out_of_stock_products=out_of_stock,
        total_orders=total_orders,
        active_orders=active_orders,
        open_tickets=open_tickets,
        total_sessions=total_sessions,
        active_sessions=active_sessions,
    )


@router.get("/products", response_model=list[ProductOut])
async def list_products(
    query: str | None = None,
    category: str | None = None,
    max_price: float | None = None,
    in_stock_only: bool = False,
    db: AsyncSession = Depends(get_db),
) -> list[Product]:
    return await CatalogService(db).list_products(
        query=query,
        category=category,
        max_price=max_price,
        in_stock_only=in_stock_only,
        limit=50,
    )


@router.get("/products/compare")
async def compare_products(
    skus: str,
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Compare products by comma-separated SKUs or names (e.g., NM-LAP-001,NM-LAP-002)."""
    identifiers = [s.strip() for s in skus.split(",") if s.strip()]
    if len(identifiers) < 2:
        raise HTTPException(status_code=400, detail="Provide at least 2 comma-separated SKUs.")
    try:
        return await CatalogService(db).compare(identifiers)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/orders", response_model=list[OrderOut])
async def list_orders(
    customer_id: str | None = None,
    db: AsyncSession = Depends(get_db),
) -> list[Order]:
    return await OrderService(db).list_orders(customer_id=customer_id)


@router.post("/orders", response_model=OrderOut, status_code=201)
async def create_order(
    payload: CreateOrderIn,
    db: AsyncSession = Depends(get_db),
) -> Order:
    try:
        return await OrderService(db).create_order(
            customer_id=payload.customer_id,
            shipping_address=payload.shipping_address,
            items=[item.model_dump() for item in payload.items],
        )
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValidationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.patch("/orders/{order_id}", response_model=OrderOut)
async def modify_order(
    order_id: str,
    payload: ModifyOrderIn,
    db: AsyncSession = Depends(get_db),
) -> Order:
    try:
        return await OrderService(db).modify_order(
            order_id=order_id,
            shipping_address=payload.shipping_address,
            items=[i.model_dump() for i in payload.items] if payload.items is not None else None,
        )
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValidationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/orders/{order_id}/cancel", response_model=OrderOut)
async def cancel_order(
    order_id: str,
    db: AsyncSession = Depends(get_db),
) -> Order:
    try:
        return await OrderService(db).cancel_order(order_id)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValidationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/orders/{order_id}/track")
async def track_order(
    order_id: str,
    db: AsyncSession = Depends(get_db),
) -> dict:
    try:
        return await OrderService(db).track_order(order_id)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/tickets", response_model=list[SupportTicketOut])
async def list_tickets(
    customer_id: str | None = None,
    db: AsyncSession = Depends(get_db),
) -> list[SupportTicket]:
    return await SupportService(db).list_tickets(customer_id=customer_id)


@router.post("/tickets", response_model=SupportTicketOut, status_code=201)
async def create_ticket(
    payload: CreateTicketIn,
    db: AsyncSession = Depends(get_db),
) -> SupportTicket:
    try:
        return await SupportService(db).create_ticket(
            customer_id=payload.customer_id,
            subject=payload.subject,
            description=payload.description,
            order_id=payload.order_id,
            category=payload.category,
            priority=payload.priority,
        )
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/policies", response_model=list[PolicyOut])
async def list_policies(
    topic: str | None = None,
    db: AsyncSession = Depends(get_db),
) -> list:
    service = PolicyService(db)
    if topic:
        return await service.get_policy(topic)
    return await service.list_policies()


"""Pydantic schemas for NovaMart API requests and responses."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class ProductOut(BaseModel):
    sku: str
    name: str
    category: str
    brand: str
    price: float
    currency: str
    stock_qty: int
    warranty_months: int
    description: str
    specs_json: dict[str, Any]
    is_active: bool

    model_config = {"from_attributes": True}


class OrderItemIn(BaseModel):
    sku: str
    quantity: int = Field(ge=1)


class OrderItemOut(BaseModel):
    sku: str
    quantity: int
    unit_price: float

    model_config = {"from_attributes": True}


class CreateOrderIn(BaseModel):
    customer_id: str
    shipping_address: str
    items: list[OrderItemIn] = Field(min_length=1)


class ModifyOrderIn(BaseModel):
    shipping_address: str | None = None
    items: list[OrderItemIn] | None = None


class OrderOut(BaseModel):
    order_id: str
    customer_id: str
    status: str
    total_amount: float
    shipping_address: str
    carrier: str | None
    tracking_number: str | None
    estimated_delivery: datetime | None
    created_at: datetime
    updated_at: datetime
    items: list[OrderItemOut]

    model_config = {"from_attributes": True}


class CreateTicketIn(BaseModel):
    customer_id: str
    subject: str
    description: str
    order_id: str | None = None
    category: str = "general"
    priority: str = "normal"


class SupportTicketOut(BaseModel):
    ticket_id: str
    customer_id: str
    order_id: str | None
    category: str
    priority: str
    status: str
    subject: str
    description: str
    created_at: datetime

    model_config = {"from_attributes": True}


class PolicyOut(BaseModel):
    policy_key: str
    title: str
    content: str
    return_window_days: int

    model_config = {"from_attributes": True}


class CreateSessionIn(BaseModel):
    customer_id: str | None = None


class TranscriptEntryOut(BaseModel):
    id: int
    role: str
    content: str
    created_at: datetime

    model_config = {"from_attributes": True}


class ToolAuditLogOut(BaseModel):
    id: int
    tool_name: str
    arguments_json: dict[str, Any]
    result_json: dict[str, Any]
    latency_ms: float
    success: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class VoiceSessionOut(BaseModel):
    session_id: str
    customer_id: str | None
    status: str
    started_at: datetime
    ended_at: datetime | None
    metrics_json: dict[str, Any]

    model_config = {"from_attributes": True}


class VoiceSessionDetailOut(VoiceSessionOut):
    transcripts: list[TranscriptEntryOut] = Field(default_factory=list)
    tool_logs: list[ToolAuditLogOut] = Field(default_factory=list)


class ChatMessageIn(BaseModel):
    message: str = Field(min_length=1)
    customer_id: str | None = None


class ChatMessageOut(BaseModel):
    session_id: str
    reply: str
    tool_calls: list[dict[str, Any]] = Field(default_factory=list)


class DashboardSummaryOut(BaseModel):
    total_products: int
    low_stock_products: int
    out_of_stock_products: int
    total_orders: int
    active_orders: int
    open_tickets: int
    total_sessions: int
    active_sessions: int


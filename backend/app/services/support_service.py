"""Customer support ticket & session audit service."""

from __future__ import annotations

import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.exceptions import NotFoundError
from backend.app.db.models import Customer, Order, SupportTicket, ToolAuditLog, TranscriptEntry


class SupportService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_tickets(
        self, customer_id: str | None = None, limit: int = 50
    ) -> list[SupportTicket]:
        stmt = select(SupportTicket).order_by(SupportTicket.created_at.desc()).limit(limit)
        if customer_id:
            stmt = stmt.where(SupportTicket.customer_id == customer_id.strip().upper())
        result = await self.session.scalars(stmt)
        return list(result.all())

    async def create_ticket(
        self,
        customer_id: str,
        subject: str,
        description: str,
        order_id: str | None = None,
        category: str = "general",
        priority: str = "normal",
    ) -> SupportTicket:
        cid = customer_id.strip().upper()
        customer = await self.session.get(Customer, cid)
        if customer is None:
            raise NotFoundError(f"Customer '{customer_id}' was not found.")

        oid: str | None = None
        if order_id:
            clean_oid = order_id.strip().upper()
            order = await self.session.get(Order, clean_oid)
            if order is None:
                raise NotFoundError(f"Order '{order_id}' was not found.")
            oid = clean_oid

        ticket = SupportTicket(
            ticket_id=f"TKT-{uuid.uuid4().hex[:6].upper()}",
            customer_id=cid,
            order_id=oid,
            category=category.strip().lower() or "general",
            priority=priority.strip().lower() or "normal",
            status="open",
            subject=subject.strip(),
            description=description.strip(),
        )
        self.session.add(ticket)
        await self.session.commit()
        await self.session.refresh(ticket)
        return ticket

    async def log_transcript(self, session_id: str, role: str, content: str) -> None:
        if not content.strip():
            return
        self.session.add(TranscriptEntry(session_id=session_id, role=role, content=content.strip()))
        await self.session.commit()

    async def log_tool_call(
        self,
        session_id: str,
        tool_name: str,
        arguments: dict[str, Any],
        result: dict[str, Any],
        latency_ms: float,
        success: bool,
    ) -> None:
        self.session.add(
            ToolAuditLog(
                session_id=session_id,
                tool_name=tool_name,
                arguments_json=arguments,
                result_json=result,
                latency_ms=round(latency_ms, 2),
                success=success,
            )
        )
        await self.session.commit()

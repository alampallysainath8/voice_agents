"""LangChain tools for return/warranty policies and customer support tickets."""

from __future__ import annotations

import json

from langchain_core.tools import tool

from backend.app.core.exceptions import NovaMartError
from backend.app.db.session import get_db_context
from backend.app.services.policy_service import PolicyService
from backend.app.services.support_service import SupportService


@tool
async def get_policy_info(topic: str) -> str:
    """Look up NovaMart policy details for returns, refunds, warranty, or shipping."""
    async with get_db_context() as session:
        service = PolicyService(session)
        policies = await service.get_policy(topic)
        return json.dumps(
            {
                "policies": [
                    {
                        "key": p.policy_key,
                        "title": p.title,
                        "return_window_days": p.return_window_days,
                        "content": p.content,
                    }
                    for p in policies
                ]
            }
        )


@tool
async def create_support_ticket(
    customer_id: str,
    subject: str,
    description: str,
    order_id: str | None = None,
    category: str = "general",
    priority: str = "normal",
) -> str:
    """Create a customer support ticket optionally linked to an order."""
    try:
        async with get_db_context() as session:
            service = SupportService(session)
            ticket = await service.create_ticket(
                customer_id=customer_id,
                subject=subject,
                description=description,
                order_id=order_id,
                category=category,
                priority=priority,
            )
            return json.dumps(
                {
                    "ticket_id": ticket.ticket_id,
                    "status": ticket.status,
                    "priority": ticket.priority,
                    "order_id": ticket.order_id,
                    "subject": ticket.subject,
                }
            )
    except NovaMartError as exc:
        return json.dumps({"error": str(exc)})


SUPPORT_TOOLS = [get_policy_info, create_support_ticket]


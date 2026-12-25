"""Return, warranty, and shipping policy lookup service."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.db.models import Policy


class PolicyService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_policies(self) -> list[Policy]:
        result = await self.session.scalars(select(Policy).order_by(Policy.policy_key.asc()))
        return list(result.all())

    async def get_policy(self, topic: str) -> list[Policy]:
        key = topic.strip().lower()
        aliases = {
            "return": "returns",
            "refund": "returns",
            "refunds": "returns",
            "exchange": "returns",
            "guarantee": "warranty",
            "delivery": "shipping",
            "cancel": "shipping",
            "modification": "shipping",
        }
        mapped = aliases.get(key, key)
        exact = await self.session.get(Policy, mapped)
        if exact is not None:
            return [exact]

        # Return matching or all policies so the agent always has accurate terms
        all_policies = await self.list_policies()
        matched = [p for p in all_policies if key in p.title.lower() or key in p.content.lower()]
        return matched or all_policies


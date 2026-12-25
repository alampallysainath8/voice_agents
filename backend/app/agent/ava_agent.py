"""Single LangChain agent (AVA) backed by ChatOpenAI with streaming and tool calling."""

from __future__ import annotations

import json
import time
from collections.abc import AsyncIterator, Callable
from typing import Any

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_core.tools import BaseTool
from langchain_openai import ChatOpenAI
from loguru import logger

from backend.app.agent.memory import SessionMemoryStore, get_memory_store
from backend.app.agent.prompts import AVA_SYSTEM_PROMPT
from backend.app.agent.tools import ALL_AVA_TOOLS
from backend.app.core.config import Settings, get_settings
from backend.app.core.exceptions import ProviderConfigError
from backend.app.db.session import get_db_context
from backend.app.services.support_service import SupportService


class AVAAgent:
    """Conversational customer service executive powered by LangChain + OpenAI."""

    def __init__(
        self,
        settings: Settings | None = None,
        llm: BaseChatModel | None = None,
        tools: list[BaseTool] | None = None,
        memory: SessionMemoryStore | None = None,
    ) -> None:
        self.settings = settings or get_settings()
        self.tools = tools if tools is not None else ALL_AVA_TOOLS
        self.tool_map: dict[str, BaseTool] = {t.name: t for t in self.tools}
        self.memory = memory or get_memory_store(self.settings.agent.memory_window_messages)
        self._llm = llm
        self._llm_with_tools: Any = None

    def _get_llm_with_tools(self) -> Any:
        if self._llm_with_tools is not None:
            return self._llm_with_tools

        if self._llm is None:
            if not self.settings.provider_status()["openai_llm"]:
                raise ProviderConfigError(
                    "OPENAI_API_KEY is not configured. Set it in .env to run AVA."
                )
            self._llm = ChatOpenAI(
                api_key=self.settings.openai_api_key,
                model=self.settings.llm.model,
                temperature=self.settings.llm.temperature,
                streaming=self.settings.llm.streaming,
                max_tokens=self.settings.llm.max_tokens,
            )

        self._llm_with_tools = self._llm.bind_tools(self.tools)
        return self._llm_with_tools

    def describe(self) -> dict[str, Any]:
        """Metadata summary for API inspection."""
        return {
            "name": self.settings.app.agent_name,
            "retailer": self.settings.app.retailer,
            "model": self.settings.llm.model,
            "provider": self.settings.llm.provider,
            "streaming": self.settings.llm.streaming,
            "tools": [
                {"name": t.name, "description": t.description}
                for t in self.tools
            ],
        }

    async def _persist_tool_log(
        self,
        session_id: str,
        tool_name: str,
        args: dict[str, Any],
        result_str: str,
        latency_ms: float,
        success: bool,
    ) -> None:
        if not self.settings.observability.capture_tool_calls:
            return
        try:
            parsed: dict[str, Any] = json.loads(result_str)
        except Exception:
            parsed = {"raw": result_str}
        try:
            async with get_db_context() as db:
                await SupportService(db).log_tool_call(
                    session_id=session_id,
                    tool_name=tool_name,
                    arguments=args,
                    result=parsed,
                    latency_ms=latency_ms,
                    success=success,
                )
        except Exception as exc:
            logger.bind(session_id=session_id).warning(f"Failed to persist tool audit log: {exc}")

    async def _execute_tool(
        self,
        session_id: str,
        name: str,
        args: dict[str, Any],
        on_tool_event: Callable[[dict[str, Any]], Any] | None = None,
    ) -> tuple[str, dict[str, Any]]:
        tool_fn = self.tool_map.get(name)
        start = time.perf_counter()
        if tool_fn is None:
            result_str = json.dumps({"error": f"Unknown tool '{name}'."})
            success = False
        else:
            try:
                output = await tool_fn.ainvoke(args)
                result_str = output if isinstance(output, str) else json.dumps(output)
                success = '"error"' not in result_str
            except Exception as exc:
                logger.bind(session_id=session_id).error(f"Tool '{name}' failed: {exc}")
                result_str = json.dumps({"error": str(exc)})
                success = False

        latency_ms = round((time.perf_counter() - start) * 1000, 2)
        await self._persist_tool_log(session_id, name, args, result_str, latency_ms, success)

        event = {
            "tool_name": name,
            "arguments": args,
            "success": success,
            "latency_ms": latency_ms,
        }
        if on_tool_event is not None:
            maybe_coro = on_tool_event(event)
            if hasattr(maybe_coro, "__await__"):
                await maybe_coro

        return result_str, event

    async def stream_turn(
        self,
        session_id: str,
        user_text: str,
        on_tool_event: Callable[[dict[str, Any]], Any] | None = None,
    ) -> AsyncIterator[str]:
        """Run one conversational turn with tool calling and yield text chunks."""
        llm = self._get_llm_with_tools()
        history = self.memory.get_history(session_id)
        messages: list[BaseMessage] = [
            SystemMessage(content=AVA_SYSTEM_PROMPT),
            *history,
            HumanMessage(content=user_text),
        ]

        max_iters = self.settings.agent.max_tool_iterations
        final_parts: list[str] = []

        for _ in range(max_iters):
            accumulated = None
            async for chunk in llm.astream(messages):
                if accumulated is None:
                    accumulated = chunk
                else:
                    accumulated = accumulated + chunk

                if chunk.content and not getattr(accumulated, "tool_calls", None):
                    token = chunk.content if isinstance(chunk.content, str) else str(chunk.content)
                    final_parts.append(token)
                    yield token

            if accumulated is None:
                break

            messages.append(accumulated)
            tool_calls = getattr(accumulated, "tool_calls", None) or []
            if not tool_calls:
                break

            # Execute requested business tools and loop back for the grounded reply
            for call in tool_calls:
                name = call["name"]
                args = call.get("args") or {}
                call_id = call.get("id") or name
                result_str, _ = await self._execute_tool(
                    session_id=session_id,
                    name=name,
                    args=args,
                    on_tool_event=on_tool_event,
                )
                messages.append(ToolMessage(content=result_str, tool_call_id=call_id, name=name))

        reply_text = "".join(final_parts).strip()
        self.memory.append_user(session_id, user_text)
        if reply_text:
            self.memory.append_assistant(session_id, reply_text)

    async def run_turn(
        self,
        session_id: str,
        user_text: str,
    ) -> tuple[str, list[dict[str, Any]]]:
        """Non-streaming convenience wrapper used by Swagger / REST chat endpoint."""
        tool_events: list[dict[str, Any]] = []
        chunks: list[str] = []

        async for token in self.stream_turn(
            session_id=session_id,
            user_text=user_text,
            on_tool_event=tool_events.append,
        ):
            chunks.append(token)

        return "".join(chunks).strip(), tool_events


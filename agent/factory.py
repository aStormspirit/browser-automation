"""Сборка LLM и LangChain-агента для работы с MCP-инструментами браузера."""

from __future__ import annotations

import os
from typing import Any

from langchain.agents import create_agent
from langchain_openai import ChatOpenAI

# from middleware import (
#     OpenAiToolImageSanitizerMiddleware,
#     PlaywrightRefErrorMiddleware,
#     ToolContextBudgetMiddleware,
# )

# from .prompts import BROWSER_AGENT_SYSTEM_PROMPT
# from .tools_messenger import messenger_html_tools


def build_default_chat_model() -> ChatOpenAI:
    return ChatOpenAI(
        model="gpt-4o-mini",
        api_key=os.getenv("API_KEY_OPEN_ROUTER"),
        base_url="https://openrouter.ai/api/v1",
        temperature=0.3,
    )


def create_browser_mcp_agent(model: Any, tools: list) -> Any:

    middleware = []
    return create_agent(
        model,
        tools,
        middleware=middleware,
        # system_prompt=BROWSER_AGENT_SYSTEM_PROMPT,
    )


async def invoke_browser_agent(
    agent: Any,
    user_task: str,
    *,
    callbacks: list | None = None,
) -> dict:
    cfg: dict = {}
    if callbacks:
        cfg["callbacks"] = callbacks
    # Ограничение шагов графа (защита от бесконечного цикла инструментов).
    _rl = os.getenv("AGENT_RECURSION_LIMIT", "").strip()
    if _rl.isdigit():
        cfg["recursion_limit"] = int(_rl)
    return await agent.ainvoke(
        {"messages": [{"role": "user", "content": user_task}]},
        config=cfg,
    )

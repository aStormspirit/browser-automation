"""MCP: клиент Playwright + sequential-thinking и загрузка инструментов."""

from __future__ import annotations

from contextlib import AsyncExitStack

from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_mcp_adapters.tools import load_mcp_tools


def create_mcp_client(cdp_url: str) -> MultiServerMCPClient:
    # Не используем get_tools(): для stdio он поднимает НОВЫЙ subprocess
    # на каждый вызов инструмента → Playwright теряет вкладку («No open pages available»).
    return MultiServerMCPClient(
        {
            "playwright": {
                "command": "npx",
                "args": [
                    "@playwright/mcp@latest",
                    "--cdp-endpoint",
                    cdp_url,
                    "--output-mode",
                    "stdout",
                ],
                "transport": "stdio",
            },
            "sequential-thinking": {
                "command": "npx",
                "args": [
                    "-y",
                    "@modelcontextprotocol/server-sequential-thinking",
                ],
                "transport": "stdio",
            },
        }
    )


async def load_mcp_tools_for_sessions(
    client: MultiServerMCPClient,
    stack: AsyncExitStack,
) -> list:
    """Долгоживущие stdio-сессии на каждый сервер — иначе CDP-стейт сбрасывается."""
    pw_session = await stack.enter_async_context(client.session("playwright"))
    st_session = await stack.enter_async_context(client.session("sequential-thinking"))
    pw_tools = await load_mcp_tools(
        pw_session,
        callbacks=client.callbacks,
        tool_interceptors=client.tool_interceptors,
        server_name="playwright",
        tool_name_prefix=client.tool_name_prefix,
    )
    st_tools = await load_mcp_tools(
        st_session,
        callbacks=client.callbacks,
        tool_interceptors=client.tool_interceptors,
        server_name="sequential-thinking",
        tool_name_prefix=client.tool_name_prefix,
    )
    return pw_tools + st_tools

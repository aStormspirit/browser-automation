import asyncio
from browser.chrome import start_visible_chrome, wait_for_cdp
from agent.mcpsetup import create_mcp_client, load_mcp_tools_for_sessions
from agent.factory import (
    build_default_chat_model,
    create_browser_mcp_agent,
    invoke_browser_agent,
)
from dotenv import load_dotenv
from contextlib import AsyncExitStack

from agent.tasks import DEFAULT_USER_TASK
from browser.paths import DEFAULT_CHROME_USER_DATA_DIR

load_dotenv()

import traceback

async def main():
    debug_port = 9222
    cdp_timeout = 60
    try:
        chrome_proc = start_visible_chrome(
            debug_port=debug_port,
            user_data_dir=str(DEFAULT_CHROME_USER_DATA_DIR),
            # profile_directory=profile_sub,
            # stderr=chrome_stderr_f,
        )
        await wait_for_cdp(
            debug_port=debug_port,
            timeout_sec=cdp_timeout,
            chrome_proc=chrome_proc,
            # stderr_log_path=CHROME_STDERR_LOG,
        )

        cdp_url = f"http://127.0.0.1:{debug_port}"
        client = create_mcp_client(cdp_url)
    except Exception as e:
        print(f"{e}")

    try:
        async with AsyncExitStack() as stack:
            tools = await load_mcp_tools_for_sessions(client, stack)
            print(f"Загружено инструментов: {len(tools)}")

            tool_names = [tool.name for tool in tools]
            print(f"Доступные инструменты: {tool_names[:10]}...")

            model = build_default_chat_model()
            agent = create_browser_mcp_agent(model, tools)

            result = await invoke_browser_agent(
                agent,
                DEFAULT_USER_TASK,
                callbacks=[],
            )

            print("\n=== Ответ агента ===")
            print(result["messages"][-1].content)
    except Exception as e:
        traceback.print_exception(e)
        if isinstance(e, BaseExceptionGroup):
            for i, sub in enumerate(e.exceptions):
                print(f"--- sub {i} ---")
                traceback.print_exception(sub)
    finally:
        if chrome_proc is not None and chrome_proc.poll() is None:
            chrome_proc.terminate()

if __name__ == "__main__":
    asyncio.run(main())

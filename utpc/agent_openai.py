import asyncio
import json
import os
from openai import AsyncOpenAI
from utcp.utcp_client import UtcpClient


def utcp_to_openai_tool(utcp_tool) -> tuple[dict, str]:
    """Convert a UTCP Tool into an OpenAI tool definition."""
    safe_name = utcp_tool.name.replace(".", "__")
    inputs = (
        utcp_tool.inputs.model_dump(exclude_none=True)
        if hasattr(utcp_tool.inputs, "model_dump")
        else dict(utcp_tool.inputs)
    )
    tool_def = {
        "type": "function",
        "function": {
            "name": safe_name,
            "description": utcp_tool.description,
            "parameters": inputs,
        },
    }
    return tool_def, utcp_tool.name


async def ask_agent(question: str):
    # 1. Connect UTCP client
    utcp_client = await UtcpClient.create(
        config={
            "manual_call_templates": [
                {
                    "name": "store_api",
                    "call_template_type": "http",
                    "url": "http://localhost:8000/utcp",
                    "http_method": "GET",
                }
            ]
        }
    )

    # 2. Discover tools and convert them for OpenAI
    utcp_tools = await utcp_client.config.tool_repository.get_tools()
    openai_tools = []
    name_map = {}
    for t in utcp_tools:
        tool_def, original_name = utcp_to_openai_tool(t)
        openai_tools.append(tool_def)
        name_map[tool_def["function"]["name"]] = original_name

    llm = AsyncOpenAI(api_key=os.environ["OPENAI_API_KEY"])
    messages = [{"role": "user", "content": question}]

    # 3. Tool-calling loop
    while True:
        resp = await llm.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            tools=openai_tools,
        )
        msg = resp.choices[0].message
        messages.append(msg)

        if not msg.tool_calls:
            print("Answer:", msg.content)
            break

        for tc in msg.tool_calls:
            utcp_name = name_map[tc.function.name]
            args = json.loads(tc.function.arguments)
            print(f"[UTCP] Calling {utcp_name} with {args}")
            result = await utcp_client.call_tool(utcp_name, args)

            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": json.dumps(result),
                }
            )

    await utcp_client.close()


if __name__ == "__main__":
    asyncio.run(ask_agent("Check the price and availability of P101."))


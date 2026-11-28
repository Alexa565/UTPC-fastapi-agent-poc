import asyncio
import os
from google import genai
from google.genai import types
from utcp.utcp_client import UtcpClient


def utcp_to_gemini_tool(utcp_tool) -> tuple[types.FunctionDeclaration, str]:
    """Convert a UTCP Tool into a Gemini FunctionDeclaration."""
    safe_name = utcp_tool.name.replace(".", "__")
    inputs = (
        utcp_tool.inputs.model_dump(exclude_none=True)
        if hasattr(utcp_tool.inputs, "model_dump")
        else dict(utcp_tool.inputs)
    )
    decl = types.FunctionDeclaration(
        name=safe_name,
        description=utcp_tool.description,
        parameters=inputs,
    )
    return decl, utcp_tool.name


async def ask_agent():
    # 1. Connect UTCP client to your FastAPI server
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

    # 2. Discover tools and convert them for Gemini
    utcp_tools = await utcp_client.config.tool_repository.get_tools()
    declarations = []
    name_map = {}
    for t in utcp_tools:
        decl, original_name = utcp_to_gemini_tool(t)
        declarations.append(decl)
        name_map[decl.name] = original_name

    gemini = genai.Client(
        api_key=os.environ["GEMINI_API_KEY"],
        http_options=types.HttpOptions(api_version="v1beta"),
    )
    config = types.GenerateContentConfig(
        tools=[types.Tool(function_declarations=declarations)]
    )

    try:
        print("\nReady! Ask a question about any product (type 'exit' to quit).\n")
        while True:
            question = input("You: ").strip()
            if not question or question.lower() in {"exit", "quit"}:
                break

            # 3. Ask Gemini
            contents = [question]
            response = gemini.models.generate_content(
                model="gemini-2.5-flash",
                contents=contents,
                config=config,
            )

            # 4. Handle tool calls if Gemini chose a UTCP tool
            while response.function_calls:
                contents.append(response.candidates[0].content)
                tool_parts = []

                for call in response.function_calls:
                    utcp_name = name_map[call.name]
                    print(f"[UTCP] Calling {utcp_name} with {call.args}")
                    try:
                        result = await utcp_client.call_tool(utcp_name, dict(call.args))
                        payload = {"result": result}
                    except Exception as exc:
                        payload = {"error": str(exc)}

                    tool_parts.append(
                        types.Part.from_function_response(
                            name=call.name,
                            response=payload,
                        )
                    )

                contents.append(types.Content(role="user", parts=tool_parts))
                response = gemini.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=contents,
                    config=config,
                )

            print("Answer:", response.text, "\n")
    finally:
        await utcp_client.close()


if __name__ == "__main__":
    asyncio.run(ask_agent())


import asyncio
from utcp.utcp_client import UtcpClient


async def main():
    # 1. Initialize client with the discovery URL
    client = await UtcpClient.create(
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

    # 2. List discovered tools
    tools = await client.config.tool_repository.get_tools()
    print("Discovered tools:", [t.name for t in tools])

    # 3. Call the tool directly (UTCP substitutes {product_id} into the URL)
    result = await client.call_tool(
        "store_api.get_product",
        {"product_id": "P101"},
    )
    print("Direct API Result:", result)

    await client.close()


if __name__ == "__main__":
    asyncio.run(main())


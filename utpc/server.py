from fastapi import FastAPI, HTTPException

app = FastAPI()

PRODUCTS = {
    "P101": {"name": "Wireless Earbuds", "price": 1499, "in_stock": True},
    "P102": {"name": "Mechanical Keyboard", "price": 3299, "in_stock": False},
}


# 1. UTCP Discovery Endpoint (The JSON Manual)
@app.get("/utcp")
def get_utcp_manual():
    return {
        "utcp_version": "1.0.0",
        "manual_version": "1.0.0",
        "tools": [
            {
                "name": "get_product",
                "description": "Fetch product name, price, and stock status by product ID.",
                "inputs": {
                    "type": "object",
                    "properties": {
                        "product_id": {
                            "type": "string",
                            "description": "Product ID such as P101 or P102",
                        }
                    },
                    "required": ["product_id"],
                },
                "outputs": {
                    "type": "object",
                    "properties": {
                        "name": {"type": "string"},
                        "price": {"type": "number"},
                        "in_stock": {"type": "boolean"},
                    },
                },
                "tool_call_template": {
                    "call_template_type": "http",
                    "url": "http://localhost:8000/products/{product_id}",
                    "http_method": "GET",
                },
            }
        ],
    }


# 2. Your Normal REST Endpoint (Called directly by the UTCP client)
@app.get("/products/{product_id}")
def get_product(product_id: str):
    product = PRODUCTS.get(product_id.upper())
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


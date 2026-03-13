# backend/app/services/tools.py

from typing import Dict, Any
import re

# Mock database
MOCK_ORDERS = {
    "123": {
        "order_number": "123",
        "status": "Shipped",
        "tracking_number": "1Z999AA10123456784",
        "carrier": "UPS",
        "estimated_delivery": "2024-03-15",
        "items": ["Wireless Headphones", "USB-C Cable"],
        "total": 89.99
    },
    "456": {
        "order_number": "456",
        "status": "Processing",
        "tracking_number": None,
        "carrier": None,
        "estimated_delivery": "2024-03-18",
        "items": ["Ergonomic Chair", "Desk Lamp"],
        "total": 349.99
    },
    "789": {
        "order_number": "789",
        "status": "Delivered",
        "tracking_number": "9400111899562912345678",
        "carrier": "USPS",
        "estimated_delivery": "2024-03-10",
        "items": ["Coffee Maker"],
        "total": 129.50,
        "delivered_date": "2024-03-10"
    }
}

async def get_order_status_tool(order_number: str) -> Dict[str, Any]:
    """
    Retrieve order status from mock database
    """
    # Clean order number (remove #, spaces, etc.)
    clean_number = re.sub(r'[#\s]', '', order_number)
    
    order = MOCK_ORDERS.get(clean_number)
    
    if not order:
        return {
            "found": False,
            "message": f"Order #{order_number} not found. Please check the order number and try again."
        }
    
    return {
        "found": True,
        "order": order
    }

async def execute_tool(tool_name: str, arguments: Dict[str, Any]) -> Any:
    """Execute a tool by name"""
    if tool_name == "get_order_status":
        return await get_order_status_tool(arguments.get("order_number"))
    raise ValueError(f"Unknown tool: {tool_name}")

from langchain_core.tools import tool

@tool
def get_order(order_id: str) -> str:
    """Retrieve the current status and details of an order by its ID."""
    fake_data = {
        "1": {
            "product": "Toyota car",
            "status": "Shipped",
            "estimated_delivery": "July 18, 2026",
        },
        "2": {
            "product": "LG television",
            "status": "Processing",
            "estimated_delivery": "July 22, 2026",
        },
    }

    order = fake_data.get(order_id)

    if order is None:
        return f"No data available for order {order_id}"

    return (
        f"Product: {order['product']}; "
        f"status: {order['status']}; "
        f"estimated delivery: {order['estimated_delivery']}."
    )

tools = [get_order]
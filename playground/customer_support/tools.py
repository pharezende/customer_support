import os

import psycopg
from langchain_core.tools import tool


@tool
def get_order(order_id: str) -> str:
    """Retrieve order information by order ID."""

    connection_string = os.getenv(
        "DATABASE_URL",
        "postgresql://support:support123@localhost:5432/customer_support",
    )

    with psycopg.connect(connection_string) as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT product, brand, status
                FROM orders
                WHERE id = %s
                """,
                (order_id,),
            )

            order = cursor.fetchone()

    if order is None:
        return f"No data available for order {order_id}"

    product, brand, status = order

    return (
        f"Order {order_id}: product={product}, "
        f"brand={brand}, status={status}."
    )

tools = [get_order]
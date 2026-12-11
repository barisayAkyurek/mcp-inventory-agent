from mcp.server.fastmcp import FastMCP

from server.tools.product_tools import (
    search_products,
    find_alternatives
)
from server.tools.stock_tools import (
    check_stock,
    get_critical_stock
)
from server.tools.supplier_tools import get_supplier_offers
from server.tools.order_tools import (
    validate_order_plan,
    create_order,
    get_order_status
)

mcp = FastMCP("Inventory Management Agent")

mcp.tool()(search_products)
mcp.tool()(find_alternatives)
mcp.tool()(check_stock)
mcp.tool()(get_critical_stock)
mcp.tool()(get_supplier_offers)
mcp.tool()(validate_order_plan)
mcp.tool()(create_order)
mcp.tool()(get_order_status)


if __name__ == "__main__":
    mcp.run(transport="stdio")
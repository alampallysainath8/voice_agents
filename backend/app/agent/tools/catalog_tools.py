"""LangChain tools for NovaMart product catalog, comparison, pricing, and inventory."""

from __future__ import annotations

import json

from langchain_core.tools import tool

from backend.app.core.exceptions import NovaMartError
from backend.app.db.session import get_db_context
from backend.app.services.catalog_service import CatalogService


@tool
async def search_products(
    query: str | None = None,
    category: str | None = None,
    max_price: float | None = None,
    in_stock_only: bool = False,
) -> str:
    """Search NovaMart electronics catalog by keyword, category, max price, or stock status."""
    async with get_db_context() as session:
        service = CatalogService(session)
        products = await service.list_products(
            query=query,
            category=category,
            max_price=max_price,
            in_stock_only=in_stock_only,
            limit=8,
        )
        payload = [
            {
                "sku": p.sku,
                "name": p.name,
                "category": p.category,
                "brand": p.brand,
                "price": p.price,
                "stock_qty": p.stock_qty,
                "warranty_months": p.warranty_months,
                "description": p.description,
            }
            for p in products
        ]
        return json.dumps({"count": len(payload), "products": payload})


@tool
async def recommend_products(
    category: str | None = None,
    max_price: float | None = None,
    use_case: str | None = None,
) -> str:
    """Recommend up to 3 in-stock electronics products matching customer needs and budget."""
    async with get_db_context() as session:
        service = CatalogService(session)
        recs = await service.recommend(
            category=category, max_price=max_price, use_case=use_case, limit=3
        )
        return json.dumps({"recommendations": recs})


@tool
async def compare_products(product_identifiers: list[str]) -> str:
    """Compare specifications, pricing, and stock for 2 or more products by SKU or name."""
    if len(product_identifiers) < 2:
        return json.dumps({"error": "Provide at least two product names or SKUs to compare."})
    try:
        async with get_db_context() as session:
            service = CatalogService(session)
            result = await service.compare(product_identifiers)
            return json.dumps(result)
    except NovaMartError as exc:
        return json.dumps({"error": str(exc)})


@tool
async def check_inventory(product_identifier: str) -> str:
    """Check real-time stock quantity and actual price for a product by SKU or name."""
    try:
        async with get_db_context() as session:
            service = CatalogService(session)
            result = await service.check_inventory(product_identifier)
            return json.dumps(result)
    except NovaMartError as exc:
        return json.dumps({"error": str(exc)})


@tool
async def get_product_price(product_identifier: str) -> str:
    """Get the current catalog price, currency, and warranty months for a product."""
    try:
        async with get_db_context() as session:
            service = CatalogService(session)
            product = await service.get_by_identifier(product_identifier)
            return json.dumps(
                {
                    "sku": product.sku,
                    "name": product.name,
                    "price": product.price,
                    "currency": product.currency,
                    "warranty_months": product.warranty_months,
                    "in_stock": product.stock_qty > 0,
                }
            )
    except NovaMartError as exc:
        return json.dumps({"error": str(exc)})


CATALOG_TOOLS = [
    search_products,
    recommend_products,
    compare_products,
    check_inventory,
    get_product_price,
]


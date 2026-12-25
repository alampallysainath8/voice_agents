"""Catalog, recommendation, comparison, and inventory service."""

from __future__ import annotations

from typing import Any

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.exceptions import NotFoundError
from backend.app.db.models import Product


def _normalize_category(category: str | None) -> str | None:
    if not category:
        return None
    val = category.strip().lower().replace(" ", "_").replace("-", "_")
    aliases = {
        "laptop": "laptops",
        "phone": "smartphones",
        "phones": "smartphones",
        "smartphone": "smartphones",
        "tablet": "tablets",
        "headphone": "headphones",
        "earbuds": "headphones",
        "watch": "smartwatches",
        "smartwatch": "smartwatches",
        "accessory": "computer_accessories",
        "accessories": "computer_accessories",
    }
    return aliases.get(val, val)


def _product_to_dict(product: Product) -> dict[str, Any]:
    return {
        "sku": product.sku,
        "name": product.name,
        "category": product.category,
        "brand": product.brand,
        "price": product.price,
        "currency": product.currency,
        "stock_qty": product.stock_qty,
        "in_stock": product.stock_qty > 0,
        "warranty_months": product.warranty_months,
        "description": product.description,
        "specs": product.specs_json,
    }


class CatalogService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_products(
        self,
        query: str | None = None,
        category: str | None = None,
        max_price: float | None = None,
        in_stock_only: bool = False,
        limit: int = 10,
    ) -> list[Product]:
        stmt = select(Product).where(Product.is_active.is_(True))

        norm_cat = _normalize_category(category)
        if norm_cat:
            stmt = stmt.where(Product.category == norm_cat)

        if max_price is not None:
            stmt = stmt.where(Product.price <= max_price)

        if in_stock_only:
            stmt = stmt.where(Product.stock_qty > 0)

        if query:
            pattern = f"%{query.strip()}%"
            stmt = stmt.where(
                or_(
                    Product.name.ilike(pattern),
                    Product.brand.ilike(pattern),
                    Product.description.ilike(pattern),
                    Product.sku.ilike(pattern),
                    Product.category.ilike(pattern),
                )
            )

        stmt = stmt.order_by(Product.price.asc()).limit(limit)
        result = await self.session.scalars(stmt)
        return list(result.all())

    async def get_by_sku(self, sku: str) -> Product:
        product = await self.session.get(Product, sku.strip().upper())
        if product is None or not product.is_active:
            raise NotFoundError(f"Product with SKU '{sku}' was not found.")
        return product

    async def get_by_identifier(self, identifier: str) -> Product:
        """Look up by exact SKU or case-insensitive product name match."""
        clean = identifier.strip()
        product = await self.session.get(Product, clean.upper())
        if product is not None and product.is_active:
            return product

        stmt = (
            select(Product)
            .where(Product.is_active.is_(True), Product.name.ilike(f"%{clean}%"))
            .limit(1)
        )
        found = await self.session.scalar(stmt)
        if found is None:
            raise NotFoundError(f"Product '{identifier}' was not found.")
        return found

    async def recommend(
        self,
        category: str | None = None,
        max_price: float | None = None,
        use_case: str | None = None,
        limit: int = 3,
    ) -> list[dict[str, Any]]:
        products = await self.list_products(
            query=use_case,
            category=category,
            max_price=max_price,
            in_stock_only=True,
            limit=limit,
        )
        if not products and use_case:
            # Fallback to category/budget if use_case keyword had no direct text hit
            products = await self.list_products(
                category=category,
                max_price=max_price,
                in_stock_only=True,
                limit=limit,
            )
        return [_product_to_dict(p) for p in products]

    async def compare(self, identifiers: list[str]) -> dict[str, Any]:
        products = [await self.get_by_identifier(item) for item in identifiers]
        all_spec_keys: list[str] = []
        for p in products:
            for k in p.specs_json.keys():
                if k not in all_spec_keys:
                    all_spec_keys.append(k)

        comparison = {
            "products": [_product_to_dict(p) for p in products],
            "spec_matrix": {
                key: {p.name: p.specs_json.get(key, "N/A") for p in products}
                for key in all_spec_keys
            },
        }
        return comparison

    async def check_inventory(self, identifier: str) -> dict[str, Any]:
        p = await self.get_by_identifier(identifier)
        availability = (
            "in_stock" if p.stock_qty > 5 else ("low_stock" if p.stock_qty > 0 else "out_of_stock")
        )
        return {
            "sku": p.sku,
            "name": p.name,
            "price": p.price,
            "currency": p.currency,
            "stock_qty": p.stock_qty,
            "availability": availability,
        }

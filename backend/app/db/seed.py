"""Realistic seed data for NovaMart electronics retailer."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from loguru import logger
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.db.models import Customer, Order, OrderItem, Policy, Product, SupportTicket

SEED_PRODUCTS = [
    # Laptops
    {
        "sku": "NM-LAP-001",
        "name": "NovaBook Pro 14",
        "category": "laptops",
        "brand": "NovaTech",
        "price": 1299.00,
        "stock_qty": 18,
        "warranty_months": 24,
        "description": "Lightweight 14-inch aluminum ultrabook built for developers and creators.",
        "specs_json": {
            "cpu": "Intel Core Ultra 7",
            "ram": "16GB LPDDR5X",
            "storage": "512GB NVMe SSD",
            "display": "14-inch 2.8K OLED 120Hz",
            "battery_hours": 16,
            "weight_kg": 1.32,
        },
    },
    {
        "sku": "NM-LAP-002",
        "name": "AeroBlade Gaming 16",
        "category": "laptops",
        "brand": "Vortex",
        "price": 1799.00,
        "stock_qty": 7,
        "warranty_months": 24,
        "description": "High-refresh gaming and 3D workstation laptop with RTX graphics.",
        "specs_json": {
            "cpu": "AMD Ryzen 9 8945HS",
            "gpu": "RTX 4070 8GB",
            "ram": "32GB DDR5",
            "storage": "1TB NVMe SSD",
            "display": "16-inch QHD+ 240Hz",
            "battery_hours": 8,
            "weight_kg": 2.15,
        },
    },
    {
        "sku": "NM-LAP-003",
        "name": "StudyMate Air 13",
        "category": "laptops",
        "brand": "NovaTech",
        "price": 699.00,
        "stock_qty": 25,
        "warranty_months": 12,
        "description": "Affordable everyday laptop with all-day battery for students.",
        "specs_json": {
            "cpu": "Intel Core i5-1335U",
            "ram": "16GB DDR4",
            "storage": "512GB SSD",
            "display": "13.3-inch FHD IPS",
            "battery_hours": 14,
            "weight_kg": 1.25,
        },
    },
    # Smartphones
    {
        "sku": "NM-PHN-001",
        "name": "StellarPhone X15 Pro",
        "category": "smartphones",
        "brand": "Stellar",
        "price": 999.00,
        "stock_qty": 32,
        "warranty_months": 12,
        "description": "Flagship 5G smartphone with titanium frame and triple pro camera.",
        "specs_json": {
            "display": "6.3-inch AMOLED 120Hz",
            "storage": "256GB",
            "ram": "12GB",
            "camera": "50MP + 48MP + 12MP 5x telephoto",
            "battery_mah": 4700,
            "connectivity": "5G, Wi-Fi 7",
        },
    },
    {
        "sku": "NM-PHN-002",
        "name": "Pixelon Go 5G",
        "category": "smartphones",
        "brand": "Pixelon",
        "price": 499.00,
        "stock_qty": 40,
        "warranty_months": 12,
        "description": "Clean Android smartphone with strong AI camera features and great value.",
        "specs_json": {
            "display": "6.1-inch OLED 90Hz",
            "storage": "128GB",
            "ram": "8GB",
            "camera": "64MP main + 13MP ultrawide",
            "battery_mah": 4500,
            "connectivity": "5G, Wi-Fi 6E",
        },
    },
    # Tablets
    {
        "sku": "NM-TAB-001",
        "name": "SlatePro 11 OLED",
        "category": "tablets",
        "brand": "NovaTech",
        "price": 649.00,
        "stock_qty": 14,
        "warranty_months": 12,
        "description": "Ultra-thin tablet with stylus support for note-taking and drawing.",
        "specs_json": {
            "display": "11-inch OLED 120Hz",
            "storage": "256GB",
            "ram": "8GB",
            "stylus_support": True,
            "battery_hours": 12,
        },
    },
    {
        "sku": "NM-TAB-002",
        "name": "ReadTab Mini 8",
        "category": "tablets",
        "brand": "Lumen",
        "price": 279.00,
        "stock_qty": 3,
        "warranty_months": 12,
        "description": "Compact 8-inch tablet ideal for reading, travel, and streaming.",
        "specs_json": {
            "display": "8.3-inch IPS",
            "storage": "64GB",
            "ram": "4GB",
            "stylus_support": False,
            "battery_hours": 10,
        },
    },
    # Headphones
    {
        "sku": "NM-AUD-001",
        "name": "SonicQuiet ANC 500",
        "category": "headphones",
        "brand": "SonicLab",
        "price": 299.00,
        "stock_qty": 22,
        "warranty_months": 24,
        "description": "Over-ear wireless headphones with adaptive noise cancellation.",
        "specs_json": {
            "type": "Over-ear wireless",
            "anc": True,
            "battery_hours": 35,
            "codec": "LDAC, AAC, SBC",
            "multipoint": True,
        },
    },
    {
        "sku": "NM-AUD-002",
        "name": "PulseBuds Pro",
        "category": "headphones",
        "brand": "SonicLab",
        "price": 179.00,
        "stock_qty": 45,
        "warranty_months": 12,
        "description": "Compact true wireless earbuds with transparency mode and sweat resistance.",
        "specs_json": {
            "type": "In-ear true wireless",
            "anc": True,
            "battery_hours": 28,
            "water_resistance": "IPX5",
            "multipoint": True,
        },
    },
    # Smartwatches
    {
        "sku": "NM-WTC-001",
        "name": "ChronoFit Watch 5",
        "category": "smartwatches",
        "brand": "ChronoFit",
        "price": 249.00,
        "stock_qty": 19,
        "warranty_months": 12,
        "description": "GPS fitness smartwatch with ECG, sleep tracking, and 5-day battery.",
        "specs_json": {
            "case_size_mm": 44,
            "battery_days": 5,
            "gps": True,
            "water_resistance": "5ATM",
            "sensors": "Heart rate, SpO2, ECG",
        },
    },
    # Computer accessories
    {
        "sku": "NM-ACC-001",
        "name": "KeyCraft Mechanical 75%",
        "category": "computer_accessories",
        "brand": "KeyCraft",
        "price": 129.00,
        "stock_qty": 28,
        "warranty_months": 24,
        "description": "Hot-swappable wireless mechanical keyboard with tactile switches.",
        "specs_json": {
            "layout": "75% compact",
            "switches": "Tactile brown",
            "connectivity": "USB-C, Bluetooth 5.2, 2.4GHz",
            "backlight": "RGB",
        },
    },
    {
        "sku": "NM-ACC-002",
        "name": "DockMax USB-C Hub 11-in-1",
        "category": "computer_accessories",
        "brand": "NovaTech",
        "price": 79.00,
        "stock_qty": 0,
        "warranty_months": 12,
        "description": "Aluminum multi-port docking hub with dual 4K HDMI and 100W PD.",
        "specs_json": {
            "ports": "2x HDMI, 3x USB-A, 2x USB-C, Ethernet, SD, microSD, Audio",
            "power_delivery_w": 100,
            "video": "Dual 4K 60Hz",
        },
    },
]

SEED_CUSTOMERS = [
    {
        "id": "CUST-1001",
        "name": "Aarav Mehta",
        "email": "aarav.mehta@example.com",
        "phone": "+1-555-0142",
        "address": "742 Evergreen Terrace, Austin, TX 78701",
    },
    {
        "id": "CUST-1002",
        "name": "Maya Lin",
        "email": "maya.lin@example.com",
        "phone": "+1-555-0198",
        "address": "120 Market Street, Apt 4B, San Francisco, CA 94105",
    },
]

SEED_POLICIES = [
    {
        "policy_key": "returns",
        "title": "30-Day Return Policy",
        "return_window_days": 30,
        "content": (
            "Most NovaMart electronics can be returned within 30 days of delivery in original "
            "condition with all accessories. Refunds are issued to the original payment method "
            "within 5 business days after inspection. Opened headphones are eligible for "
            "exchange or store credit unless defective."
        ),
    },
    {
        "policy_key": "warranty",
        "title": "Manufacturer & NovaMart Warranty",
        "return_window_days": 30,
        "content": (
            "All products include a 12-month standard manufacturer warranty; select laptops, "
            "headphones, and mechanical keyboards include 24 months. Warranty covers hardware "
            "defects under normal use and excludes accidental or liquid damage."
        ),
    },
    {
        "policy_key": "shipping",
        "title": "Shipping & Order Modifications",
        "return_window_days": 30,
        "content": (
            "Standard shipping takes 3 to 5 business days and is free on orders over $99. "
            "Express shipping arrives in 1 to 2 business days for $19. Orders can be modified "
            "or cancelled while in pending or confirmed status before packing begins."
        ),
    },
]


async def seed_database(session: AsyncSession) -> None:
    """Seed NovaMart sample data idempotently."""
    existing = await session.scalar(select(Product.sku).limit(1))
    if existing is not None:
        return

    logger.info("Seeding NovaMart SQLite database with sample data...")

    for data in SEED_PRODUCTS:
        session.add(Product(**data))

    for data in SEED_CUSTOMERS:
        session.add(Customer(**data))

    for data in SEED_POLICIES:
        session.add(Policy(**data))

    await session.flush()

    now = datetime.now(UTC)

    # Order 1: modifiable / cancellable (confirmed)
    order1 = Order(
        order_id="ORD-1001",
        customer_id="CUST-1001",
        status="confirmed",
        total_amount=299.00,
        shipping_address="742 Evergreen Terrace, Austin, TX 78701",
        carrier=None,
        tracking_number=None,
        estimated_delivery=now + timedelta(days=4),
    )
    order1.items.append(OrderItem(sku="NM-AUD-001", quantity=1, unit_price=299.00))

    # Order 2: already shipped (trackable, not cancellable)
    order2 = Order(
        order_id="ORD-1002",
        customer_id="CUST-1002",
        status="shipped",
        total_amount=1299.00,
        shipping_address="120 Market Street, Apt 4B, San Francisco, CA 94105",
        carrier="FedEx",
        tracking_number="FX-992837461",
        estimated_delivery=now + timedelta(days=2),
    )
    order2.items.append(OrderItem(sku="NM-LAP-001", quantity=1, unit_price=1299.00))

    session.add_all([order1, order2])

    ticket1 = SupportTicket(
        ticket_id="TKT-5001",
        customer_id="CUST-1002",
        order_id="ORD-1002",
        category="delivery",
        priority="normal",
        status="open",
        subject="Delivery gate access instructions",
        description="Please ask courier to call on arrival for lobby gate access.",
    )
    session.add(ticket1)

    await session.commit()
    logger.info("NovaMart database seeded successfully.")

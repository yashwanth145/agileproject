"""Insert the ShopEase sample catalog into MongoDB without creating duplicates.

Run from the OnlineShopping folder:

    python seed_products.py

Products are matched by SKU. Running the script again updates names, prices,
descriptions, and images, and leaves stock and popularity unchanged.
"""

from datetime import datetime, timedelta, timezone

from config import Config
from db import DatabaseError, get_db
from utils import selling_price


def image(photo_id):
    return f"https://images.unsplash.com/{photo_id}?auto=format&fit=crop&w=900&q=70"


PRODUCTS = [
    {
        "sku": "SE-EL-001",
        "name": "NovaPhone X1",
        "description": "A lightweight phone with a bright display, a dependable battery, and a camera suited to everyday photos.",
        "category": "Electronics",
        "price": 25000,
        "discount": 20,
        "image": image("photo-1511707171634-5f897ff02aa9"),
        "stock": 40,
        "rating": 4.7,
        "popularity": 180,
    },
    {
        "sku": "SE-EL-002",
        "name": "AeroBook 14",
        "description": "A slim 14-inch laptop for classes, projects, and streaming, with a quiet keyboard and all-day battery.",
        "category": "Electronics",
        "price": 80000,
        "discount": 15,
        "image": image("photo-1496181133206-80ce9b88a853"),
        "stock": 25,
        "rating": 4.6,
        "popularity": 120,
    },
    {
        "sku": "SE-EL-003",
        "name": "Pulse Wireless Earbuds",
        "description": "Compact earbuds with a secure fit, clear calls, and a charging case that slips into a pocket.",
        "category": "Electronics",
        "price": 3000,
        "discount": 25,
        "image": image("photo-1590658268037-6bf12165a8df"),
        "stock": 80,
        "rating": 4.4,
        "popularity": 260,
    },
    {
        "sku": "SE-EL-004",
        "name": "Horizon 27 Monitor",
        "description": "A 27-inch display with crisp text and wide viewing angles for study, design, and entertainment.",
        "category": "Electronics",
        "price": 22000,
        "discount": 10,
        "image": image("photo-1527443224154-c4a3942d3acf"),
        "stock": 30,
        "rating": 4.5,
        "popularity": 90,
    },
    {
        "sku": "SE-EL-005",
        "name": "VoltCharge Power Bank",
        "description": "A 20000mAh power bank with two outputs so a phone and earbuds can charge together.",
        "category": "Electronics",
        "price": 2500,
        "discount": 20,
        "image": image("photo-1609091839311-d5365f9ff1c5"),
        "stock": 70,
        "rating": 4.3,
        "popularity": 150,
    },
    {
        "sku": "SE-FA-001",
        "name": "Linen Everyday Shirt",
        "description": "A breathable linen shirt with a clean collar, made for warm days and easy outfits.",
        "category": "Fashion",
        "price": 2000,
        "discount": 15,
        "image": image("photo-1596755094514-f87e34085b2c"),
        "stock": 50,
        "rating": 4.4,
        "popularity": 140,
    },
    {
        "sku": "SE-FA-002",
        "name": "Metro Slim Chinos",
        "description": "Tailored chinos with a bit of stretch, finished with a straight leg that works for campus or travel.",
        "category": "Fashion",
        "price": 2400,
        "discount": 10,
        "image": image("photo-1473966968600-fa801b869a1a"),
        "stock": 45,
        "rating": 4.2,
        "popularity": 100,
    },
    {
        "sku": "SE-FA-003",
        "name": "CloudWalk Sneakers",
        "description": "Lightweight sneakers with a cushioned sole for commuting, errands, and long walks.",
        "category": "Fashion",
        "price": 4500,
        "discount": 20,
        "image": image("photo-1549298916-b41d501d3772"),
        "stock": 40,
        "rating": 4.6,
        "popularity": 210,
    },
    {
        "sku": "SE-FA-004",
        "name": "Aurora Wool Coat",
        "description": "A structured wool-blend coat with a warm lining and pockets deep enough for a phone and keys.",
        "category": "Fashion",
        "price": 9000,
        "discount": 25,
        "image": image("photo-1539533018447-63fcce2678e3"),
        "stock": 20,
        "rating": 4.8,
        "popularity": 70,
    },
    {
        "sku": "SE-FA-005",
        "name": "Weekend Denim Jacket",
        "description": "A classic denim jacket with metal buttons and a fit that layers over shirts and tees.",
        "category": "Fashion",
        "price": 3500,
        "discount": 0,
        "image": image("photo-1576995853123-5a10305d93c0"),
        "stock": 35,
        "rating": 4.3,
        "popularity": 95,
    },
    {
        "sku": "SE-HA-001",
        "name": "BreezeCool Air Purifier",
        "description": "A compact purifier for bedrooms and study corners, with a quiet night mode and a simple filter reminder.",
        "category": "Home Appliances",
        "price": 12000,
        "discount": 20,
        "image": image("photo-1585771724684-38269d6639fd"),
        "stock": 22,
        "rating": 4.5,
        "popularity": 80,
    },
    {
        "sku": "SE-HA-002",
        "name": "CrispBrew Coffee Maker",
        "description": "A drip coffee maker with a glass carafe and a keep-warm plate for unhurried mornings.",
        "category": "Home Appliances",
        "price": 5500,
        "discount": 10,
        "image": image("photo-1495474472287-4d71bcdd2085"),
        "stock": 28,
        "rating": 4.4,
        "popularity": 130,
    },
    {
        "sku": "SE-HA-003",
        "name": "QuietSpin Blender",
        "description": "A sturdy blender for smoothies and sauces, with a marked jar and a lid that stays put.",
        "category": "Home Appliances",
        "price": 3200,
        "discount": 15,
        "image": image("photo-1570222094114-d054a817e56b"),
        "stock": 36,
        "rating": 4.1,
        "popularity": 75,
    },
    {
        "sku": "SE-HA-004",
        "name": "ThermoKettle Pro",
        "description": "A stainless kettle that boils quickly and lifts open with one hand.",
        "category": "Home Appliances",
        "price": 1800,
        "discount": 10,
        "image": image("photo-1544787219-7f47ccb76574"),
        "stock": 60,
        "rating": 4.3,
        "popularity": 110,
    },
    {
        "sku": "SE-HA-005",
        "name": "SteamPress Iron",
        "description": "A steam iron with a nonstick soleplate for shirts, cotton, and everyday wrinkles.",
        "category": "Home Appliances",
        "price": 2200,
        "discount": 0,
        "image": image("photo-1489274495757-95c7c837b101"),
        "stock": 40,
        "rating": 4.0,
        "popularity": 60,
    },
    {
        "sku": "SE-AC-001",
        "name": "Orbit Leather Wallet",
        "description": "A slim wallet in smooth leather with room for cards, cash, and a transit pass.",
        "category": "Accessories",
        "price": 1500,
        "discount": 0,
        "image": image("photo-1627123424574-724758594e93"),
        "stock": 55,
        "rating": 4.4,
        "popularity": 100,
    },
    {
        "sku": "SE-AC-002",
        "name": "TrailDay Backpack",
        "description": "A padded backpack with a laptop sleeve, a water-bottle pocket, and straps that stay comfortable.",
        "category": "Accessories",
        "price": 2800,
        "discount": 20,
        "image": image("photo-1553062407-98eeb64c6a62"),
        "stock": 42,
        "rating": 4.6,
        "popularity": 160,
    },
    {
        "sku": "SE-AC-003",
        "name": "Classic Aviator Sunglasses",
        "description": "Lightweight metal frames with dark lenses for bright commutes and weekends outside.",
        "category": "Accessories",
        "price": 1600,
        "discount": 25,
        "image": image("photo-1511499767150-a48a237f0083"),
        "stock": 48,
        "rating": 4.2,
        "popularity": 85,
    },
    {
        "sku": "SE-AC-004",
        "name": "SilkLine Analog Watch",
        "description": "A simple analog watch with a leather strap and a readable face for daily wear.",
        "category": "Accessories",
        "price": 4200,
        "discount": 15,
        "image": image("photo-1524805444758-089113d48a6d"),
        "stock": 30,
        "rating": 4.5,
        "popularity": 125,
    },
    {
        "sku": "SE-AC-005",
        "name": "NovaCarry Laptop Sleeve",
        "description": "A padded sleeve that protects a 14-inch laptop and slides into a backpack or tote.",
        "category": "Accessories",
        "price": 1200,
        "discount": 0,
        "image": image("photo-1525547719571-a2d4ac8945e2"),
        "stock": 65,
        "rating": 4.3,
        "popularity": 70,
    },
    {
        "sku": "SE-SP-001",
        "name": "FlexMat Yoga Mat",
        "description": "A cushioned mat with a textured surface that stays put during stretching and floor work.",
        "category": "Sports and Fitness",
        "price": 1800,
        "discount": 20,
        "image": image("photo-1601925260368-ae2f83cf8b7f"),
        "stock": 70,
        "rating": 4.6,
        "popularity": 190,
    },
    {
        "sku": "SE-SP-002",
        "name": "Tempo Dumbbell Pair",
        "description": "A pair of hex dumbbells with a comfortable grip for home strength sessions.",
        "category": "Sports and Fitness",
        "price": 3600,
        "discount": 10,
        "image": image("photo-1517836357463-d25dfeac3438"),
        "stock": 25,
        "rating": 4.4,
        "popularity": 88,
    },
    {
        "sku": "SE-SP-003",
        "name": "Stride Running Shoes",
        "description": "Breathable running shoes with a responsive sole for easy runs and gym sessions.",
        "category": "Sports and Fitness",
        "price": 5000,
        "discount": 20,
        "image": image("photo-1460353581641-37baddab0fa2"),
        "stock": 32,
        "rating": 4.7,
        "popularity": 200,
    },
    {
        "sku": "SE-SP-004",
        "name": "TrailBottle 750",
        "description": "A 750ml bottle with a leak-resistant lid for practice, class, and travel.",
        "category": "Sports and Fitness",
        "price": 900,
        "discount": 0,
        "image": image("photo-1602143407151-7111542de6e8"),
        "stock": 100,
        "rating": 4.2,
        "popularity": 140,
    },
    {
        "sku": "SE-SP-005",
        "name": "CoreGlide Resistance Bands",
        "description": "A set of fabric resistance bands for warm-ups, strength work, and recovery days.",
        "category": "Sports and Fitness",
        "price": 1200,
        "discount": 15,
        "image": image("photo-1518611012118-696072aa579a"),
        "stock": 80,
        "rating": 4.3,
        "popularity": 115,
    },
]


def seed_products():
    """Upsert the sample catalog. Returns (inserted_count, updated_count)."""
    database = get_db()
    inserted = 0
    updated = 0
    base_date = datetime(2026, 1, 1, tzinfo=timezone.utc)
    for index, source in enumerate(PRODUCTS, start=1):
        product = dict(source)
        sku = product.pop("sku")
        stock = product.pop("stock")
        popularity = product.pop("popularity")
        product["selling_price"] = selling_price(source)
        created_at = base_date + timedelta(days=index)
        result = database.products.update_one(
            {"sku": sku},
            {
                "$set": product,
                "$setOnInsert": {
                    "sku": sku,
                    "stock": stock,
                    "popularity": popularity,
                    "created_at": created_at,
                },
            },
            upsert=True,
        )
        if result.upserted_id:
            inserted += 1
        else:
            updated += 1
    return inserted, updated


def restore_sample_stock():
    """Reset sample-product stock to the seeded amounts. Used by the test suite."""
    database = get_db()
    for product in PRODUCTS:
        database.products.update_one({"sku": product["sku"]}, {"$set": {"stock": product["stock"]}})


def main():
    print(f"ShopEase database: {Config.MONGO_DB_NAME}")
    try:
        inserted, updated = seed_products()
    except DatabaseError as exc:
        print(exc)
        print("Update .env with your MongoDB Atlas connection string, then run this script again.")
        return 1
    print(f"Seed complete. New products: {inserted}. Existing products refreshed without duplicates: {updated}.")
    print("Stock and popularity were left as they are for products that were already in the database.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""
Day-10 AM Assignment: E-Commerce Product Catalog System
Author: Student
Date: 06/03/2026
Topics: Dict creation, CRUD, dict methods, nested dicts, comprehension,
        collections.defaultdict, collections.Counter, dict merging
"""

from collections import defaultdict, Counter
from typing import Optional


# ─────────────────────────────────────────────
# CATALOG DATA  (15 products, 4 categories)
# ─────────────────────────────────────────────

catalog: dict = {
    # Electronics (5)
    "SKU001": {"name": "Laptop",         "price": 65000, "category": "electronics", "stock": 15, "rating": 4.5, "tags": ["computer", "work", "portable"]},
    "SKU002": {"name": "Smartphone",     "price": 25000, "category": "electronics", "stock": 30, "rating": 4.3, "tags": ["mobile", "communication", "portable"]},
    "SKU003": {"name": "Wireless Earbuds","price": 3500, "category": "electronics", "stock":  0, "rating": 4.1, "tags": ["audio", "portable", "wireless"]},
    "SKU004": {"name": "Smartwatch",     "price": 8000,  "category": "electronics", "stock": 12, "rating": 4.0, "tags": ["wearable", "fitness", "portable"]},
    "SKU005": {"name": "USB-C Hub",      "price": 1800,  "category": "electronics", "stock": 50, "rating": 3.9, "tags": ["accessory", "work", "computer"]},

    # Clothing (4)
    "SKU006": {"name": "Cotton T-Shirt", "price": 499,   "category": "clothing",    "stock": 100,"rating": 4.2, "tags": ["casual", "summer", "cotton"]},
    "SKU007": {"name": "Denim Jeans",    "price": 1299,  "category": "clothing",    "stock": 45, "rating": 4.0, "tags": ["casual", "denim", "everyday"]},
    "SKU008": {"name": "Formal Shirt",   "price": 899,   "category": "clothing",    "stock":  0, "rating": 3.7, "tags": ["formal", "work", "cotton"]},
    "SKU009": {"name": "Winter Jacket",  "price": 2999,  "category": "clothing",    "stock": 20, "rating": 4.4, "tags": ["winter", "casual", "warm"]},

    # Books (3)
    "SKU010": {"name": "Python Crash Course","price": 599,"category": "books",      "stock": 80, "rating": 4.8, "tags": ["programming", "python", "beginner"]},
    "SKU011": {"name": "Clean Code",     "price": 799,   "category": "books",       "stock": 35, "rating": 4.7, "tags": ["programming", "best-practices", "advanced"]},
    "SKU012": {"name": "Deep Learning",  "price": 1200,  "category": "books",       "stock":  0, "rating": 4.6, "tags": ["ml", "ai", "advanced"]},

    # Food (3)
    "SKU013": {"name": "Almonds 500g",   "price": 350,   "category": "food",        "stock": 200,"rating": 4.5, "tags": ["nuts", "healthy", "snack"]},
    "SKU014": {"name": "Green Tea 100g", "price": 180,   "category": "food",        "stock": 150,"rating": 4.3, "tags": ["beverage", "healthy", "tea"]},
    "SKU015": {"name": "Protein Bar",    "price": 120,   "category": "food",        "stock":  0, "rating": 3.8, "tags": ["fitness", "snack", "healthy"]},
}


# ─────────────────────────────────────────────
# FUNCTION 1 — search_by_tag
# ─────────────────────────────────────────────

def search_by_tag(tag: str, source: dict = None) -> dict[str, list[dict]]:
    """Return all products grouped by tag using defaultdict.

    Args:
        tag: The tag string to search for (case-insensitive).
        source: Dict to search in; defaults to the global catalog.

    Returns:
        A defaultdict mapping the tag to a list of matching product dicts.
        Returns an empty defaultdict if no products match.

    Example:
        >>> results = search_by_tag("portable")
        >>> print(list(results["portable"]))
        [{'name': 'Laptop', ...}, ...]
    """
    source = source if source is not None else catalog
    tag_index: defaultdict[str, list] = defaultdict(list)

    for sku, product in source.items():
        tags = product.get("tags", [])
        if tag.lower() in [t.lower() for t in tags]:
            tag_index[tag.lower()].append({"sku": sku, **product})

    return tag_index


# ─────────────────────────────────────────────
# FUNCTION 2 — out_of_stock
# ─────────────────────────────────────────────

def out_of_stock(source: dict = None) -> dict:
    """Return products with stock == 0 using dict comprehension.

    Args:
        source: Dict to filter; defaults to the global catalog.

    Returns:
        Dict of {sku: product} for all out-of-stock items.

    Example:
        >>> oos = out_of_stock()
        >>> print(list(oos.keys()))
        ['SKU003', 'SKU008', 'SKU012', 'SKU015']
    """
    source = source if source is not None else catalog
    return {
        sku: product
        for sku, product in source.items()
        if product.get("stock", 0) == 0
    }


# ─────────────────────────────────────────────
# FUNCTION 3 — price_range
# ─────────────────────────────────────────────

def price_range(min_price: float, max_price: float, source: dict = None) -> dict:
    """Filter products whose price falls within [min_price, max_price].

    Args:
        min_price: Minimum price (inclusive).
        max_price: Maximum price (inclusive).
        source: Dict to filter; defaults to the global catalog.

    Returns:
        Dict of {sku: product} for products in the price range.
        Returns empty dict if min_price > max_price.

    Example:
        >>> affordable = price_range(100, 600)
    """
    source = source if source is not None else catalog
    if min_price > max_price:
        return {}

    return {
        sku: product
        for sku, product in source.items()
        if min_price <= product.get("price", 0) <= max_price
    }


# ─────────────────────────────────────────────
# FUNCTION 4 — category_summary
# ─────────────────────────────────────────────

def category_summary(source: dict = None) -> dict:
    """Summarise each category: count, avg_price, avg_rating.

    Args:
        source: Dict to summarise; defaults to the global catalog.

    Returns:
        Dict mapping each category name to {'count', 'avg_price', 'avg_rating'}.

    Example:
        >>> summary = category_summary()
        >>> print(summary["electronics"])
        {'count': 5, 'avg_price': 20660.0, 'avg_rating': 4.16}
    """
    source = source if source is not None else catalog
    buckets: defaultdict[str, dict] = defaultdict(lambda: {"prices": [], "ratings": []})

    for product in source.values():
        cat = product.get("category", "unknown")
        buckets[cat]["prices"].append(product.get("price", 0))
        buckets[cat]["ratings"].append(product.get("rating", 0))

    return {
        cat: {
            "count":      len(data["prices"]),
            "avg_price":  round(sum(data["prices"])  / len(data["prices"]),  2),
            "avg_rating": round(sum(data["ratings"]) / len(data["ratings"]), 2),
        }
        for cat, data in buckets.items()
    }


# ─────────────────────────────────────────────
# FUNCTION 5 — apply_discount
# ─────────────────────────────────────────────

def apply_discount(category: str, percent: float, source: dict = None) -> dict:
    """Return a NEW catalog with prices reduced for the given category.

    Args:
        category: Category name to discount (case-insensitive).
        percent:  Discount percentage, e.g. 10 means 10% off. Must be 0-100.
        source:   Dict to apply discount to; defaults to the global catalog.

    Returns:
        New dict with updated prices; original catalog is unchanged.

    Raises:
        ValueError: If percent is not in the range [0, 100].

    Example:
        >>> discounted = apply_discount("electronics", 10)
    """
    source = source if source is not None else catalog
    if not (0 <= percent <= 100):
        raise ValueError(f"Discount percent must be between 0 and 100, got {percent}")

    multiplier = 1 - percent / 100

    return {
        sku: (
            {**product, "price": round(product["price"] * multiplier, 2)}
            if product.get("category", "").lower() == category.lower()
            else product
        )
        for sku, product in source.items()
    }


# ─────────────────────────────────────────────
# FUNCTION 6 — merge_catalogs
# ─────────────────────────────────────────────

def merge_catalogs(catalog1: dict, catalog2: dict, prefer: str = "second") -> dict:
    """Merge two catalogs, handling duplicate SKUs.

    Args:
        catalog1: First product catalog.
        catalog2: Second product catalog.
        prefer:   Which catalog wins on duplicate SKUs.
                  "second" (default) keeps catalog2's entry;
                  "first" keeps catalog1's entry.

    Returns:
        Merged dict. Duplicate resolution follows the 'prefer' argument.

    Example:
        >>> merged = merge_catalogs(cat_a, cat_b)
    """
    if prefer == "second":
        return {**catalog1, **catalog2}    # catalog2 wins on collision
    else:
        return {**catalog2, **catalog1}    # catalog1 wins on collision


# ─────────────────────────────────────────────
# QUICK DEMO
# ─────────────────────────────────────────────

if __name__ == "__main__":
    print("=" * 55)
    print("  E-COMMERCE PRODUCT CATALOG — DEMO")
    print("=" * 55)

    # 1. search_by_tag
    portable = search_by_tag("portable")
    print(f"\n[search_by_tag('portable')] → {len(portable.get('portable', []))} products found")
    for p in portable.get("portable", []):
        print(f"   {p['sku']} — {p['name']}")

    # 2. out_of_stock
    oos = out_of_stock()
    print(f"\n[out_of_stock()] → {len(oos)} products")
    for sku, p in oos.items():
        print(f"   {sku} — {p['name']}")

    # 3. price_range
    cheap = price_range(100, 600)
    print(f"\n[price_range(100, 600)] → {len(cheap)} products")

    # 4. category_summary
    summary = category_summary()
    print("\n[category_summary()]")
    for cat, stats in summary.items():
        print(f"   {cat:12s}: count={stats['count']}, "
              f"avg_price=₹{stats['avg_price']:,.2f}, "
              f"avg_rating={stats['avg_rating']}")

    # 5. apply_discount
    discounted = apply_discount("electronics", 10)
    print("\n[apply_discount('electronics', 10%)]")
    for sku, p in discounted.items():
        if p.get("category") == "electronics":
            orig = catalog[sku]["price"]
            print(f"   {p['name']:20s}: ₹{orig} → ₹{p['price']}")

    # 6. merge_catalogs
    extra_catalog = {
        "SKU016": {"name": "Mouse", "price": 799, "category": "electronics",
                   "stock": 25, "rating": 4.0, "tags": ["accessory", "computer"]},
        "SKU001": {"name": "Laptop PRO", "price": 90000, "category": "electronics",
                   "stock": 5,  "rating": 4.8, "tags": ["computer", "work"]},
    }
    merged = merge_catalogs(catalog, extra_catalog)
    print(f"\n[merge_catalogs] → {len(merged)} total SKUs")
    print(f"   SKU001 after merge: {merged['SKU001']['name']} (catalog2 wins)")

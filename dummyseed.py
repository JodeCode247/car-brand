"""
Deletes ALL products, then fills the shop with real sample products from
https://dummyjson.com (free, no signup): 7 categories x up to 10 products,
each with its own product photos.

Run from the backend folder with the venv active:

    python dummyseed.py              asks for confirmation, then deletes and re-seeds
    python dummyseed.py --yes        no question asked
    python dummyseed.py --delete-only   only deletes the products

The data is downloaded BEFORE anything is deleted, so if the download fails
your products are left alone.
"""

import argparse
import asyncio
import json
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.orm import selectinload

# these come from the first seed script (rename the file here if yours is called something else)
from seeddb import ProductCategory, ProductModels, database_url, slugify

# DummyJSON prices are in US dollars. Set today's rate here.
USD_TO_NGN = 1500
PER_CATEGORY = 10

# your category -> the DummyJSON categories that feed it (mixed evenly)
CATEGORIES = [
    {"slug": "phone", "name": "Phones", "sources": ["smartphones"]},
    {"slug": "gadget", "name": "Gadgets", "sources": ["mobile-accessories"]},
    {"slug": "electronics", "name": "Electronics", "sources": ["laptops", "tablets", "lighting"]},
    {"slug": "furniture", "name": "Furniture", "sources": ["furniture", "home-decoration"]},
    {
        "slug": "fashion",
        "name": "Fashion",
        "sources": ["womens-bags", "womens-jewellery", "womens-watches", "mens-watches", "sunglasses"],
    },
    {"slug": "clothes", "name": "Clothes", "sources": ["mens-shirts", "womens-dresses", "tops"]},
    {"slug": "appliances", "name": "Home Appliances", "sources": ["kitchen-accessories"]},
]


# ---------------------------------------------------------------------------
# download
# ---------------------------------------------------------------------------
def fetch_source(source: str) -> list[dict]:
    url = f"https://dummyjson.com/products/category/{source}?limit=100"
    request = urllib.request.Request(url, headers={"User-Agent": "shop-seed-script/1.0"})
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            return json.load(response).get("products", [])
    except urllib.error.HTTPError as error:
        if error.code == 404:
            print(f"  warning: DummyJSON has no category called {source!r}, skipping it")
            return []
        raise SystemExit(f"DummyJSON returned an error for {source!r}: {error}")
    except urllib.error.URLError as error:
        raise SystemExit(f"Could not reach dummyjson.com ({error.reason}). Nothing was deleted.")


def interleave(lists: list[list[dict]]) -> list[dict]:
    """[a1,a2],[b1,b2] -> a1,b1,a2,b2  so one category mixes several kinds of product."""
    merged, seen, i = [], set(), 0
    while any(i < len(items) for items in lists):
        for items in lists:
            if i < len(items) and items[i]["id"] not in seen:
                seen.add(items[i]["id"])
                merged.append(items[i])
        i += 1
    return merged


def download_all() -> dict[str, list[dict]]:
    chosen: dict[str, list[dict]] = {}
    for category in CATEGORIES:
        lists = [fetch_source(source) for source in category["sources"]]
        chosen[category["slug"]] = interleave(lists)[:PER_CATEGORY]
        print(f"{category['name']}: {len(chosen[category['slug']])} products")
    return chosen


# ---------------------------------------------------------------------------
# conversion
# ---------------------------------------------------------------------------
def to_naira(usd: float) -> int:
    """Dollars to Naira, rounded to the nearest 500 so prices look like shop prices."""
    return max(500, int(round(usd * USD_TO_NGN / 500)) * 500)


def build_product(item: dict, category_id, slug: str, created: datetime) -> ProductModels:
    price = to_naira(float(item["price"]))

    # DummyJSON gives a discount percentage; turn it into an "old price"
    old_price = None
    discount = float(item.get("discountPercentage") or 0)
    if discount >= 5:
        old_price = int(round(price / (1 - discount / 100) / 100)) * 100
        if old_price <= price:
            old_price = None

    images = item.get("images") or [item.get("thumbnail")]
    images = [url for url in images if url]

    stock = int(item.get("stock") or 0)

    return ProductModels(
        title=item["title"][:255],
        slug=slug,
        description=item.get("description"),
        price=Decimal(price),
        old_price=Decimal(old_price) if old_price else None,
        category_id=category_id,
        quantity=stock,
        images=images,
        in_stock=stock > 0,
        rating=Decimal(str(round(min(max(float(item.get("rating") or 0), 0), 5), 1))),
        reviews_count=len(item.get("reviews") or []),
        created_at=created,
        updated_at=created,
    )


# ---------------------------------------------------------------------------
# database
# ---------------------------------------------------------------------------
async def delete_all_products(session) -> int:
    # loading each product lets SQLAlchemy also remove its cart items (your cascade rule)
    result = await session.execute(select(ProductModels).options(selectinload(ProductModels.cart_items)))
    products = result.scalars().all()
    for product in products:
        await session.delete(product)
    await session.flush()
    return len(products)


async def ensure_categories(session) -> dict[str, ProductCategory]:
    rows = {}
    for category in CATEGORIES:
        result = await session.execute(
            select(ProductCategory).where(
                or_(ProductCategory.slug == category["slug"], ProductCategory.name == category["name"])
            )
        )
        row = result.scalar_one_or_none()
        if row is None:
            row = ProductCategory(name=category["name"], slug=category["slug"])
            session.add(row)
            await session.flush()
        rows[category["slug"]] = row
    return rows


async def run(chosen: dict[str, list[dict]] | None, delete_only: bool) -> None:
    engine = create_async_engine(database_url())
    Session = async_sessionmaker(engine, expire_on_commit=False)

    try:
        async with Session() as session:
            deleted = await delete_all_products(session)
            print(f"Deleted {deleted} products.")

            added = 0
            if not delete_only and chosen:
                categories = await ensure_categories(session)
                now = datetime.now(timezone.utc).replace(tzinfo=None)
                used_slugs: set[str] = set()
                position = 0

                for category_slug, items in chosen.items():
                    for item in items:
                        position += 1
                        slug = slugify(item["title"])
                        if slug in used_slugs:
                            slug = f"{slug}-{item['id']}"
                        used_slugs.add(slug)

                        session.add(
                            build_product(
                                item,
                                categories[category_slug].id,
                                slug,
                                created=now - timedelta(hours=position * 5),
                            )
                        )
                        added += 1

            await session.commit()
            print(f"Added {added} products.")
    except IntegrityError as error:
        print(
            "\nThe database refused the delete or insert, most likely because some products are "
            "used by existing orders.\nDelete those orders first (or clear the orders tables), then run this again."
            f"\n\nDetails: {error.orig}"
        )
    finally:
        await engine.dispose()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--yes", action="store_true", help="do not ask for confirmation")
    parser.add_argument("--delete-only", action="store_true", help="delete the products and add nothing")
    args = parser.parse_args()

    chosen = None if args.delete_only else download_all()
    if chosen is not None and not any(chosen.values()):
        raise SystemExit("Nothing was downloaded, so nothing was deleted.")

    if not args.yes:
        answer = input("\nThis deletes EVERY product in the database. Type yes to continue: ")
        if answer.strip().lower() != "yes":
            raise SystemExit("Cancelled. Nothing was changed.")

    asyncio.run(run(chosen, args.delete_only))


if __name__ == "__main__":
    main()
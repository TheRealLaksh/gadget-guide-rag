"""Step 1 of the pipeline: collect a real Consumer Electronics dataset.

Source: Amazon Reviews 2023, "Electronics" product metadata (McAuley Lab, UCSD),
https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023 (public research dataset).

The full file is 5.2 GB, so we stream the start of it and stop early. We keep only
popular products (many ratings) that have a title, features and a price, then take
the most-rated products per sub-category so the catalogue is balanced.

Output: data/products.jsonl (one cleaned product per line) + data/dataset_stats.json
"""
import json
import time
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

URL = ("https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023/resolve/main/"
       "raw/meta_categories/meta_Electronics.jsonl")
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "products.jsonl"
STATS = ROOT / "data" / "dataset_stats.json"

MAX_BYTES = 900 * 1024 * 1024   # read at most ~900 MB of the stream
MIN_RATINGS = 300               # popularity filter: product must have 300+ ratings
PER_CATEGORY = 130              # cap per second-level category, keeps it balanced
MAX_FEATURES = 8
MAX_DESC_CHARS = 1200

# Only real product categories. A first run without this list pulled in Amazon promo
# buckets ("samsung_tradein", "V4 Customers Keep It - 50%", gift guides) and
# "Electronics Warranties" (insurance plans, not devices), so we whitelist instead.
KEEP_CATEGORIES = {
    "Wearable Technology", "Computers & Accessories", "Portable Audio & Video",
    "Headphones, Earbuds & Accessories", "Accessories & Supplies",
    "eBook Readers & Accessories", "Camera & Photo", "Television & Video",
    "Car & Vehicle Electronics", "Security & Surveillance", "GPS, Finders & Accessories",
    "Home Audio", "Power Accessories", "Household Batteries, Chargers & Accessories",
    "Video Projectors", "Vehicle Electronics Accessories",
}


def clean_text(s):
    return " ".join(str(s).replace("‎", "").split())


def keep(d):
    if not d.get("title") or not d.get("features"):
        return False
    if d.get("price") in (None, "None", ""):
        return False
    if (d.get("rating_number") or 0) < MIN_RATINGS:
        return False
    cats = d.get("categories") or []
    return len(cats) >= 2


def slim(d):
    details = d.get("details") or {}
    # keep the spec-like details, drop noisy ones
    drop = {"Best Sellers Rank", "Customer Reviews", "ASIN", "Is Discontinued By Manufacturer",
            "Item model number", "Date First Available", "Batteries", "UPC"}
    details = {k: clean_text(v) for k, v in details.items()
               if k not in drop and not isinstance(v, (dict, list)) and len(str(v)) < 200}
    return {
        "asin": d["parent_asin"],
        "title": clean_text(d["title"]),
        "brand": clean_text(d.get("store") or details.get("Brand", "")),
        "category_path": [clean_text(c) for c in d["categories"]],
        "category": clean_text(d["categories"][1]),
        "subcategory": clean_text(d["categories"][-1]),
        "price_usd": float(d["price"]),
        "average_rating": float(d.get("average_rating") or 0),
        "rating_count": int(d.get("rating_number") or 0),
        "features": [clean_text(f) for f in d["features"][:MAX_FEATURES] if clean_text(f)],
        "description": clean_text(" ".join(d.get("description") or []))[:MAX_DESC_CHARS],
        "details": details,
        "url": f"https://www.amazon.com/dp/{d['parent_asin']}",
    }


def main():
    t0 = time.time()
    seen = 0
    read = 0
    candidates = defaultdict(list)
    with urllib.request.urlopen(URL) as r:
        for line in r:
            read += len(line)
            seen += 1
            if read > MAX_BYTES:
                break
            try:
                d = json.loads(line)
                d["rating_number"] = int(d.get("rating_number") or 0)
                if not keep(d):
                    continue
                float(d["price"])
            except Exception:
                continue
            cat = d["categories"][1]
            if cat not in KEEP_CATEGORIES:
                continue
            candidates[cat].append(slim(d))
            if seen % 50000 == 0:
                print(f"{seen:,} rows scanned, {read/1e6:.0f} MB, "
                      f"{sum(map(len, candidates.values())):,} candidates")

    products, seen_asins = [], set()
    for cat, items in candidates.items():
        items.sort(key=lambda p: p["rating_count"], reverse=True)
        for p in items[:PER_CATEGORY]:
            if p["asin"] not in seen_asins:
                seen_asins.add(p["asin"])
                products.append(p)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8") as f:
        for p in products:
            f.write(json.dumps(p, ensure_ascii=False) + "\n")

    stats = {
        "source": URL,
        "rows_scanned": seen,
        "megabytes_read": round(read / 1e6),
        "filter": {"min_ratings": MIN_RATINGS, "needs": "title, features, price",
                   "per_category_cap": PER_CATEGORY},
        "candidates_after_filter": sum(map(len, candidates.values())),
        "products_kept": len(products),
        "by_category": dict(Counter(p["category"] for p in products).most_common()),
        "price_range_usd": [min(p["price_usd"] for p in products), max(p["price_usd"] for p in products)],
        "seconds": round(time.time() - t0),
    }
    STATS.write_text(json.dumps(stats, indent=2), encoding="utf-8")
    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()

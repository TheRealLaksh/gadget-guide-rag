"""Chunking: turn each product into one or more retrievable text chunks.

Strategy (product-aware chunking with a context header):
- Every product becomes a document: header (title, brand, category, price, rating)
  + feature bullets + description + spec details.
- The body is split on sentence/bullet boundaries into chunks of about CHUNK_CHARS
  characters (~180 tokens), with CHUNK_OVERLAP characters carried over so a fact
  that straddles a boundary is not lost.
- The header is repeated at the top of EVERY chunk, so a chunk about "40-hour
  battery" still says which product, brand and price it belongs to. Without this,
  a lone feature chunk cannot be attributed to a product (we saw this in testing).
"""
import re

CHUNK_CHARS = 800      # ~180 tokens: well under bge-small's 512-token limit
CHUNK_OVERLAP = 120    # ~15% overlap


def product_header(p):
    stars = f"{p['average_rating']:.1f}/5 from {p['rating_count']:,} ratings"
    return (f"Product: {p['title']}\nBrand: {p['brand'] or 'Unknown'} | "
            f"Category: {' > '.join(p['category_path'][1:])}\n"
            f"Price: ${p['price_usd']:.2f} | Rating: {stars}")


def product_body(p):
    parts = []
    if p["features"]:
        parts.append("Features: " + " ".join(f"- {f}" for f in p["features"]))
    if p["description"]:
        parts.append("Description: " + p["description"])
    if p["details"]:
        parts.append("Specs: " + "; ".join(f"{k}: {v}" for k, v in p["details"].items()))
    return "\n".join(parts)


def _units(text):
    # split into sentence / bullet sized units, keeping the delimiters
    units = re.split(r"(?<=[.!?])\s+|\s(?=- )|\n", text)
    return [u.strip() for u in units if u and u.strip()]


def split_text(text, size=CHUNK_CHARS, overlap=CHUNK_OVERLAP):
    chunks, cur = [], ""
    for u in _units(text):
        if len(u) > size:  # a single huge unit: hard-wrap it
            for i in range(0, len(u), size - overlap):
                piece = u[i:i + size]
                if cur:
                    chunks.append(cur)
                    cur = ""
                chunks.append(piece)
            continue
        if len(cur) + len(u) + 1 <= size:
            cur = f"{cur} {u}".strip()
        else:
            chunks.append(cur)
            tail = cur[-overlap:]
            tail = tail[tail.find(" ") + 1:] if " " in tail else tail
            cur = f"{tail} {u}".strip()
    if cur:
        chunks.append(cur)
    return chunks


def chunk_product(p):
    header = product_header(p)
    out = []
    for i, body in enumerate(split_text(product_body(p))):
        out.append({
            "chunk_id": f"{p['asin']}-{i}",
            "asin": p["asin"],
            "text": f"{header}\n{body}",
        })
    return out

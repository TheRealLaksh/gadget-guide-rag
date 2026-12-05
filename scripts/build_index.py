"""Step 2: chunk every product, embed the chunks, store them in a FAISS index.

Embedding model: BAAI/bge-small-en-v1.5 (384 dimensions) via fastembed (ONNX, CPU).
Vector store: FAISS IndexFlatIP on L2-normalised vectors = exact cosine similarity.
Output: index/products.faiss, index/chunks.jsonl, index/index_stats.json
"""
import json
import sys
import time
from pathlib import Path

import faiss
import numpy as np
from fastembed import TextEmbedding

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from rag.chunking import CHUNK_CHARS, CHUNK_OVERLAP, chunk_product  # noqa: E402
from rag.pipeline import EMBED_MODEL  # noqa: E402


def main():
    t0 = time.time()
    products = [json.loads(l) for l in (ROOT / "data" / "products.jsonl").open(encoding="utf-8")]
    chunks = [c for p in products for c in chunk_product(p)]
    print(f"{len(products)} products -> {len(chunks)} chunks")

    model = TextEmbedding(EMBED_MODEL)
    vecs = np.array(list(model.passage_embed([c["text"] for c in chunks], batch_size=64)),
                    dtype="float32")
    vecs /= np.linalg.norm(vecs, axis=1, keepdims=True)

    index = faiss.IndexFlatIP(vecs.shape[1])
    index.add(vecs)

    out = ROOT / "index"
    out.mkdir(exist_ok=True)
    faiss.write_index(index, str(out / "products.faiss"))
    with (out / "chunks.jsonl").open("w", encoding="utf-8") as f:
        for c in chunks:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")
    lens = [len(c["text"]) for c in chunks]
    stats = {
        "products": len(products), "chunks": len(chunks),
        "chunks_per_product": round(len(chunks) / len(products), 2),
        "chunk_chars": CHUNK_CHARS, "chunk_overlap": CHUNK_OVERLAP,
        "avg_chunk_chars_with_header": round(sum(lens) / len(lens)),
        "embedding_model": EMBED_MODEL, "dimensions": int(vecs.shape[1]),
        "vector_store": "FAISS IndexFlatIP (cosine on normalised vectors)",
        "build_seconds": round(time.time() - t0),
    }
    (out / "index_stats.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")
    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()

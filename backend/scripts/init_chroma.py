"""Initialize ChromaDB — load products.json, embed, and store.

Usage: python scripts/init_chroma.py
Run from backend/ directory or project root.
"""
import json
import sys
import os

# Ensure project root is on path for 'from backend.app.xxx' imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from backend.app.config import settings
from backend.app.retrieval.embedding import EmbeddingService
from backend.app.retrieval.vector_store import VectorStore

BATCH_SIZE = 10


def main():
    # Load products
    data_path = settings.product_data_path
    if not os.path.exists(data_path):
        print(f"ERROR: Products file not found: {data_path}")
        print("Run 'python scripts/generate_demo_data.py' first.")
        sys.exit(1)

    with open(data_path, "r", encoding="utf-8") as f:
        products = json.load(f)
    print(f"Loaded {len(products)} products from {data_path}")

    # Init services
    embedding_service = EmbeddingService()
    vector_store = VectorStore()

    # Clear old data
    print("Clearing old collection...")
    vector_store.clear()

    # Embed and store in batches (DashScope API has rate limits)
    print("Embedding and storing products (this may take a few minutes)...")
    total = len(products)
    for i in range(0, total, BATCH_SIZE):
        batch = products[i : i + BATCH_SIZE]
        texts = [
            " ".join([
                p.get("name", ""),
                p.get("brand", ""),
                p.get("category", ""),
                p.get("description", ""),
                p.get("specifications", ""),
                " ".join(p.get("features", [])),
            ])
            for p in batch
        ]
        try:
            embeddings = embedding_service.embed_documents(texts)
            vector_store.add_products(batch, embeddings)
            done = min(i + BATCH_SIZE, total)
            print(f"  -> {done}/{total} products indexed")
        except Exception as e:
            print(f"  [FAIL] Batch {i}-{i+BATCH_SIZE} failed: {e}")
            continue

    print(f"\nDone! {vector_store.count()} products in ChromaDB.")
    print(f"Collection path: {settings.chroma_persist_dir}")


if __name__ == "__main__":
    main()

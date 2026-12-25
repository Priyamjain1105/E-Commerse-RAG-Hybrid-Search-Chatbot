import json
import os
import threading
from pathlib import Path

import faiss
import numpy as np
from dotenv import load_dotenv
from flask import Flask
from google import genai
from sentence_transformers import SentenceTransformer

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
DB_DIR = Path(os.getenv("PRODUCT_DB_DIR", BASE_DIR / "product_db"))
EMBED_MODEL_NAME = os.getenv("EMBED_MODEL", "BAAI/bge-small-en-v1.5")
GEMINI_MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

state_lock = threading.Lock()
embed_model: SentenceTransformer | None = None
faiss_index = None
products: list[dict] = []


def load_rag_resources() -> None:
    """Load embedding model, FAISS index, and product metadata once."""
    global embed_model, faiss_index, products

    index_path = DB_DIR / "index.faiss"
    products_path = DB_DIR / "products.json"

    if not index_path.exists() or not products_path.exists():
        raise FileNotFoundError(
            f"Missing FAISS database files in '{DB_DIR}'. "
            "Run sections 1-6 of your notebook first to generate index.faiss and products.json."
        )

    model = SentenceTransformer(EMBED_MODEL_NAME)
    index = faiss.read_index(str(index_path))

    with open(products_path, "r", encoding="utf-8") as f:
        loaded_products = json.load(f)

    if index.ntotal != len(loaded_products):
        raise ValueError(
            f"Mismatch between FAISS vectors ({index.ntotal}) and products.json ({len(loaded_products)})."
        )

    with state_lock:
        embed_model = model
        faiss_index = index
        products = loaded_products


def get_stats() -> dict:
    with state_lock:
        return {
            "vectors_loaded": faiss_index.ntotal if faiss_index is not None else 0,
            "products_loaded": len(products),
            "embed_model": EMBED_MODEL_NAME,
            "gemini_model": GEMINI_MODEL_NAME,
        }


def get_gemini_client() -> genai.Client:
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError("GOOGLE_API_KEY is not set in environment or .env.")
    return genai.Client(api_key=api_key)


def dense_retrieve(query: str, k: int = 5) -> list[dict]:
    with state_lock:
        if embed_model is None or faiss_index is None or not products:
            raise RuntimeError("RAG database is not loaded.")

        query_embedding = embed_model.encode(
            f"Represent this sentence for searching relevant passages: {query}",
            normalize_embeddings=True,
            convert_to_numpy=True,
        )
        query_embedding = np.asarray([query_embedding], dtype="float32")

        top_k = max(1, min(int(k), faiss_index.ntotal))
        scores, indices = faiss_index.search(query_embedding, top_k)

        results = []
        for rank, idx in enumerate(indices[0]):
            if idx == -1:
                continue
            product = products[int(idx)]
            results.append(
                {
                    "id": product["id"],
                    "name": product["name"],
                    "description": product["description"],
                    "category": product["category"],
                    "similarity_score": float(scores[0][rank]),
                    "rank": rank + 1,
                }
            )
        return results


def generate_answer(query: str, retrieved_products: list[dict]) -> str:
    context_blocks = []
    for product in retrieved_products:
        context_blocks.append(
            f"Product: {product['name']}\n"
            f"Description: {product['description']}\n"
            f"Category: {product['category']}\n"
            f"Similarity Score: {product['similarity_score']:.4f}"
        )
    context = "\n\n".join(context_blocks) if context_blocks else "No matching products found."

    prompt = (
        "You are an e-commerce shopping assistant.\n\n"
        "Answer the user's question using ONLY the product information "
        "provided in the context. Format your response cleanly in Markdown "
        "(use bullet points, bold text, tables, or headings where helpful).\n\n"
        "If the context does not contain enough information, "
        "clearly say that you don't have enough information.\n\n"
        f"Context:\n{context}\n\n"
        f"User Question:\n{query}\n\n"
        "Answer:"
    )

    client = get_gemini_client()
    response = client.models.generate_content(
        model=GEMINI_MODEL_NAME,
        contents=prompt,
    )
    return response.text or "No response generated."


def create_app() -> Flask:
    flask_app = Flask(__name__)
    load_rag_resources()

    from routes import bp
    flask_app.register_blueprint(bp)

    return flask_app

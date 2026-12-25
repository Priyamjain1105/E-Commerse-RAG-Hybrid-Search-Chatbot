from flask import Blueprint, jsonify, render_template, request

from app import dense_retrieve, generate_answer, get_stats, load_rag_resources

bp = Blueprint("main", __name__)


@bp.route("/", methods=["GET"])
def home():
    stats = get_stats()
    return render_template("index.html", total_products=stats["products_loaded"])


@bp.route("/api/health", methods=["GET"])
def health():
    stats = get_stats()
    return jsonify({"status": "ok", **stats})


@bp.route("/api/reload", methods=["POST"])
def reload_db():
    try:
        load_rag_resources()
        stats = get_stats()
        return jsonify({"status": "reloaded", "products_loaded": stats["products_loaded"]})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@bp.route("/api/chat", methods=["POST"])
def chat():
    payload = request.get_json(silent=True) or {}
    query = (payload.get("query") or "").strip()
    k = payload.get("k", 5)

    if not query:
        return jsonify({"error": "Please provide a non-empty 'query'."}), 400

    try:
        k = int(k)
    except (TypeError, ValueError):
        return jsonify({"error": "'k' must be an integer."}), 400

    try:
        retrieved = dense_retrieve(query, k=k)
        answer = generate_answer(query, retrieved)
        return jsonify(
            {
                "query": query,
                "k": k,
                "answer": answer,
                "retrieved_products": retrieved,
            }
        )
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500

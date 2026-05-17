from flask import Blueprint, request, jsonify
from embedder import get_embedding
from store import query_files, get_all_files
from config import N_RESULTS_DEFAULT

search_bp = Blueprint('search', __name__)


@search_bp.route('/search', methods=['POST'])
def search():
    data = request.get_json(silent=True) or {}
    query = (data.get('query') or '').strip()
    n_results = data.get('n_results', N_RESULTS_DEFAULT)
    filter_tags = data.get('tags', [])
    if not isinstance(filter_tags, list):
        filter_tags = []

    if not query and not filter_tags:
        return jsonify({"error": "inserisci una query o almeno un tag"}), 400

    if not query and filter_tags:
        all_files = get_all_files()
        results = []
        for f in all_files:
            file_tags = f.get('tags', [])
            if isinstance(file_tags, str):
                file_tags = [t for t in file_tags.split(',') if t]
            if any(t.lower() in file_tags for t in filter_tags):
                f['score'] = 1.0
                results.append(f)
        return jsonify(results), 200

    embedding = get_embedding(query)
    results = query_files(embedding, n_results=n_results, filter_tags=filter_tags or None)
    return jsonify(results), 200

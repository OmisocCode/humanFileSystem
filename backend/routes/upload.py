from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename
import os, uuid
from embedder import get_embedding
from store import add_file
from config import VAULT_PATH

upload_bp = Blueprint('upload', __name__)


@upload_bp.route('/upload', methods=['POST'])
def upload():
    file = request.files.get('file')
    description = request.form.get('description')
    tags_raw = request.form.get('tags', '')
    tags_list = [t.strip() for t in tags_raw.split(',') if t.strip()]

    if file is None or file.filename == '':
        return jsonify({"error": "file mancante"}), 400
    if not description:
        description = os.path.splitext(file.filename)[0]

    file_id = str(uuid.uuid4())
    safe_name = secure_filename(file.filename)
    stored_name = f"{file_id}_{safe_name}"
    dest_path = os.path.join(VAULT_PATH, stored_name)

    os.makedirs(VAULT_PATH, exist_ok=True)
    file.save(dest_path)

    embedding = get_embedding(description)
    add_file(file_id, embedding, safe_name, dest_path, description, position=dest_path, tags=tags_list)

    return jsonify({
        "id": file_id,
        "name": safe_name,
        "path": dest_path,
        "description": description,
        "position": dest_path,
        "tags": tags_list
    }), 200

from flask import Blueprint, request, jsonify
import os
import platform
import subprocess
from embedder import get_embedding
from store import get_all_files, delete_file, update_description

files_bp = Blueprint('files', __name__)


@files_bp.route('/files', methods=['GET'])
def list_files():
    files = get_all_files()
    return jsonify(files), 200


@files_bp.route('/tags', methods=['GET'])
def list_tags():
    all_files = get_all_files()
    tags = set()
    for f in all_files:
        file_tags = f.get('tags', [])
        if isinstance(file_tags, str):
            file_tags = file_tags.split(',')
        for t in file_tags:
            if isinstance(t, str) and t.strip():
                tags.add(t.strip())
    return jsonify(sorted(tags)), 200


@files_bp.route('/files/<file_id>', methods=['DELETE'])
def remove_file(file_id):
    files = get_all_files()
    match = next((f for f in files if f['id'] == file_id), None)
    if match is None:
        return jsonify({"error": f"file_id '{file_id}' non trovato"}), 404

    path = match.get('path')
    if path and os.path.exists(path):
        os.remove(path)

    delete_file(file_id)
    return jsonify({"deleted": file_id}), 200


@files_bp.route('/open/<file_id>', methods=['GET'])
def open_file(file_id):
    files = get_all_files()
    match = next((f for f in files if f['id'] == file_id), None)
    if match is None:
        return jsonify({"error": f"file_id '{file_id}' non trovato"}), 404

    path = match.get('path')
    system = platform.system()
    if system == 'Darwin':
        subprocess.Popen(['open', path])
    elif system == 'Linux':
        subprocess.Popen(['xdg-open', path])
    elif system == 'Windows':
        os.startfile(path)

    return jsonify({"opened": path}), 200


@files_bp.route('/files/<file_id>', methods=['PATCH'])
def patch_file(file_id):
    data = request.get_json(silent=True) or {}
    new_description = (data.get('description') or '').strip()

    if not new_description:
        return jsonify({"error": "description mancante"}), 400

    new_embedding = get_embedding(new_description)
    try:
        update_description(file_id, new_embedding, new_description)
    except ValueError:
        return jsonify({"error": f"file_id '{file_id}' non trovato"}), 404

    return jsonify({"id": file_id, "description": new_description}), 200

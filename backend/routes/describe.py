from flask import Blueprint, request, jsonify
from describer_local import start_describe_job, jobs
from describer_api import start_api_describe_job
from config import PROVIDERS
from store import get_all_files
import os, uuid, tempfile

describe_local_bp = Blueprint('describe_local', __name__)

@describe_local_bp.route('/describe/upload-preview', methods=['POST'])
def describe_upload_preview():
    file = request.files.get('file')
    if not file:
        return jsonify({'error': 'file mancante'}), 400
    ext = os.path.splitext(file.filename)[1] if file.filename else ''
    tmp_path = os.path.join(tempfile.gettempdir(), f"{uuid.uuid4()}{ext}")
    file.save(tmp_path)
    job_id = start_describe_job(tmp_path)
    return jsonify({'job_id': job_id}), 202

@describe_local_bp.route('/describe/local', methods=['POST'])
def describe_local():
    data = request.get_json()
    file_id = data.get('file_id')
    model = data.get('model', 'qwen3.5:2b-q4_K_M')
    files = get_all_files()
    match = next((f for f in files if f['id'] == file_id), None)
    if not match:
        return jsonify({'error': 'file non trovato'}), 404
    job_id = start_describe_job(match['path'], model)
    return jsonify({'job_id': job_id}), 202

@describe_local_bp.route('/describe/status/<job_id>', methods=['GET'])
def describe_status(job_id):
    job = jobs.get(job_id)
    if not job:
        return jsonify({'error': 'job non trovato'}), 404
    return jsonify(job), 200

@describe_local_bp.route('/describe/api', methods=['POST'])
def describe_api():
    data = request.get_json()
    file_id = data.get('file_id')
    provider = data.get('provider', 'openrouter')
    model = data.get('model')
    if provider not in PROVIDERS:
        return jsonify({'error': 'provider non valido'}), 400
    files = get_all_files()
    match = next((f for f in files if f['id'] == file_id), None)
    if not match:
        return jsonify({'error': 'file non trovato'}), 404
    job_id = start_api_describe_job(match['path'], provider, model)
    return jsonify({'job_id': job_id}), 202

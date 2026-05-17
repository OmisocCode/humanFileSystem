from flask import Blueprint, request, jsonify
from transcriber import transcribe
import uuid, os, tempfile

transcribe_bp = Blueprint('transcribe', __name__)

@transcribe_bp.route('/transcribe', methods=['POST'])
def transcribe_audio():
    audio = request.files.get('audio')
    if not audio:
        return jsonify({'error': 'audio mancante'}), 400
    tmp_path = os.path.join(tempfile.gettempdir(), f"{uuid.uuid4()}.wav")
    audio.save(tmp_path)
    try:
        text = transcribe(tmp_path)
    finally:
        os.remove(tmp_path)
    return jsonify({'text': text}), 200

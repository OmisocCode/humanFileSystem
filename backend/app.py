from flask import Flask
from flask_cors import CORS
from embedder import check_ollama
from routes.upload import upload_bp
from routes.search import search_bp
from routes.files import files_bp
from routes.transcribe import transcribe_bp
from routes.describe import describe_local_bp
from routes.settings import settings_bp

app = Flask(__name__)
CORS(app, origins='*')

app.register_blueprint(upload_bp)
app.register_blueprint(search_bp)
app.register_blueprint(files_bp)
app.register_blueprint(transcribe_bp)
app.register_blueprint(describe_local_bp)
app.register_blueprint(settings_bp)

if __name__ == '__main__':
    if not check_ollama():
        print('[WARNING] Ollama non raggiungibile. Avvia ollama serve prima di usare embedding.')
    app.run(debug=True, port=5003)

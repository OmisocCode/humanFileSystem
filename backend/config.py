import os
from dotenv import load_dotenv
load_dotenv(dotenv_path=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '.env'), override=True)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
VAULT_PATH = os.path.abspath(os.path.join(BASE_DIR, '..', 'vault'))
CHROMA_PATH = os.path.abspath(os.path.join(BASE_DIR, '..', 'chroma_db'))
OLLAMA_URL = 'http://localhost:11434'
EMBED_MODEL = 'nomic-embed-text'
N_RESULTS_DEFAULT = 5

DESCRIBE_SYSTEM = """Sei un assistente che legge documenti e genera descrizioni brevi e precise.
Dato il contenuto di un documento, scrivi una descrizione di 2-4 righe che risponda a:
- Di cosa parla il documento
- A cosa serve / in quale contesto è utile
- Eventuali dettagli chiave (date, nomi, importi, argomenti specifici)
Scrivi in italiano. Sii concreto, non usa frasi generiche."""

PROVIDERS = {
    'nvidia': {
        'url': 'https://integrate.api.nvidia.com/v1/chat/completions',
        'key_env': 'NVIDIA_API_KEY',
        'default_model': 'mistralai/mistral-small-3.2-24b-instruct'
    },
    'openrouter': {
        'url': 'https://openrouter.ai/api/v1/chat/completions',
        'key_env': 'OPENROUTER_API_KEY',
        'default_model': 'mistralai/mistral-small-3.2-24b-instruct'
    }
}

NVIDIA_API_KEY = os.getenv('NVIDIA_API_KEY', '')
OPENROUTER_API_KEY = os.getenv('OPENROUTER_API_KEY', '')

from flask import Blueprint, request, jsonify
from config import PROVIDERS, OLLAMA_URL
import os
import time
import requests

settings_bp = Blueprint('settings', __name__)

ENV_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '.env')
PROVIDER_ENV_MAP = {
    'nvidia': 'NVIDIA_API_KEY',
    'openrouter': 'OPENROUTER_API_KEY'
}
DEFAULT_LOCAL_MODEL = 'qwen2.5:3b'


def _fetch_ollama_models():
    try:
        r = requests.get(f'{OLLAMA_URL}/api/tags', timeout=2)
        r.raise_for_status()
        data = r.json()
        return [m['name'] for m in data.get('models', [])]
    except Exception:
        return None


def _determine_current_provider():
    for provider in ['nvidia', 'openrouter']:
        env_name = PROVIDERS[provider]['key_env']
        if os.getenv(env_name, '').strip():
            return provider
    return 'local'


def _update_env_file(var_name, value):
    lines = []
    if os.path.exists(ENV_PATH):
        with open(ENV_PATH, 'r', encoding='utf-8') as f:
            lines = f.readlines()
    found = False
    new_lines = []
    for line in lines:
        stripped = line.lstrip()
        if stripped.startswith(f'{var_name}='):
            new_lines.append(f'{var_name}={value}\n')
            found = True
        else:
            new_lines.append(line)
    if not found:
        if new_lines and not new_lines[-1].endswith('\n'):
            new_lines[-1] = new_lines[-1] + '\n'
        new_lines.append(f'{var_name}={value}\n')
    with open(ENV_PATH, 'w', encoding='utf-8') as f:
        f.writelines(new_lines)


@settings_bp.route('/settings', methods=['GET'])
def get_settings():
    models = _fetch_ollama_models()
    ollama_models = models if models is not None else []
    current_provider = _determine_current_provider()
    if current_provider == 'local':
        current_model = DEFAULT_LOCAL_MODEL
    else:
        current_model = PROVIDERS[current_provider]['default_model']
    return jsonify({
        'ollama_models': ollama_models,
        'current_provider': current_provider,
        'current_model': current_model,
        'ollama_url': OLLAMA_URL
    }), 200


@settings_bp.route('/settings/keys', methods=['POST'])
def set_key():
    data = request.get_json(silent=True) or {}
    provider = data.get('provider')
    key = data.get('key')
    if provider not in PROVIDER_ENV_MAP:
        return jsonify({'error': 'provider non valido'}), 400
    if not key or not isinstance(key, str) or not key.strip():
        return jsonify({'error': 'chiave vuota'}), 400
    var_name = PROVIDER_ENV_MAP[provider]
    _update_env_file(var_name, key)
    os.environ[var_name] = key
    return jsonify({'ok': True}), 200


@settings_bp.route('/settings/ollama-models', methods=['GET'])
def get_ollama_models():
    models = _fetch_ollama_models()
    if models is None:
        return jsonify({'models': [], 'warning': 'Ollama non raggiungibile'}), 200
    return jsonify({'models': models}), 200


@settings_bp.route('/settings/test', methods=['POST'])
def test_provider():
    data = request.get_json(silent=True) or {}
    provider = data.get('provider')
    model = data.get('model')
    t0 = time.time()
    try:
        if provider == 'local':
            payload = {
                'model': model or DEFAULT_LOCAL_MODEL,
                'prompt': 'Rispondi solo con OK.',
                'stream': False
            }
            r = requests.post(f'{OLLAMA_URL}/api/generate', json=payload, timeout=30)
            r.raise_for_status()
            text = r.json().get('response', '')
        elif provider in PROVIDERS:
            cfg = PROVIDERS[provider]
            api_key = os.getenv(cfg['key_env'], '').strip()
            if not api_key:
                raise RuntimeError(f"API key {cfg['key_env']} non configurata")
            headers = {
                'Authorization': f'Bearer {api_key}',
                'Content-Type': 'application/json'
            }
            payload = {
                'model': model or cfg['default_model'],
                'messages': [
                    {'role': 'user', 'content': "Ciao, rispondi con 'OK'."}
                ]
            }
            r = requests.post(cfg['url'], headers=headers, json=payload, timeout=30)
            r.raise_for_status()
            text = r.json()['choices'][0]['message']['content']
        else:
            raise ValueError('provider non valido')
        latency_ms = int((time.time() - t0) * 1000)
        return jsonify({'ok': True, 'latency_ms': latency_ms, 'snippet': (text or '')[:100]}), 200
    except Exception as e:
        return jsonify({'ok': False, 'latency_ms': None, 'snippet': str(e)}), 200

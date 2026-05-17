import requests, os, threading, uuid
from config import PROVIDERS, DESCRIBE_SYSTEM
from describer_local import extract_text, jobs

def _run_api_job(job_id: str, file_path: str, provider: str, model: str):
    try:
        text = extract_text(file_path)
        cfg = PROVIDERS[provider]
        api_key = os.getenv(cfg['key_env'], '')
        if not api_key:
            raise ValueError(f'Chiave API per {provider} non configurata')

        headers = {
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        }
        payload = {
            'model': model or cfg['default_model'],
            'messages': [
                {'role': 'system', 'content': DESCRIBE_SYSTEM},
                {'role': 'user', 'content': f"Documento:\n\n{text}"}
            ],
            'max_tokens': 300
        }
        res = requests.post(cfg['url'], headers=headers, json=payload, timeout=30)
        res.raise_for_status()
        description = res.json()['choices'][0]['message']['content'].strip()
        jobs[job_id] = {'status': 'done', 'result': description}
    except Exception as e:
        jobs[job_id] = {'status': 'error', 'result': str(e)}

def start_api_describe_job(file_path: str, provider: str, model: str = None) -> str:
    job_id = str(uuid.uuid4())
    jobs[job_id] = {'status': 'pending', 'result': None}
    t = threading.Thread(target=_run_api_job, args=(job_id, file_path, provider, model), daemon=True)
    t.start()
    return job_id

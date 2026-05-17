import threading, uuid, requests
from config import OLLAMA_URL, DESCRIBE_SYSTEM

jobs = {}

def extract_text(file_path: str, max_chars: int = 4000) -> str:
    ext = file_path.rsplit('.', 1)[-1].lower()
    if ext == 'pdf':
        import fitz
        doc = fitz.open(file_path)
        text = "\n".join(page.get_text() for page in doc)
    elif ext == 'docx':
        from docx import Document
        doc = Document(file_path)
        text = "\n".join(p.text for p in doc.paragraphs)
    else:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            text = f.read()
    return text[:max_chars]

def _run_job(job_id: str, file_path: str, model: str):
    try:
        text = extract_text(file_path)
        payload = {
            'model': model,
            'messages': [
                {'role': 'system', 'content': DESCRIBE_SYSTEM},
                {'role': 'user', 'content': f"Documento:\n\n{text}"}
            ],
            'stream': False,
            'think': False
        }
        res = requests.post(f'{OLLAMA_URL}/api/chat', json=payload, timeout=120)
        res.raise_for_status()
        description = res.json()['message']['content'].strip()
        jobs[job_id] = {'status': 'done', 'result': description}
    except Exception as e:
        jobs[job_id] = {'status': 'error', 'result': str(e)}

def start_describe_job(file_path: str, model: str = 'qwen3.5:2b-q4_K_M') -> str:
    job_id = str(uuid.uuid4())
    jobs[job_id] = {'status': 'pending', 'result': None}
    thread = threading.Thread(target=_run_job, args=(job_id, file_path, model), daemon=True)
    thread.start()
    return job_id

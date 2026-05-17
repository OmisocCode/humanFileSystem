import requests
from config import OLLAMA_URL, EMBED_MODEL


def get_embedding(text: str) -> list[float]:
    response = requests.post(
        f"{OLLAMA_URL}/api/embeddings",
        json={"model": EMBED_MODEL, "prompt": text},
    )
    if response.status_code != 200:
        raise Exception(f"Ollama embeddings request failed with status {response.status_code}: {response.text}")
    return response.json()['embedding']


def check_ollama() -> bool:
    try:
        response = requests.get(f"{OLLAMA_URL}/api/tags", timeout=2)
        return response.status_code == 200
    except (requests.exceptions.ConnectionError, requests.exceptions.Timeout):
        return False

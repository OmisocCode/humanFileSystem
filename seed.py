import os
import requests


FLASK_URL = "http://localhost:5003"
TEST_FILES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "test_files")


def main():
    try:
        r = requests.get(f"{FLASK_URL}/files", timeout=5)
        if r.status_code != 200:
            print(f"Errore: Flask ha risposto con status {r.status_code}. Avvia il backend Flask su {FLASK_URL}.")
            return 1
    except requests.exceptions.RequestException:
        print(f"Errore: Flask non raggiungibile su {FLASK_URL}. Avvia il backend prima di eseguire il seed.")
        return 1

    if not os.path.isdir(TEST_FILES_DIR):
        print(f"Errore: cartella {TEST_FILES_DIR} non trovata.")
        return 1

    files = sorted([f for f in os.listdir(TEST_FILES_DIR) if f.endswith(".txt")])
    total = len(files)
    ok = 0

    for filename in files:
        filepath = os.path.join(TEST_FILES_DIR, filename)
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
            with open(filepath, "rb") as f:
                response = requests.post(
                    f"{FLASK_URL}/upload",
                    files={"file": (filename, f, "text/plain")},
                    data={"description": content},
                    timeout=60,
                )
            if response.status_code in (200, 201):
                print(f"[OK] {filename}")
                ok += 1
            else:
                print(f"[ERR] {filename} — status {response.status_code}: {response.text}")
        except Exception as e:
            print(f"[ERR] {filename} — {e}")

    print(f"Seeding completato: {ok}/{total} file caricati")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

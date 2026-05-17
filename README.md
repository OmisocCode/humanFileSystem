# FileRank

**Browser semantico personale per file locali — trova i tuoi documenti descrivendo cosa cerchi, non come si chiamano.**

---

## L'idea

Hai mai perso tempo a ricordare il nome esatto di un file, la cartella in cui l'hai salvato, o la data in cui l'hai creato? FileRank risolve questo problema: carichi i tuoi documenti, li descrivi in linguaggio naturale (manualmente, con la voce, o lasciando fare all'AI), e li ritrovi con una semplice domanda in italiano.

Tutto gira **in locale**, sul tuo computer. Nessun dato viene inviato a server esterni (a meno che tu non scelga esplicitamente i provider cloud per la descrizione AI).

---

## Come funziona

1. **Carica** un file (PDF, TXT, DOCX, audio, immagini…)
2. **Descrivi** di cosa tratta — puoi:
   - scrivere a mano
   - dettarlo con il microfono (trascrizione Whisper offline)
   - lasciare che un modello AI locale (Ollama) lo legga e generi la descrizione
   - usare un modello cloud (NVIDIA NIM / OpenRouter) per documenti più complessi
3. **Cerca** con parole tue: *"il contratto di affitto del 2023"*, *"quella ricetta della carbonara"*, *"appunti sul machine learning"*
4. FileRank usa la **ricerca semantica** (vettoriale) per trovare i file più pertinenti — non una semplice corrispondenza di parole chiave

---

## Stack tecnologico

| Componente | Tecnologia |
|---|---|
| Backend | Python 3 / Flask (porta 5003) |
| Frontend | HTML + CSS + JS vanilla (SPA, zero dipendenze esterne) |
| Embedding | Ollama — `nomic-embed-text` |
| AI locale | Ollama — `qwen3.5:2b-q4_K_M` |
| AI cloud | NVIDIA NIM / OpenRouter — `mistralai/mistral-small-3.2-24b-instruct` |
| Trascrizione vocale | `faster-whisper` (modello `small`, CPU) |
| Vector store | ChromaDB (persistente su disco) |
| File storage | Cartella `vault/` locale |

**Filosofia:** nessun Node/Vite, nessun virtualenv, nessun framework frontend. Setup minimale, zero overhead.

---

## Struttura del progetto

```
humanFileSystem/
├── backend/
│   ├── app.py               # Flask app, porta 5003
│   ├── config.py            # Costanti, provider AI, system prompt
│   ├── embedder.py          # Embedding via Ollama HTTP
│   ├── store.py             # ChromaDB CRUD con supporto tag
│   ├── transcriber.py       # Whisper lazy-load, trascrizione audio
│   ├── describer_local.py   # Job asincroni Ollama
│   ├── describer_api.py     # Job asincroni NVIDIA / OpenRouter
│   └── routes/
│       ├── upload.py        # POST /upload
│       ├── search.py        # POST /search
│       ├── files.py         # GET/DELETE/PATCH /files, GET /tags
│       ├── transcribe.py    # POST /transcribe
│       ├── describe.py      # POST /describe/*, GET /describe/status/<id>
│       └── settings.py      # GET/POST /settings
├── frontend/
│   └── index.html           # SPA vanilla JS, dark theme
├── test_files/              # File .txt tematici per il seeding iniziale
├── seed.py                  # Carica i test_files via API
├── requirements.txt
├── vault/                   # File caricati (UUID + nome originale)
└── .env.example             # Template variabili d'ambiente
```

---

## Installazione

### Prerequisiti

- Python 3.10+
- [Ollama](https://ollama.com/) installato e in esecuzione

### Setup

```bash
# 1. Clona il repo
git clone https://github.com/OmisocCode/humanFileSystem.git
cd humanFileSystem

# 2. Installa le dipendenze Python
pip install -r requirements.txt

# 3. Scarica i modelli Ollama
ollama pull nomic-embed-text

# 4. (Opzionale) Configura le chiavi API per i provider cloud
cp .env.example .env
# Modifica .env con le tue chiavi
```

### Avvio

```bash
# Terminale 1 — Ollama
ollama serve

# Terminale 2 — Flask
cd backend && python3 app.py

# (Opzionale) Carica i file di test
cd .. && python3 seed.py

# Apri il frontend
open frontend/index.html
```

---

## API

| Metodo | Endpoint | Descrizione |
|---|---|---|
| `POST` | `/upload` | Carica e indicizza un file |
| `GET` | `/files` | Lista tutti i file |
| `DELETE` | `/files/<id>` | Elimina un file |
| `PATCH` | `/files/<id>` | Aggiorna descrizione |
| `GET` | `/open/<id>` | Apre il file con l'app di default |
| `GET` | `/tags` | Lista tutti i tag distinti |
| `POST` | `/search` | Ricerca semantica (testo, tag, o entrambi) |
| `POST` | `/transcribe` | Trascrivi audio WAV → testo |
| `POST` | `/describe/local` | Avvia descrizione AI locale (Ollama) |
| `POST` | `/describe/api` | Avvia descrizione AI cloud |
| `GET` | `/describe/status/<id>` | Stato di un job asincrono |
| `GET/POST` | `/settings` | Leggi/salva impostazioni |

---

## Metodi di descrizione

| # | Metodo | Note |
|---|---|---|
| M1 | Nome file | Automatico, modificabile |
| M2 | Testo libero | Sempre disponibile |
| M3 | Voce + Whisper | ~2–5 sec, italiano nativo, offline |
| M4 | AI locale (Ollama) | `qwen3.5:2b-q4_K_M`, ~2 sec, offline |
| M5 | AI cloud | Richiede chiave NVIDIA o OpenRouter in `.env` |

Se la descrizione è vuota al momento dell'upload, il backend usa il nome del file come fallback.

---

## Variabili d'ambiente

Crea un file `.env` nella root del progetto (vedi `.env.example`):

```env
NVIDIA_API_KEY=your_nvidia_key_here
OPENROUTER_API_KEY=your_openrouter_key_here
```

---

## Roadmap

- [ ] EV-1.2 — Anteprima inline dei documenti
- [ ] EV-2 — Integrazione Windows (menu contestuale, tray, autostart)
- [ ] EV-4 — Vault watcher (sync automatica con `watchdog`)
- [ ] EV-5 — Ranking avanzato (PageRank, feedback implicito)

---

## Licenza

MIT

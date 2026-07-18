# OmniVoice TTS API

GPU-accelerated Vietnamese text-to-speech: voice cloning and voice design, powered by OmniVoice.

---

## Services

| Endpoint | Method | Model | Description |
|---|---|---|---|
| `/tts/voice` | POST | OmniVoice + HiggsAudio | Register a cloned voice, get `voice_id` |
| `/tts/synthesize` | POST | OmniVoice | Synthesize speech with a cloned voice |
| `/tts/design` | POST | OmniVoice | Synthesize speech with a designed voice |

---

## Requirements

- Python 3.11
- CUDA 12.6–12.8 capable GPU (8 GB+ VRAM recommended)
- NVIDIA driver ≥ 525 (forward-compatible with CUDA 12.8)
- conda (for local dev) or Docker with `nvidia-container-toolkit` (for Docker)

---

## Setup

### Docker (recommended)

```bash
docker compose up -d
```

Requires `nvidia-container-toolkit`. The container uses `pytorch/pytorch:2.7.1-cuda12.6-cudnn9-runtime` as base. Models are downloaded into the container on first start.

### Local (conda)

```bash
# 1. Create conda environment
conda create -n omnivoice-tts python=3.11 -y
conda activate omnivoice-tts

# 2. Install dependencies (includes the local omnivoice package)
pip install -r requirements.txt

# 3. Start the server (downloads missing models automatically on first run)
python main.py
```

Server runs at `http://localhost:8000`. Interactive API docs at `http://localhost:8000/docs`.

### Model download

`main.py` calls `download_model.py` automatically before starting uvicorn. Weights are ~3 GB and are gitignored — they live in `app/tts/checkpoints/`.

---

## API

### `GET /health`

```json
{ "status": "ok" }
```

---

### `POST /tts/voice` — Register a Cloned Voice

Tokenize a reference audio clip once and get back a reusable `voice_id`.

**Request:** `multipart/form-data`

| Field | Type | Description |
|---|---|---|
| `ref_audio` | file | WAV, 5–15s of clear speech |
| `ref_text` | string | Transcript of the reference audio |

**Response:**
```json
{
  "voice_id": "3f2a1b4c-...",
  "transcript": "Xin chào, tôi tên là Hoàng."
}
```

**Notes:**
- `voice_id` persists in memory until the server restarts
- The caller is responsible for storing `voice_id` per user and re-registering if the server restarts
- Reference audio longer than 20s will produce a warning and may reduce quality — trim to 15s or under for best results

---

### `POST /tts/synthesize` — Synthesize with Cloned Voice

Synthesize Vietnamese text using a voice previously registered with `POST /tts/voice`. The reference audio is never re-processed — this goes straight to the diffusion step.

**Request:** `application/json`

```json
{
  "voice_id": "3f2a1b4c-...",
  "text": "Hôm nay trời đẹp quá.",
  "num_step": 32,
  "speed": 1.0
}
```

| Field | Type | Default | Description |
|---|---|---|---|
| `voice_id` | string | required | ID returned by `POST /tts/voice` |
| `text` | string | required | Vietnamese text to synthesize |
| `num_step` | int | 32 | Diffusion steps (1–128). Higher = better quality, slower |
| `speed` | float | 1.0 | Playback speed (0.5–2.0) |

**Response:** `audio/wav`

---

### `POST /tts/design` — Synthesize with Designed Voice

Synthesize Vietnamese text using a voice described by comma-separated style tags. No reference audio needed.

**Request:** `application/json`

```json
{
  "text": "Xin chào, rất vui được gặp bạn.",
  "instruct": "female, young adult, high pitch",
  "num_step": 32,
  "speed": 1.0
}
```

| Field | Type | Default | Description |
|---|---|---|---|
| `text` | string | required | Vietnamese text to synthesize |
| `instruct` | string | required | Comma-separated style tags (see table below) |
| `num_step` | int | 32 | Diffusion steps (1–128) |
| `speed` | float | 1.0 | Playback speed (0.5–2.0) |

**Valid tags:**

| Category | Tags |
|---|---|
| Gender | `female` · `male` |
| Age | `child` · `teenager` · `young adult` · `middle-aged` · `elderly` |
| Pitch | `very low pitch` · `low pitch` · `moderate pitch` · `high pitch` · `very high pitch` |
| Style | `whisper` |
| Accent | `american accent` · `australian accent` · `british accent` · `canadian accent` · `chinese accent` · `indian accent` · `japanese accent` · `korean accent` · `portuguese accent` · `russian accent` |

Combine tags freely, one per category: `"female, young adult, high pitch, british accent"`

**Response:** `audio/wav`

---

## Project structure

```
.
├── main.py                 ← sets HF_HOME before any import, starts uvicorn
├── download_model.py       ← downloads the OmniVoice weights (called automatically by main.py)
├── requirements.txt
└── app/
    ├── api.py              ← FastAPI app, mounts the TTS router
    └── tts/                ← Vietnamese text → speech (OmniVoice)
        ├── router.py       ← POST /tts/voice, /tts/synthesize, /tts/design
        ├── inference.py    ← TTSEngine singleton, WAV encoding
        ├── omnivoice/      ← bundled OmniVoice source (pip install -e)
        ├── speakers/       ← preset speaker ref audio (reserved)
        └── checkpoints/    ← omnivoice-vietnamese weights (gitignored)
```

---

## Credits

- [OmniVoice](https://github.com/k2-fsa/OmniVoice) — k2-fsa / splendor1811
- [HiggsAudio v2 Tokenizer](https://huggingface.co/eustlb/higgs-audio-v2-tokenizer) — eustlb

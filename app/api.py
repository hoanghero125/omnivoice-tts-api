import os

os.environ["TOKENIZERS_PARALLELISM"] = "false"

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.tts.router import router as tts_router

app = FastAPI(title="OmniVoice TTS API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(tts_router, tags=["TTS"])


@app.get("/health")
async def health():
    return {"status": "ok"}

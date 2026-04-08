import os

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from .emotion_detector import EmotionDetector
from .voice_mapper import map_emotion_to_params, get_voice_for_emotion
from .tts_engine import synthesize

app = FastAPI(title="The Empathy Engine")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "..", "static")
TEMPLATES_DIR = os.path.join(BASE_DIR, "templates")

os.makedirs(os.path.join(STATIC_DIR, "audio"), exist_ok=True)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
templates = Jinja2Templates(directory=TEMPLATES_DIR)

detector = EmotionDetector()


class SynthesizeRequest(BaseModel):
    text: str


class SynthesizeResponse(BaseModel):
    emotion: str
    confidence: float
    distribution: dict[str, float]
    vocal_params: dict[str, str]
    audio_url: str


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse(request=request, name="index.html")


@app.post("/synthesize", response_model=SynthesizeResponse)
async def synthesize_speech(payload: SynthesizeRequest):
    text = payload.text.strip()
    if not text:
        return JSONResponse(status_code=400, content={"detail": "Text must not be empty."})

    result = detector.detect(text)
    params = map_emotion_to_params(result.label, result.confidence)
    voice = get_voice_for_emotion(result.label)
    filename = await synthesize(text, params, voice)

    return SynthesizeResponse(
        emotion=result.label,
        confidence=result.confidence,
        distribution=result.distribution,
        vocal_params={"rate": params.rate, "pitch": params.pitch, "volume": params.volume},
        audio_url=f"/static/audio/{filename}",
    )

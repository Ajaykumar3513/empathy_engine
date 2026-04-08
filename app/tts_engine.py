import os
import uuid

import edge_tts

from .voice_mapper import VocalParams

DEFAULT_VOICE = "en-US-JennyNeural"
AUDIO_DIR = os.path.join(os.path.dirname(__file__), "..", "static", "audio")


async def synthesize(text: str, params: VocalParams, voice: str = DEFAULT_VOICE) -> str:
    """Generate an mp3 with prosody-adjusted speech using the given voice."""
    os.makedirs(AUDIO_DIR, exist_ok=True)
    filename = f"{uuid.uuid4().hex}.mp3"
    filepath = os.path.join(AUDIO_DIR, filename)

    communicate = edge_tts.Communicate(
        text,
        voice,
        rate=params.rate,
        pitch=params.pitch,
        volume=params.volume,
    )
    await communicate.save(filepath)
    return filename

from dataclasses import dataclass
import math


@dataclass
class VocalParams:
    rate: str
    pitch: str
    volume: str


@dataclass
class EmotionProfile:
    rate: float      # max delta in percent
    pitch: float     # max delta in Hz
    volume: float    # max delta in percent
    voice: str       # edge-tts voice best suited for this emotion


_EMOTION_PROFILES: dict[str, EmotionProfile] = {
    "joy": EmotionProfile(
        rate=+30, pitch=+40, volume=+20,
        voice="en-US-JennyNeural",       # bright, warm female voice
    ),
    "anger": EmotionProfile(
        rate=+20, pitch=-20, volume=+40,
        voice="en-US-GuyNeural",         # deeper male voice adds weight
    ),
    "sadness": EmotionProfile(
        rate=-35, pitch=-40, volume=-25,
        voice="en-US-AriaNeural",        # softer, empathetic female voice
    ),
    "fear": EmotionProfile(
        rate=+30, pitch=+25, volume=-20,
        voice="en-US-JennyNeural",
    ),
    "surprise": EmotionProfile(
        rate=+20, pitch=+50, volume=+25,
        voice="en-US-JennyNeural",
    ),
    "disgust": EmotionProfile(
        rate=-15, pitch=-25, volume=+15,
        voice="en-US-GuyNeural",
    ),
    "neutral": EmotionProfile(
        rate=0, pitch=0, volume=0,
        voice="en-US-JennyNeural",
    ),
}

DEFAULT_PROFILE = _EMOTION_PROFILES["neutral"]


def _amplify(confidence: float) -> float:
    """Non-linear curve that makes moderate-confidence emotions more audible.

    Maps 0..1 -> 0..1 using a power curve with a floor:
      - confidence 0.3 -> ~0.52  (noticeable even at low confidence)
      - confidence 0.6 -> ~0.74
      - confidence 0.9 -> ~0.95
    """
    if confidence <= 0:
        return 0.0
    return min(1.0, math.pow(confidence, 0.55))


def _fmt_rate(delta_pct: float) -> str:
    sign = "+" if delta_pct >= 0 else ""
    return f"{sign}{int(round(delta_pct))}%"


def _fmt_pitch(delta_hz: float) -> str:
    sign = "+" if delta_hz >= 0 else ""
    return f"{sign}{int(round(delta_hz))}Hz"


def _fmt_volume(delta_pct: float) -> str:
    sign = "+" if delta_pct >= 0 else ""
    return f"{sign}{int(round(delta_pct))}%"


def get_voice_for_emotion(emotion: str) -> str:
    """Return the edge-tts voice name best suited for the emotion."""
    profile = _EMOTION_PROFILES.get(emotion.lower(), DEFAULT_PROFILE)
    return profile.voice


def map_emotion_to_params(emotion: str, confidence: float) -> VocalParams:
    """Return SSML-compatible prosody values, amplified by a non-linear curve."""
    profile = _EMOTION_PROFILES.get(emotion.lower(), DEFAULT_PROFILE)
    scale = _amplify(confidence)
    return VocalParams(
        rate=_fmt_rate(profile.rate * scale),
        pitch=_fmt_pitch(profile.pitch * scale),
        volume=_fmt_volume(profile.volume * scale),
    )

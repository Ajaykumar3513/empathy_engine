from dataclasses import dataclass
from transformers import pipeline


@dataclass
class EmotionResult:
    label: str
    confidence: float
    distribution: dict[str, float]


class EmotionDetector:
    MODEL_NAME = "j-hartmann/emotion-english-distilroberta-base"

    def __init__(self):
        self._pipeline = pipeline(
            "text-classification",
            model=self.MODEL_NAME,
            top_k=None,
            truncation=True,
        )

    def detect(self, text: str) -> EmotionResult:
        results = self._pipeline(text)[0]
        distribution = {r["label"]: round(r["score"], 4) for r in results}
        top = max(results, key=lambda r: r["score"])
        return EmotionResult(
            label=top["label"],
            confidence=round(top["score"], 4),
            distribution=distribution,
        )

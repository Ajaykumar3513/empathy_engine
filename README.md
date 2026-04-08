# The Empathy Engine

**Author:** Velpula Ajay Kumar

A service that dynamically modulates the vocal characteristics of synthesized speech based on the detected emotion of the source text. It bridges the gap between flat, robotic TTS and human-like expressive delivery by analyzing sentiment, mapping it to vocal parameters, and generating audio that sounds emotionally appropriate.

---

## Table of Contents

1. [Features](#features)
2. [Tech Stack](#tech-stack)
3. [How It Works](#how-it-works)
4. [Prerequisites](#prerequisites)
5. [Installation & Setup](#installation--setup)
6. [Running the Application](#running-the-application)
7. [Usage](#usage)
8. [Design Choices](#design-choices)
9. [Project Structure](#project-structure)
10. [Sample Test Inputs](#sample-test-inputs)
11. [Troubleshooting](#troubleshooting)

---

## Features

- **7-Emotion Detection** -- Uses a HuggingFace transformer model (`j-hartmann/emotion-english-distilroberta-base`) to classify text into anger, disgust, fear, joy, neutral, sadness, or surprise.
- **Non-Linear Intensity Scaling** -- A power-curve amplification scales vocal modulation by the model's confidence score, so "This is good" sounds mildly upbeat while "THIS IS THE BEST NEWS EVER!" sounds dramatically enthusiastic.
- **Emotion-Matched Voices** -- Selects different Microsoft neural voices per emotion (e.g., a deeper male voice for anger, a softer female voice for sadness) for more natural emotional expression.
- **Three Vocal Parameters** -- Programmatically adjusts rate (speed), pitch (tonal height), and volume (amplitude) of the synthesized speech.
- **High-Quality Neural TTS** -- Powered by `edge-tts` (Microsoft Edge neural voices), producing natural-sounding `.mp3` output with no API key required.
- **SSML Prosody Control** -- Uses Speech Synthesis Markup Language prosody attributes for fine-grained vocal control.
- **Interactive Web UI** -- A dark-themed single-page app with a text input area, real-time emotion breakdown chart with color-coded bars, vocal parameter display cards, and an embedded audio player.
- **REST API** -- A `POST /synthesize` endpoint for programmatic access, with auto-generated Swagger docs at `/docs`.
- **No API Keys Required** -- The entire application runs without any paid or free API keys. The emotion model downloads once from HuggingFace (free, no account needed), and edge-tts uses Microsoft's free TTS service.

---

## Tech Stack

| Component            | Technology                                               |
|----------------------|----------------------------------------------------------|
| Language             | Python 3.10+                                             |
| Emotion Detection    | HuggingFace Transformers (`distilroberta-base`)          |
| Text-to-Speech       | `edge-tts` (Microsoft Edge Neural Voices)                |
| Web Framework        | FastAPI + Uvicorn                                        |
| Frontend             | HTML5, CSS3, Vanilla JavaScript                          |
| Templating           | Jinja2                                                   |

---

## How It Works

The Empathy Engine processes text through a 4-step pipeline:

1. **Input** -- User types text into the web UI or sends it via the REST API.
2. **Emotion Detection** -- The text is analyzed by a pre-trained DistilRoBERTa transformer model that classifies it into one of 7 emotions and returns confidence scores for each.
3. **Voice Mapping** -- The detected emotion and its confidence score are used to calculate vocal parameter adjustments (rate, pitch, volume) using a non-linear amplification curve. A neural voice best suited for the emotion is selected.
4. **Audio Synthesis** -- The text is spoken by `edge-tts` using the selected voice and adjusted prosody parameters, producing an `.mp3` file that is served back to the user.

The result: the same text sounds upbeat when classified as joy, somber when classified as sadness, and firm when classified as anger.

---

## Prerequisites

Before you begin, ensure you have the following:

- **Python 3.10 or later** -- [Download Python](https://www.python.org/downloads/)
  - During installation, make sure to check **"Add Python to PATH"**
- **pip** -- Comes bundled with Python (verify with `pip --version`)
- **An internet connection** -- Required for:
  - Downloading Python packages during setup
  - First-time HuggingFace model download (~330 MB, cached after first run)
  - `edge-tts` audio synthesis (connects to Microsoft's TTS service at runtime)

> **No API keys or accounts are required.** The emotion model downloads freely from HuggingFace, and edge-tts uses Microsoft's public TTS service.

---

## Installation & Setup

Follow these steps exactly to get the project running on your machine.

### Step 1: Download or clone the project

```bash
# If using git
git clone <repository-url>

# Then navigate into the project folder
cd empathy-engine
```

### Step 2: Create a virtual environment

```bash
python -m venv venv
```

### Step 3: Activate the virtual environment

**Windows (PowerShell):**
```powershell
venv\Scripts\Activate.ps1
```

> If you get an execution policy error, run: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`

**Windows (Command Prompt):**
```cmd
venv\Scripts\activate.bat
```

**macOS / Linux:**
```bash
source venv/bin/activate
```

You should see `(venv)` appear at the beginning of your terminal prompt, confirming the virtual environment is active.

### Step 4: Install dependencies

```bash
pip install -r requirements.txt
```

This installs the following packages:

| Package            | Purpose                                                         |
|--------------------|-----------------------------------------------------------------|
| `fastapi`          | Web framework for the API and UI                                |
| `uvicorn`          | ASGI server to run FastAPI                                      |
| `edge-tts`         | Microsoft Edge neural text-to-speech engine (free, no API key)  |
| `transformers`     | HuggingFace library for loading the emotion detection model     |
| `torch`            | PyTorch backend required by the transformer model               |
| `jinja2`           | HTML templating for the web interface                           |
| `python-multipart` | Form data parsing for FastAPI                                   |
| `aiofiles`         | Async file serving for static audio assets                      |

> **Note:** The first run will automatically download the emotion classification model (~330 MB) from HuggingFace. This is a one-time download -- the model is cached locally in `~/.cache/huggingface/` and won't be downloaded again on subsequent runs.

> **Note:** Installing `torch` (PyTorch) may take several minutes as it is a large package (~2 GB). This is normal.

---

## Running the Application

From the `empathy-engine/` directory with the virtual environment activated:

```bash
python -m uvicorn app.main:app --reload --port 8000
```

On first startup, you will see the model downloading and loading:

```
Loading weights: 100%|##########| 105/105 [00:00<00:00, 42724.28it/s]
INFO:     Application startup complete.
```

Wait until you see `Application startup complete.`, then open your browser to:

- **Web UI:** [http://localhost:8000](http://localhost:8000)
- **API Docs (Swagger):** [http://localhost:8000/docs](http://localhost:8000/docs)

To stop the server, press `Ctrl+C` in the terminal.

---

## Usage

### Web Interface

1. Open [http://localhost:8000](http://localhost:8000) in your browser.
2. Type or paste any text into the text area.
3. Click **"Synthesize Speech"** (or press `Ctrl+Enter`).
4. The result card appears showing:
   - **Emotion badge** -- The detected emotion with a color-coded label.
   - **Confidence bar** -- How confident the model is in its classification.
   - **Vocal parameters** -- The rate, pitch, and volume adjustments applied.
   - **Emotion distribution** -- A breakdown bar chart showing probabilities for all 7 emotions.
   - **Audio player** -- An embedded player to listen to the synthesized speech.
5. Try different sentences to hear how the voice changes with each emotion.

### REST API

Send a POST request to `/synthesize`:

```bash
curl -X POST http://localhost:8000/synthesize \
  -H "Content-Type: application/json" \
  -d '{"text": "I just got the promotion! This is incredible!"}'
```

**Response:**

```json
{
  "emotion": "joy",
  "confidence": 0.9712,
  "distribution": {
    "joy": 0.9712,
    "surprise": 0.0153,
    "neutral": 0.0078,
    "anger": 0.0021,
    "fear": 0.0018,
    "sadness": 0.0012,
    "disgust": 0.0006
  },
  "vocal_params": {
    "rate": "+29%",
    "pitch": "+39Hz",
    "volume": "+19%"
  },
  "audio_url": "/static/audio/<generated-filename>.mp3"
}
```

The generated audio file can be played by accessing the returned `audio_url` path (e.g., `http://localhost:8000/static/audio/<filename>.mp3`).

---

## Design Choices

### Why HuggingFace Transformers over TextBlob/VADER?

TextBlob and VADER only provide sentiment polarity (positive / negative / neutral). The challenge requires at least three distinct emotional categories with clear voice mapping. We chose `j-hartmann/emotion-english-distilroberta-base` because it classifies into **7 distinct emotions** (anger, disgust, fear, joy, neutral, sadness, surprise) and returns per-class confidence scores, enabling both granular categorization and intensity-based modulation.

### Emotion-to-Voice Mapping

Each emotion has a dedicated profile defining the maximum adjustment to three prosody attributes at full confidence, along with a neural voice best suited for that emotion:

| Emotion   | Rate   | Pitch   | Volume  | Voice              | Rationale                        |
|-----------|--------|---------|---------|--------------------|----------------------------------|
| Joy       | +30%   | +40 Hz  | +20%    | JennyNeural        | Bright, warm, energetic          |
| Anger     | +20%   | -20 Hz  | +40%    | GuyNeural          | Deeper voice adds weight, louder |
| Sadness   | -35%   | -40 Hz  | -25%    | AriaNeural         | Softer, slower, empathetic       |
| Fear      | +30%   | +25 Hz  | -20%    | JennyNeural        | Rushed, higher pitch, subdued    |
| Surprise  | +20%   | +50 Hz  | +25%    | JennyNeural        | Quick, high-pitched, emphatic    |
| Disgust   | -15%   | -25 Hz  | +15%    | GuyNeural          | Slower, lower, firm              |
| Neutral   | 0      | 0       | 0       | JennyNeural        | Natural baseline delivery        |

### Intensity Scaling (Non-Linear)

Rather than scaling linearly (where 60% confidence gives a barely noticeable 60% effect), we use a **power curve** (`confidence^0.55`) that amplifies moderate emotions:

| Confidence | Linear Scale | Our Amplified Scale |
|------------|-------------|---------------------|
| 30%        | 30%         | **52%**             |
| 60%        | 60%         | **74%**             |
| 80%        | 80%         | **88%**             |
| 95%        | 95%         | **97%**             |

This ensures that even moderately detected emotions produce a clearly audible difference from the neutral baseline. For example, "I got promoted" detected as joy at 60% confidence would produce rate +22%, pitch +30Hz, volume +15% -- clearly audible rather than a barely perceptible +15%, +18Hz, +9% with linear scaling.

### Why edge-tts?

`edge-tts` was chosen over `pyttsx3` for significantly better voice quality (neural network-based synthesis) while remaining **completely free** and requiring **no API key**. It supports prosody control via rate, pitch, and volume parameters, outputs high-quality `.mp3` files directly, and offers multiple neural voices (JennyNeural, GuyNeural, AriaNeural) that we match to different emotions.

### Why FastAPI?

FastAPI provides async request handling (important since TTS synthesis is I/O-bound), automatic request validation via Pydantic models, and auto-generated Swagger documentation at `/docs` for easy API exploration and testing.

---

## Project Structure

```
empathy-engine/
  app/
    __init__.py              # Package marker
    main.py                  # FastAPI application, routes, and request handling
    emotion_detector.py      # HuggingFace emotion classification (7 emotions)
    voice_mapper.py          # Emotion-to-prosody mapping with intensity scaling
    tts_engine.py            # edge-tts audio synthesis with emotion-matched voices
    templates/
      index.html             # Web UI (dark-themed, single-page app)
  static/
    audio/                   # Generated audio files (created at runtime)
  requirements.txt           # Python dependencies
  README.md                  # This file
```

### Module Descriptions

| Module                | What it does |
|-----------------------|--------------|
| `emotion_detector.py` | Loads the `distilroberta-base` model via HuggingFace `pipeline()`. Accepts text, returns the top emotion label, confidence score, and full 7-class probability distribution. |
| `voice_mapper.py`     | Defines emotion profiles with max deltas for rate/pitch/volume and a matching neural voice. Applies the non-linear amplification curve to scale adjustments by confidence. |
| `tts_engine.py`       | Wraps `edge_tts.Communicate()` to synthesize speech with the given text, voice, and prosody parameters. Saves output as `.mp3`. |
| `main.py`             | FastAPI app wiring everything together. `GET /` serves the web UI, `POST /synthesize` runs the full pipeline and returns JSON with emotion data + audio URL. |
| `index.html`          | Single-page dark-themed UI with textarea, submit button, emotion badge, confidence bar, rate/pitch/volume cards, emotion distribution chart, and embedded audio player. |

---

## Sample Test Inputs

Try these sentences to hear how different emotions affect the voice. Each group goes from mild to intense:

### Joy
| Intensity | Text |
|-----------|------|
| Mild      | "That's nice, thank you." |
| Medium    | "I just got promoted! This is the best day of my life!" |
| Strong    | "I can feel it when your heart sings, because it makes my heart sing too" |

### Anger
| Intensity | Text |
|-----------|------|
| Mild      | "That sounds incredibly annoying" |
| Medium    | "This is completely unacceptable! I've been waiting for three hours!" |
| Strong    | "I am DONE with your excuses! Fix this right now or I'm leaving forever!" |

### Sadness
| Intensity | Text |
|-----------|------|
| Mild      | "I didn't get the job." |
| Medium    | "I lost my best friend today. The world feels so empty without them." |
| Strong    | "Everything I worked for is gone. I don't know how to keep going anymore." |

### Surprise
| Intensity | Text |
|-----------|------|
| Mild      | "Oh, I didn't expect that." |
| Medium    | "Wait, what?! You're telling me I won the lottery?!" |
| Strong    | "No way! I can't believe you're actually here! This is the last thing I expected!" |

### Fear
| Intensity | Text |
|-----------|------|
| Mild      | "I'm a little worried about tomorrow." |
| Medium    | "Something is wrong. I hear footsteps but no one is supposed to be here." |
| Strong    | "Please help me, I'm trapped and I don't know what to do! Someone is coming!" |

### Disgust
| Intensity | Text |
|-----------|------|
| Mild      | "That doesn't look very appetizing." |
| Medium    | "This is revolting. I can't believe anyone would think this is acceptable." |
| Strong    | "That is the most disgusting thing I have ever seen, I feel sick just thinking about it." |

### Neutral
| Text |
|------|
| "The meeting is scheduled for 3pm tomorrow." |
| "Please send the report to the finance department by end of day." |

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| `uvicorn` not recognized | Use `python -m uvicorn` instead of bare `uvicorn` |
| Model download is slow | The emotion model (~330 MB) downloads once on first run. Ensure stable internet. |
| `torch` installation fails | Try: `pip install torch --index-url https://download.pytorch.org/whl/cpu` for CPU-only |
| Audio speaks wrong words | Ensure you are running the latest code (this was a bug fixed by passing text directly to edge-tts instead of SSML) |
| Port 8000 already in use | Change the port: `python -m uvicorn app.main:app --reload --port 8002` |
| PowerShell execution policy error | Run: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser` |
| `Application startup` takes long | First startup loads the transformer model into memory. Subsequent requests are fast. |

---

*Built with Python, HuggingFace Transformers, edge-tts, and FastAPI.*

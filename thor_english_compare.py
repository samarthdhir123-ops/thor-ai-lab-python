
import gc
import json
from pathlib import Path

import sounddevice as sd
from vosk import Model, KaldiRecognizer

MODEL_DIR = Path(r"D:\THOR_AI_LAB\models")
SAMPLE_RATE = 16000
MIC_DEVICE = 1
RECORD_SECONDS = 8

MODELS = [
    ("Indian English", "vosk-model-small-en-in-0.4"),
    ("US English", "vosk-model-small-en-us-0.15"),
]


def record_audio():
    print("\nTHOR: Speak clearly after recording starts.")

    audio = sd.rec(
        int(RECORD_SECONDS * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="int16",
        device=MIC_DEVICE
    )

    sd.wait()
    print("Recording complete!")

    return audio.tobytes()


def recognise_audio(audio_bytes, model_name):
    model_path = MODEL_DIR / model_name

    if not model_path.is_dir():
        raise FileNotFoundError(f"Model missing: {model_path}")

    model = None
    recognizer = None

    try:
        print(f"\nLoading {model_name}...")

        model = Model(str(model_path))
        recognizer = KaldiRecognizer(model, SAMPLE_RATE)

        for position in range(0, len(audio_bytes), 4000):
            chunk = audio_bytes[position:position + 4000]
            recognizer.AcceptWaveform(chunk)

        result = json.loads(recognizer.FinalResult())
        return result.get("text", "").strip()

    finally:
        recognizer = None
        model = None
        gc.collect()


def main():
    print("=" * 45)
    print("   THOR — ENGLISH MODEL COMPARISON")
    print("=" * 45)

    input("\nPress Enter when you are ready to record...")

    audio_bytes = record_audio()

    sentence_one = recognise_audio(
        audio_bytes,
        MODELS[0][1]
    )

    sentence_two = recognise_audio(
        audio_bytes,
        MODELS[1][1]
    )

    print("\n" + "=" * 45)
    print("             RESULTS")
    print("=" * 45)

    print("\nIndian English model:")
    print(sentence_one or "No speech detected.")

    print("\nUS English model:")
    print(sentence_two or "No speech detected.")

    print("\nCompare both results and choose the better one.")


if __name__ == "__main__":
    main()


import gc
import json
from pathlib import Path

import sounddevice as sd
from vosk import Model, KaldiRecognizer

# Model locations
MODEL_DIR = Path(r"D:\THOR_AI_LAB\models")

MODELS = {
    "1": (
        "English",
        MODEL_DIR / "vosk-model-small-en-in-0.4"
    ),
    "2": (
        "Hindi",
        MODEL_DIR / "vosk-model-small-hi-0.22"
    ),
}

# Hardware configuration
SAMPLE_RATE = 16000
MIC_DEVICE = 1
RECORD_SECONDS = 6


def record_audio():
    print("\nTHOR: Speak now!")
    print(f"Recording for {RECORD_SECONDS} seconds...")

    audio = sd.rec(
        int(RECORD_SECONDS * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="int16",
        device=MIC_DEVICE
    )

    sd.wait()

    print("THOR: Recording complete!")
    return audio.tobytes()


def transcribe(audio_bytes, language):
    name, model_path = MODELS[language]

    if not model_path.is_dir():
        raise FileNotFoundError(f"Model not found: {model_path}")

    print(f"\nLoading {name} model...")

    model = None
    recognizer = None

    try:
        model = Model(str(model_path))
        recognizer = KaldiRecognizer(model, SAMPLE_RATE)

        for position in range(0, len(audio_bytes), 4000):
            chunk = audio_bytes[position:position + 4000]
            recognizer.AcceptWaveform(chunk)

        result = json.loads(recognizer.FinalResult())
        return result.get("text", "").strip()

    finally:
        del recognizer
        del model
        gc.collect()


def main():
    print("=" * 42)
    print("       THOR AI — MICROPHONE TEST")
    print("=" * 42)

    print("""
Choose your language:

1. English (Indian English)
2. Hindi
3. Hinglish (experimental)

Press 0 to exit.
""")

    choice = input("Select language: ").strip()

    if choice == "0":
        return

    if choice not in ["1", "2", "3"]:
        print("Invalid selection.")
        return

    try:
        audio_bytes = record_audio()

        if choice in ["1", "2"]:
            transcript = transcribe(audio_bytes, choice)
            print("\nTHOR HEARD:", transcript or "No speech detected.")

        else:
            print("\nHinglish mode: testing both language models.")

            english_text = transcribe(audio_bytes, "1")
            hindi_text = transcribe(audio_bytes, "2")

            print("\nEnglish model heard:")
            print(english_text or "No speech detected.")

            print("\nHindi model heard:")
            print(hindi_text or "No speech detected.")

            print("\nTHOR: Compare both transcripts.")
            print("Hinglish recognition is experimental.")

    except Exception as error:
        print("\nMicrophone error:", type(error).__name__)
        print(error)


if __name__ == "__main__":
    main()

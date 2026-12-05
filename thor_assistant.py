
import os
from dotenv import load_dotenv
from openai import OpenAI

# Load API key securely from .env
load_dotenv(override=True)

api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    print("API key not found. Check your .env file.")
    raise SystemExit(1)

client = OpenAI(api_key=api_key)

print("=" * 40)
print("       THOR AI ASSISTANT v1.0")
print("=" * 40)

question = input("\nYou: ").strip()

if not question:
    print("Please enter a question.")
    raise SystemExit(0)

try:
    response = client.responses.create(
        model="gpt-6-luna",
        input=question
    )

    print("\nTHOR:")
    print(response.output_text)

except Exception as error:
    print(f"\nError type: {type(error).__name__}")
    print(f"HTTP status: {getattr(error, 'status_code', None)}")
    print(f"Error code: {getattr(error, 'code', None)}")
    print(f"Error message: {getattr(error, 'message', 'Not available')}")

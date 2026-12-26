
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
model = os.getenv("GEMINI_MODEL")

print("API key loaded:", bool(api_key))
print("Model:", model)

if not api_key:
    raise ValueError("API key not found in .env")

client = genai.Client(
    api_key=api_key,
    http_options=types.HttpOptions(
        timeout=20000,
        retry_options=types.HttpRetryOptions(
            attempts=4,
            initial_delay=1,
            max_delay=8,
            http_status_codes=[503],
        ),
    ),
)

try:
    print("\nSending request to Gemini...", flush=True)

    response = client.models.generate_content(
        model=model,
        contents="Say hello in one sentence."
    )

    print("\nSUCCESS!")
    print(response.text)

except Exception as e:
    print("\nGEMINI ERROR:")
    print(type(e).__name__)
    print(str(e))

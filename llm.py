
import time

from google.genai import types
from google.genai import errors

from config import client, MODEL


def generate_text(
    prompt: str,
    system_instruction: str = None,
    max_retries: int = 3
) -> str:

    config = None

    if system_instruction:
        config = types.GenerateContentConfig(
            system_instruction=system_instruction,
            thinking_config=types.ThinkingConfig(
                thinking_level="LOW"
            )
        )

    for attempt in range(max_retries):
        try:
            response = client.models.generate_content(
                model=MODEL,
                contents=prompt,
                config=config
            )

            if not response.text:
                raise ValueError("Gemini returned an empty response.")

            return response.text

        except errors.APIError as error:

            if error.code not in (429, 500, 502, 503, 504):
                raise RuntimeError(
                    f"Gemini API error: {error}"
                ) from error

            if attempt == max_retries - 1:
                raise RuntimeError(
                    f"Gemini failed after {max_retries} attempts: {error}"
                ) from error

            wait_time = 2 ** attempt

            print(
                f"Temporary Gemini error. "
                f"Retrying in {wait_time} seconds..."
            )

            time.sleep(wait_time)

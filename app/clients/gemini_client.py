import logging
import random
import time

from google import genai
from google.genai import errors, types
from pydantic import BaseModel

from app.core.config import Settings

log = logging.getLogger(__name__)


class GeminiClient:
    def __init__(self, settings: Settings):
        self.settings = settings
        self._client = None

    def generate(self, prompt: str, schema: type[BaseModel]) -> BaseModel:
        if (
            not self.settings.gemini_api_key
            or self.settings.gemini_api_key == "replace-with-your-key"
        ):
            raise RuntimeError("GEMINI_API_KEY is not configured")

        if self._client is None:
            self._client = genai.Client(api_key=self.settings.gemini_api_key)

        max_attempts = 3

        for attempt in range(max_attempts):
            try:
                response = self._client.models.generate_content(
                    model=self.settings.gemini_model,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        response_schema=schema,
                        temperature=0.3,
                    ),
                )

                if isinstance(response.parsed, schema):
                    return response.parsed

                if not response.text:
                    raise ValueError("Empty response from Gemini")

                return schema.model_validate_json(response.text)

            except errors.ServerError as e:
                if e.code not in (500, 503):
                    raise

                if attempt == max_attempts - 1:
                    log.error(
                        "Gemini unavailable after %s attempts",
                        max_attempts,
                    )
                    raise

                delay = min(2**attempt, 8) + random.uniform(0, 0.5)

                log.warning(
                    "Gemini temporarily unavailable. Retry attempt %s of %s",
                    attempt + 1,
                    max_attempts,
                )

                time.sleep(delay)

        raise RuntimeError("Gemini request failed")

    def close(self):
        if self._client is not None:
            self._client.close()
            self._client = None

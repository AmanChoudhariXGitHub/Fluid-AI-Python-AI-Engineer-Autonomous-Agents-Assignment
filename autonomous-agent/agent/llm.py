"""Groq LLM wrapper with retry and fallback logic."""

import json
import logging
import re
import time
from typing import Optional
from groq import Groq, RateLimitError, APITimeoutError, APIError

logger = logging.getLogger(__name__)

# Model fallback order
MODELS = [
    "llama-3.3-70b-versatile",
    "llama-3.1-70b-versatile",
    "llama-3.1-8b-instant",
    "gemma2-9b-it",
]

MAX_RETRIES = 3
INITIAL_BACKOFF = 1  # seconds
MAX_BACKOFF = 10  # seconds


class GroqLLM:
    """Wrapper for Groq API with automatic retry and fallback logic."""

    def __init__(self, api_key: str):
        self.client = Groq(api_key=api_key)
        self.current_model_idx = 0

    def _get_next_model(self) -> str:
        """Get next available model in fallback order."""
        model = MODELS[self.current_model_idx]
        logger.info(f"Using model: {model}")
        return model

    def _fallback_model(self):
        """Move to next model in fallback order."""
        if self.current_model_idx < len(MODELS) - 1:
            self.current_model_idx += 1
            logger.warning(
                f"Falling back to model: {MODELS[self.current_model_idx]}"
            )
            return True
        return False

    def call(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        json_mode: bool = False,
        temperature: float = 0.7,
    ) -> str:
        """
        Call Groq API with retry and fallback logic.

        Args:
            prompt: The user prompt
            system_prompt: Optional system prompt
            json_mode: Whether to expect JSON output
            temperature: Model temperature (0-1)

        Returns:
            Model response as string
        """
        retry_count = 0
        backoff = INITIAL_BACKOFF

        while True:
            try:
                model = self._get_next_model()

                messages = []
                if system_prompt:
                    messages.append({"role": "system", "content": system_prompt})
                messages.append({"role": "user", "content": prompt})

                response_format = None
                if json_mode:
                    response_format = {"type": "json_object"}

                response = self.client.chat.completions.create(
                    model=model,
                    messages=messages,
                    temperature=temperature,
                    response_format=response_format,
                    max_tokens=4096,
                )

                self.current_model_idx = 0  # Reset on success
                return response.choices[0].message.content

            except (RateLimitError, APITimeoutError) as e:
                logger.warning(f"Rate limit or timeout error: {str(e)}")
                retry_count += 1

                if retry_count >= MAX_RETRIES:
                    if self._fallback_model():
                        retry_count = 0
                        backoff = INITIAL_BACKOFF
                        continue
                    else:
                        logger.error("All models exhausted")
                        raise

                wait_time = min(backoff, MAX_BACKOFF)
                logger.info(f"Retrying in {wait_time}s... (attempt {retry_count})")
                time.sleep(wait_time)
                backoff *= 2

            except APIError as e:
                logger.error(f"API error: {str(e)}")
                if self._fallback_model():
                    retry_count = 0
                    backoff = INITIAL_BACKOFF
                    continue
                else:
                    raise

    def parse_json(self, response: str) -> dict:
        """Safely parse JSON response from the LLM."""
        if not response:
            raise ValueError("Empty JSON response from model")

        response_text = str(response).strip()

        if response_text.startswith("```"):
            response_text = re.sub(r"^```(?:json)?\s*", "", response_text)
            response_text = re.sub(r"\s*```$", "", response_text).strip()

        try:
            return json.loads(response_text)
        except json.JSONDecodeError as e:
            match = re.search(r"\{.*\}", response_text, re.DOTALL)
            if match:
                try:
                    return json.loads(match.group(0))
                except json.JSONDecodeError:
                    pass

            logger.error(f"Failed to parse JSON: {e}")
            raise ValueError(f"Invalid JSON response: {response}")

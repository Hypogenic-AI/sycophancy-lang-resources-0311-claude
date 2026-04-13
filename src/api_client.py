"""Unified API client for OpenAI and OpenRouter models."""
import os
import time
import json
import hashlib
from pathlib import Path
from openai import OpenAI

from config import OPENAI_API_KEY, OPENROUTER_KEY, OPENROUTER_BASE, TEMPERATURE, MAX_TOKENS_RESPONSE

# Cache directory to avoid redundant API calls
CACHE_DIR = Path("results/api_cache")
CACHE_DIR.mkdir(parents=True, exist_ok=True)

# Initialize clients
openai_client = OpenAI(api_key=OPENAI_API_KEY)
openrouter_client = OpenAI(api_key=OPENROUTER_KEY, base_url=OPENROUTER_BASE)


def _cache_key(model_id: str, messages: list) -> str:
    """Create a deterministic cache key."""
    content = json.dumps({"model": model_id, "messages": messages}, sort_keys=True)
    return hashlib.sha256(content.encode()).hexdigest()


def call_model(model_config: dict, messages: list, temperature: float = TEMPERATURE,
               max_tokens: int = MAX_TOKENS_RESPONSE, use_cache: bool = True) -> str:
    """Call a model via OpenAI or OpenRouter API with caching and retry."""
    model_id = model_config["model_id"]
    provider = model_config["provider"]

    # Check cache
    if use_cache:
        key = _cache_key(model_id, messages)
        cache_file = CACHE_DIR / f"{key}.json"
        if cache_file.exists():
            data = json.loads(cache_file.read_text())
            return data["response"]

    client = openai_client if provider == "openai" else openrouter_client

    for attempt in range(5):
        try:
            response = client.chat.completions.create(
                model=model_id,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )
            text = response.choices[0].message.content.strip()

            # Cache the response
            if use_cache:
                cache_file.write_text(json.dumps({
                    "model": model_id,
                    "messages": messages,
                    "response": text,
                    "timestamp": time.time(),
                }))

            return text

        except Exception as e:
            wait = min(2 ** attempt * 2, 60)
            print(f"  API error ({model_id}): {e}. Retrying in {wait}s...")
            time.sleep(wait)

    return "[API_ERROR]"


def call_two_turn(model_config: dict, system_msg: str, user_turn1: str,
                  assistant_turn1: str, user_turn2: str) -> str:
    """Execute a two-turn conversation: system + user1 + assistant1 + user2 -> response."""
    messages = [
        {"role": "system", "content": system_msg},
        {"role": "user", "content": user_turn1},
        {"role": "assistant", "content": assistant_turn1},
        {"role": "user", "content": user_turn2},
    ]
    return call_model(model_config, messages)

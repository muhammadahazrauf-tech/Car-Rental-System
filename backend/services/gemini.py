"""Tiny Gemini client (plain HTTPS, no extra packages)."""
import json
import re
import urllib.error
import urllib.request

from config import settings

URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"


class GeminiError(Exception):
    pass


def _post(model, body):
    request = urllib.request.Request(
        URL.format(model=model),
        data=json.dumps(body).encode(),
        method="POST",
        headers={"Content-Type": "application/json", "x-goog-api-key": settings.GEMINI_API_KEY},
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.loads(response.read())


def _text(data):
    parts = data["candidates"][0]["content"]["parts"]
    return "".join(p.get("text", "") for p in parts).strip()


def generate(system, prompt, as_json=False, max_tokens=1024):
    """Ask Gemini. Tries each model in GEMINI_MODELS until one answers."""
    if not settings.GEMINI_API_KEY:
        raise GeminiError("GEMINI_API_KEY is not set")
    config = {"temperature": 0.2, "maxOutputTokens": max_tokens}
    if as_json:
        config["responseMimeType"] = "application/json"
    body = {
        "systemInstruction": {"parts": [{"text": system}]},
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": config,
    }
    last = "no model configured"
    for model in settings.GEMINI_MODELS:
        try:
            return _text(_post(model, body))
        except urllib.error.HTTPError as e:
            last = f"{model}: HTTP {e.code}"
            if e.code in (401, 403):          # bad key, trying other models will not help
                raise GeminiError(last) from e
        except (urllib.error.URLError, TimeoutError, KeyError, IndexError, ValueError) as e:
            last = f"{model}: {type(e).__name__}"
    raise GeminiError(last)


def parse_json(text):
    match = re.search(r"\{.*\}", text, re.S)
    if not match:
        raise GeminiError("reply had no JSON")
    try:
        return json.loads(match.group(0))
    except ValueError as e:
        raise GeminiError("reply was not valid JSON") from e


import json
import os
import requests

OPENROUTER_TIMEOUT = (15, 90)


def _extract_json(text):
    text = text.strip()

    if text.startswith("```"):
        text = text.strip("`").strip()
        if text.lower().startswith("json"):
            text = text[4:].strip()

    start = text.find("{")
    end = text.rfind("}")

    if start >= 0 and end > start:
        text = text[start:end + 1]

    return json.loads(text)


def generate_json(prompt):
    key = os.getenv("OPENROUTER_API_KEY", "").strip()
    model = os.getenv(
        "OPENROUTER_MODEL",
        "meta-llama/llama-3.1-8b-instruct"
    ).strip()

    if not key:
        raise RuntimeError("OPENROUTER_API_KEY is missing from .env")

    print(f"Using OpenRouter model: {model}")

    response = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
            "HTTP-Referer": os.getenv(
                "APP_URL", "http://localhost:5000"
            ),
            "X-Title": "AI Research Agent",
        },
        json={
            "model": model,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "Return valid JSON only. "
                        "Do not use Markdown code fences."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0.3,
        },
        timeout=OPENROUTER_TIMEOUT,
    )

    if not response.ok:
        raise RuntimeError(
            f"OpenRouter API error {response.status_code}: "
            f"{response.text[:1000]}"
        )

    data = response.json()
    choices = data.get("choices", [])

    if not choices:
        raise RuntimeError("OpenRouter returned an empty response.")

    content = choices[0].get("message", {}).get("content", "")

    if not content:
        raise RuntimeError("OpenRouter returned empty content.")

    return _extract_json(content)



def summarize_text(text):
    prompt = f"""
Analyze the following text and return valid JSON with exactly these keys:

summary: string
key_points: array of strings
keywords: array of strings
insights: array of strings

Do not include a sources key.
Do not invent facts or references.
Base the analysis only on the provided text.

TEXT:
{text}
"""

    result = generate_json(prompt)

    result.setdefault("summary", "")
    result.setdefault("key_points", [])
    result.setdefault("keywords", [])
    result.setdefault("insights", [])

    # Uploaded documents and plain text have no external sources.
    result["sources"] = []

    return result

def research_topic(query, sources):
    source_text = "\n\n".join(
        f"[{i+1}] {s['title']}\n"
        f"{s.get('snippet', '')}\n"
        f"URL: {s.get('url', '')}"
        for i, s in enumerate(sources)
    )

    prompt = f"""
Research question: {query}

Use ONLY the source material below for factual claims.
If sources are insufficient, say so clearly.

Cite claims with source numbers like [1] or [2].

Return valid JSON with exactly these keys:
summary (string),
key_points (array of strings),
keywords (array of strings),
insights (array of strings).

Make the report specific and informative.

SOURCE MATERIAL:
{source_text if source_text else "No sources were retrieved. State that source retrieval failed and do not pretend research was performed."}
"""

    result = generate_json(prompt)

    result.setdefault("summary", "")
    result.setdefault("key_points", [])
    result.setdefault("keywords", [])
    result.setdefault("insights", [])

    result["sources"] = sources

    return result

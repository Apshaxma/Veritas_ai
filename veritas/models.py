import os

import httpx
from google import genai
from google.genai import types

from .schema import Schema, ShortList


class Queries(Schema):
    queries: ShortList


async def suggestions(provider, objective):
    prompt = (
        "Return up to four concise research search queries as JSON with a queries array. Question: "
        + objective[:400]
    )
    if provider == "ollama":
        async with httpx.AsyncClient(timeout=10, trust_env=False) as client:
            res = await client.post(
                "http://127.0.0.1:11434/api/generate",
                json=dict(
                    model=os.environ["OLLAMA_MODEL"],
                    prompt=prompt,
                    stream=False,
                    format=Queries.model_json_schema(),
                    options={"num_predict": 200, "num_ctx": 2048},
                ),
            )
            res.raise_for_status()
            data = res.json()
            return Queries.model_validate_json(data["response"]).queries, (
                data["eval_count"] + data["prompt_eval_count"]
                if "eval_count" in data and "prompt_eval_count" in data
                else None
            )
    async with genai.Client(
        api_key=os.environ["GOOGLE_API_KEY"],
        http_options=types.HttpOptions(
            timeout=10000, retry_options=types.HttpRetryOptions(attempts=1)
        ),
    ).aio as client:
        result = await client.models.generate_content(
            model=os.environ["GEMINI_MODEL"],
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=Queries,
                max_output_tokens=200,
            ),
        )
        return (
            Queries.model_validate_json(result.text or "").queries,
            result.usage_metadata.total_token_count if result.usage_metadata else None,
        )

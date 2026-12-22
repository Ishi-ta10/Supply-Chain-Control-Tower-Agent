from __future__ import annotations

import json
import os

from fastapi import HTTPException
from openai import OpenAI  # pyright: ignore[reportMissingImports]

def _parse_json_payload(content: str) -> dict:
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        start_index = content.find("{")
        end_index = content.rfind("}")
        if start_index != -1 and end_index != -1 and end_index > start_index:
            return json.loads(content[start_index : end_index + 1])
        raise


def generate_recommendations(context: dict, root_cause: dict) -> dict:
    api_key = os.getenv("OPENAI_API_KEY")
    base_url = os.getenv("OPENAI_BASE_URL")
    model = os.getenv("OPENAI_CHAT_MODEL", "qwen-3.6-27b")

    if not api_key:
        raise HTTPException(status_code=500, detail="OPENAI_API_KEY is not configured")

    client = OpenAI(api_key=api_key, base_url=base_url)
    prompt_context = {
        "request": context.get("request_context", {}),
        "excel_context": context.get("excel_context", {}),
        "root_cause": root_cause,
    }

    system_prompt = (
        "You are the Recommendation Agent in a Microsoft Agentic Framework workflow for supply chain investigations. "
        "Return only JSON with keys recommendations and priority. "
        "recommendations must be a JSON array of exactly two concise action strings."
    )

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": json.dumps(prompt_context, ensure_ascii=False, default=str)},
        ],
        temperature=0.2,
        response_format={"type": "json_object"},
    )

    content = response.choices[0].message.content or "{}"
    payload = _parse_json_payload(content)
    recommendations = payload.get("recommendations", [])
    if not isinstance(recommendations, list):
        recommendations = [str(recommendations)]

    return {
        "status": "recommendations_generated",
        "recommendations": [str(item) for item in recommendations[:2]],
        "priority": str(payload.get("priority", "high")),
        "trigger": root_cause.get("root_cause", "unknown"),
    }

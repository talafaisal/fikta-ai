from __future__ import annotations
from typing import Any, Dict, List, Tuple
import json
import pandas as pd
import asyncio
from groq import AsyncGroq
from backend.config.settings import settings


SCHEMA_SYSTEM = """
You are a schema planner for synthetic datasets.

OUTPUT FORMAT (strict):
Return ONLY a single valid JSON object with a "columns" key.

"columns": A JSON object where keys are column names, and values are type specifications. Each column must include a "type" field.
Accepted types:
- "string"
- "integer"
- "float"
- "boolean"
- "date" (ISO 8601 format: YYYY-MM-DD)
- "choice" (must include "options" array)
- "regex" (must include "pattern")
- "paragraph"
- "email"
- "phone"

Rules:
- Pick column names relevant to the prompt domain.
- No "rows" in this step. Just schema.
- Output MUST be valid JSON, no markdown, no explanation.
"""

DATA_SYSTEM = """
You are a data generator for synthetic datasets.

OUTPUT FORMAT (strict):
Return ONLY a single valid JSON object with a "rows" key.

"rows": An array of row objects. Each object must:
- Match the provided schema exactly
- Conform strictly to column types
- Contain unique, realistic, and complete values

Rules:
- All rows must be unique.
- Dates must follow ISO format.
- Respect logical constraints (end_date >= start_date, etc.).
- No schema repetition, only rows here.
- Output MUST be valid JSON, no markdown, no explanation.
"""


async def generate_schema(client: AsyncGroq, prompt: str) -> Dict[str, Any]:
    """Step 1: Generate dataset schema only."""
    resp = await client.chat.completions.create(
        model=settings.groq_model_schema,
        temperature=settings.llm_temperature,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": SCHEMA_SYSTEM},
            {"role": "user", "content": f"Create a dataset schema for this request:\n{prompt}"}
        ],
    )
    text = resp.choices[0].message.content
    try:
        schema = json.loads(text)
        if "columns" not in schema:
            raise ValueError("Schema missing 'columns'")
        return schema
    except Exception as e:
        raise RuntimeError(f"Invalid schema JSON: {e}\n{text[:300]}")


async def generate_rows(client: AsyncGroq, schema: Dict[str, Any], prompt: str, rows: int) -> List[Dict[str, Any]]:
    """Step 2: Generate dataset rows using schema."""
    user = f"""Generate exactly {rows} rows for this request.
Schema:
{json.dumps(schema, indent=2)}

Request:
{prompt}
"""
    resp = await client.chat.completions.create(
        model=settings.groq_model_rows,
        temperature=settings.llm_temperature,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": DATA_SYSTEM},
            {"role": "user", "content": user}
        ],
    )
    text = resp.choices[0].message.content
    try:
        data = json.loads(text)
        if "rows" not in data:
            raise ValueError("Missing 'rows'")
        return data["rows"]
    except Exception as e:
        raise RuntimeError(f"Invalid rows JSON: {e}\n{text[:300]}")


async def generate_dataset(prompt: str, rows: int) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    client = AsyncGroq(api_key=settings.groq_api_key)

    # Step 1: schema
    schema = await generate_schema(client, prompt)

    # Step 2: rows
    filled_rows = await generate_rows(client, schema, prompt, rows)

    # Final combined object
    result = {
        "columns": schema["columns"],
        "rows": filled_rows
    }

    # Create DataFrame
    df = pd.DataFrame(result["rows"])

    return df, schema["columns"]   # ✅ matches what run_pipeline expects


# Example usage:
# asyncio.run(generate_dataset("Create a dataset of 20 AI projects", 20))

from __future__ import annotations
from typing import Any, Dict, List, Tuple
import json
import pandas as pd
import asyncio
from groq import AsyncGroq
from backend.config.settings import settings

SYSTEM = """You generate a dataset from a free-form request.

OUTPUT FORMAT (strict):
Return ONLY a single JSON object with exactly two keys: "columns" and "rows".
- "columns" must be a JSON object mapping column names to specs with a "type".
  Accepted types: "string","integer","float","boolean","date","choice","regex","paragraph","project_name","email","phone".
  For "choice", include "options" (and optional "weights").
  For "regex", include "pattern".
  For "date", use ISO (YYYY-MM-DD); include "start"/"end" if helpful.
- "rows" must be an array of row objects with exactly the columns listed in "columns".

GENERAL RULES:
- Column names must be realistic for the domain implied by the prompt.
- Values must satisfy the types/regex/options implied by "columns".
- Dates must be ISO and obey obvious relations (e.g., end >= start).
- No markdown, no commentary—only the JSON object.
- MUST Return a valid JSON object.
"""

async def _generate_batch(client: AsyncGroq, prompt: str, rows: int, seed: int | None, locale: str | None, batch_idx: int) -> Dict[str, Any]:
    user = f"""Create exactly {rows} rows for this request. 
Return ONLY the JSON object with "columns" and "rows".

Request:
{prompt}

Locale hint: {locale or settings.default_locale}
"""
    resp = await client.chat.completions.create(
        model="gemma2-9b-it",
        temperature=settings.llm_temperature,
        seed=seed,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": user}
        ],
    )
    text = resp.choices[0].message.content
    try:
        data = json.loads(text)
    except Exception as e:
        raise RuntimeError(f"Batch {batch_idx} failed to return valid JSON: {e}\n{text[:300]}")
    return data

async def generate_llm_freeform(prompt: str, rows: int, seed: int | None = None, locale: str | None = None, batch_size: int = 20) -> Tuple[pd.DataFrame, Dict[str, Dict[str, Any]]]:
    client = AsyncGroq(api_key=settings.groq_api_key)

    # Calculate how many batches
    num_batches = (rows + batch_size - 1) // batch_size
    tasks = []
    for i in range(num_batches):
        this_batch_size = min(batch_size, rows - i * batch_size)
        tasks.append(_generate_batch(client, prompt, this_batch_size, seed, locale, i))

    # Run batches in parallel
    results = await asyncio.gather(*tasks)

    # Merge results
    all_columns: Dict[str, Dict[str, Any]] = {}
    all_rows: List[Dict[str, Any]] = []
    for r in results:
        if not all_columns:
            all_columns = r["columns"]  # take first columns as schema
        all_rows.extend(r["rows"])

    # Build DataFrame
    df = pd.DataFrame(all_rows)
    df = df.reindex(columns=list(all_columns.keys()))
    return df, all_columns

import io
import pandas as pd
import re
import json
from fastapi import UploadFile, HTTPException
from fastapi.responses import StreamingResponse


# --------------------------------------------------
# JSON Safe Loader
# --------------------------------------------------
def safe_json_loads(text: str):
    """Extract and clean JSON array from model output."""
    text = text.strip()
    text = re.sub(r"^```(json)?|```$", "", text, flags=re.MULTILINE).strip()
    array_match = re.search(r"\[.*\]", text, re.DOTALL)
    if array_match:
        text = array_match.group(0)
    text = text.replace("'", '"')
    return json.loads(text)


# --------------------------------------------------
# Load CSV
# --------------------------------------------------
async def load_existing_csv(csv: UploadFile):
    """Load CSV into DataFrame and return (df, headers)."""
    if not csv or isinstance(csv, str):   # <== added check
        return pd.DataFrame(), []

    try:
        contents = await csv.read()
        df = pd.read_csv(io.StringIO(contents.decode("utf-8")))
        headers = list(df.columns)
        return df, headers
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid CSV file format")

# --------------------------------------------------
# Build LLM Input
# --------------------------------------------------
def build_llm_input(rows: int, headers: list, prompt: str, existing_df: pd.DataFrame):
    """Constructs LLM input with sampling and ID continuation."""

    # Append mode → always request this many new rows
    missing_rows = rows

    llm_input = f"Generate exactly {missing_rows} new rows of data"
    if headers:
        llm_input += f" with columns: {', '.join(headers)}"
    if prompt:
        llm_input += f". The data should follow this description: {prompt}"

    # Continue IDs if available
    if "id" in existing_df.columns and not existing_df.empty:
        try:
            last_id = existing_df["id"].max()
            llm_input += f". IMPORTANT: Start 'id' numbering from {last_id + 1}, not from 1."
        except Exception:
            pass

    # Add sample rows (first 5 + last 5) for context
    if not existing_df.empty:
        sample_df = pd.concat([existing_df.head(5), existing_df.tail(5)])
        sample_text = sample_df.to_csv(index=False)
        llm_input += f"\n\nHere are some example rows from the dataset:\n{sample_text}"

    return llm_input


# --------------------------------------------------
# Build Messages
# --------------------------------------------------
def build_messages(llm_input: str):
    """Wraps LLM input into system + user messages."""
    return [
        {
            "role": "system",
            "content": """\
## Role
You are a synthetic data generator.

## Output Format
- Only return a JSON array of objects.
- Do not include explanations, formatting, or comments.
- Output must be the raw JSON array only (no markdown, no surrounding text).

## Behavior
- Follow the user instructions strictly.
- Do not add metadata or descriptive text.
- Ensure the JSON is syntactically valid and matches the requested structure."""
        },
        {"role": "user", "content": llm_input}
    ]


# --------------------------------------------------
# Call LLM
# --------------------------------------------------
async def call_llm(provider: str, model: str, messages: list, client=None, groq_client=None):
    """Call OpenAI or Groq provider and return raw generated JSON string."""
    try:
        if provider == "openai":
            response = client.chat.completions.create(model=model, messages=messages)
            return response.choices[0].message.content

        elif provider == "groq":
            response = groq_client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=1,
                max_completion_tokens=32768,
                top_p=1,
                stream=False,
                response_format={"type": "json_object"},
            )
            return response.choices[0].message.content

        else:
            raise HTTPException(status_code=500, detail="Unknown provider")

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"{provider.title()} API error: {str(e)}")


# --------------------------------------------------
# Parse LLM Output
# --------------------------------------------------
def parse_llm_output(generated: str):
    """Convert raw JSON text into a DataFrame."""
    try:
        new_data = safe_json_loads(generated)
        return pd.DataFrame(new_data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to parse LLM output as JSON: {e}")


# --------------------------------------------------
# Merge Datasets
# --------------------------------------------------
def merge_datasets(existing_df, new_df):
    if "id" in existing_df.columns:
        return pd.concat([existing_df, new_df], ignore_index=True).drop_duplicates(subset=["id"])
    return pd.concat([existing_df, new_df], ignore_index=True).drop_duplicates()


# --------------------------------------------------
# To CSV Response
# --------------------------------------------------
def to_csv_response(final_df: pd.DataFrame, provider: str):
    """Convert DataFrame to downloadable CSV response."""
    csv_stream = io.StringIO()
    final_df.to_csv(csv_stream, index=False)
    csv_stream.seek(0)

    return StreamingResponse(
        csv_stream,
        media_type="text/csv",
        headers={
            "Content-Disposition": f"attachment; filename=generated_data_{provider}.csv"
        }
    )

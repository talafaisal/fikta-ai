# backend/core/io/csv_merge.py
import re
import pandas as pd

def _guess_from_name(col: str) -> dict:
    c = col.strip().lower()

    # Project fields
    if c in {"project_name","proj_name","initiative_name","project_title","proj_title"}:
        return {"type": "project_name"}
    if c in {"project_description","proj_description","description","summary","overview"}:
        return {"type": "paragraph", "sentences": 3, "max_sentences": 6}

    # Dates
    if c in {"date","start_date","kickoff_date","opened_at","created_at"}:
        return {"type": "date", "start": "2024-01-01"}
    if c in {"end_date","closed_at","due_date","finished_at"}:
        return {"type": "date", "gte_field": "start_date", "max_lag_days": 365, "nullable": 0.05}

    # Person identity (only exact)
    if c in {"customer_name","client_name","full_name","name"}:
        return {"type": "name"}
    if c in {"email","email_address"}:
        return {"type": "email"}

    # International phone (E.164-ish)
    if "phone" in c or "mobile" in c or c == "msisdn":
        # +15551234567 or 15551234567; 8–15 digits
        return {"type": "regex", "pattern": r"^\+?[1-9]\d{7,14}$", "unique": True}

    # Categories
    if any(k in c for k in ["type","category","status","department","issue_type"]):
        return {"type": "choice", "options": ["Feature","Bug","Improvement"], "weights":[0.5,0.25,0.25]}

    # Numbers
    if any(k in c for k in ["count","qty","quantity","num","age"]):
        return {"type": "integer", "min": 0, "max": 100}
    if any(k in c for k in ["amount","price","cost","total","budget"]):
        return {"type": "float", "min": 0.0, "max": 1_000_000.0}

    return {"type": "text", "nb_words": 3}

def infer_schema_from_df(df: pd.DataFrame) -> dict:
    """
    If the CSV has data, use dtype hints; if it's header-only or ambiguous, fall back to name-based heuristics.
    """
    schema: dict = {}
    # header-only or all NaN → heuristics
    header_only = (len(df) == 0) or all(df[col].isna().all() for col in df.columns)
    for col in df.columns:
        if header_only:
            schema[col] = _guess_from_name(col)
            continue

        # try dtype-based first
        dtype = str(df[col].dtype)
        if "int" in dtype:
            schema[col] = {"type": "integer"}
        elif "float" in dtype:
            schema[col] = {"type": "float"}
        else:
            # try to parse datetime
            parsed = pd.to_datetime(df[col], errors="coerce", utc=False)
            if not parsed.isna().all():
                schema[col] = {"type": "date"}
            else:
                # last chance: name-based guess
                schema[col] = _guess_from_name(col)
    return schema

import re
import pandas as pd

def _cast_types(df: pd.DataFrame, spec) -> pd.DataFrame:
    for col, cd in spec.columns.items():
        t = cd.get("type")
        if t in ("integer", "float"):
            df[col] = pd.to_numeric(df[col], errors="coerce")
        elif t == "date":
            df[col] = pd.to_datetime(df[col], errors="coerce").dt.date.astype("string")
        else:
            pass
    return df

def _apply_regex(df: pd.DataFrame, spec) -> pd.DataFrame:
    for col, cd in spec.columns.items():
        if cd.get("type") == "regex" and cd.get("pattern"):
            pat = re.compile(cd["pattern"])
            df = df[df[col].astype(str).str.match(pat, na=False)]
    return df

def _apply_ranges_options(df: pd.DataFrame, spec) -> pd.DataFrame:
    for col, cd in spec.columns.items():
        if cd.get("type") in ("integer", "float"):
            if "min" in cd:
                df = df[pd.to_numeric(df[col], errors="coerce") >= float(cd["min"])]
            if "max" in cd:
                df = df[pd.to_numeric(df[col], errors="coerce") <= float(cd["max"])]
        if "options" in cd:
            df = df[df[col].isin(set(cd["options"]))]
    return df

def _cross_field_rules(df: pd.DataFrame, spec) -> pd.DataFrame:
    # Generic start/end check if present
    candidates = [("start_date","end_date"), ("opened_at","closed_at")]
    for s,e in candidates:
        if {s,e}.issubset(df.columns):
            sdt = pd.to_datetime(df[s], errors="coerce")
            edt = pd.to_datetime(df[e], errors="coerce")
            df = df[edt.isna() | sdt.isna() | (edt >= sdt)]
    return df

def _enforce_uniqueness(df: pd.DataFrame, spec) -> pd.DataFrame:
    for col, cd in spec.columns.items():
        if cd.get("unique"):
            df = df.drop_duplicates(subset=[col], keep="first")
    return df

def enforce_all(df: pd.DataFrame, spec) -> pd.DataFrame:
    # If columns were empty (direct mode without column object), skip strict validation
    if not spec.columns:
        return df.head(spec.rows)
    df = _cast_types(df, spec)
    df = _apply_regex(df, spec)
    df = _apply_ranges_options(df, spec)
    df = _cross_field_rules(df, spec)
    df = _enforce_uniqueness(df, spec)
    # exact column order
    df = df.reindex(columns=list(spec.columns.keys()))
    return df.head(spec.rows)

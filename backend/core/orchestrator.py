from dataclasses import dataclass
from typing import Any, Dict, List, Literal, Tuple
import io
import pandas as pd
from backend.config.settings import settings
from backend.core.validate.validators import enforce_all
from backend.core.engines.llm_freeform_groq import generate_dataset

@dataclass
class InternalSpec:
    columns: Dict[str, Dict[str, Any]]          # may start empty in direct mode
    rows: int
    seed: int | None
    locale: str
    rules: List[str]
    source_kind: Literal["csv", "schema", "prompt"]   # <-- engine field removed
    existing_df: pd.DataFrame | None = None
    prompt_notes: str = ""

async def run_pipeline(spec: InternalSpec) -> tuple[bytes, str]:
    df, discovered_columns = await generate_dataset(
        prompt=spec.prompt_notes,
        rows=spec.rows,
    )

    if spec.columns:
        df = df.reindex(columns=list(spec.columns.keys()))
    else:
        spec.columns = discovered_columns

    final_df = enforce_all(df, spec)

    if spec.source_kind == "csv" and spec.existing_df is not None:
        existing_cols = list(spec.existing_df.columns)
        final_df = final_df.reindex(columns=existing_cols)

    buf = io.StringIO()
    final_df.to_csv(buf, index=False)
    return buf.getvalue().encode("utf-8"), "fikta_output.csv"
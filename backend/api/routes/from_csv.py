from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Response
from typing import Any, Dict, Literal
import io, pandas as pd, json
from backend.core.orchestrator import InternalSpec, run_pipeline
from backend.core.io.csv_merge import infer_schema_from_df
from backend.config.settings import settings

router = APIRouter()

@router.post("/from-csv")
async def from_csv(
    file: UploadFile = File(...),
    rows_to_add: int = 0,
    engine: Literal["baseline", "llm", "codegen"] | None = None,
    json_schema: str | None = Form(default=None),
    prompt: str | None = Form(default=None),
    seed: str | None = Form(default=None),            # <-- accept string
    locale: str | None = Form(default="ar_SA")
):
    try:
        # coerce seed safely
        seed_val: int | None = None
        if seed is not None:
            s = seed.strip()
            if s != "":
                try:
                    seed_val = int(s)
                except ValueError:
                    # You can also raise a friendly HTTPException if you prefer
                    seed_val = None

        content = await file.read()
        df = pd.read_csv(io.BytesIO(content))

        inferred = infer_schema_from_df(df)
        overrides = json.loads(json_schema) if json_schema else {}
        columns = {**inferred, **overrides}

        total_rows = len(df) + max(0, rows_to_add)
        spec = InternalSpec(
            columns=columns,
            rows=total_rows,
            seed=seed_val,                           # <-- use coerced value
            locale=locale or "ar_SA",
            rules=[],
            engine=engine or "baseline",
            source_kind="csv",
            existing_df=df,
            prompt_notes=prompt or "",
        )
        csv_bytes, filename = run_pipeline(spec)
        return Response(
            content=csv_bytes,
            media_type="text/csv",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'}
        )
    except Exception as e:
        raise HTTPException(400, f"from-csv failed: {e}")

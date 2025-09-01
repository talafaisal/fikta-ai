from fastapi import APIRouter, HTTPException, Response
from pydantic import BaseModel, Field
from typing import Any, Dict, Literal
from backend.core.orchestrator import InternalSpec, run_pipeline
from backend.config.settings import settings

router = APIRouter()

from pydantic import BaseModel, Field, ConfigDict
from typing import Any, Dict, Literal

class FromSchemaBody(BaseModel):
    # allow the incoming JSON key "schema" but store it in `.columns`
    model_config = ConfigDict(populate_by_name=True)

    columns: Dict[str, Dict[str, Any]] = Field(..., alias="schema")
    rows: int = Field(ge=1, le=settings.max_rows, default=1000)
    seed: int | None = None
    locale: str | None = "ar_SA"
    rules: list[str] = []
    engine: Literal["baseline", "llm", "codegen"] | None = None

@router.post("/from-schema")
def from_schema(body: FromSchemaBody):
    try:
        spec = InternalSpec(
            columns=body.columns,     # <— use columns here
            rows=body.rows,
            seed=body.seed,
            locale=body.locale or "ar_SA",
            rules=body.rules,
            engine=body.engine or settings.default_engine,
            source_kind="schema",
        )
        csv_bytes, filename = run_pipeline(spec)
        return Response(
            content=csv_bytes,
            media_type="text/csv",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'}
        )
    except Exception as e:
        raise HTTPException(400, f"from-schema failed: {e}")

from fastapi import APIRouter, HTTPException, Response
from pydantic import BaseModel, Field
from backend.core.orchestrator import InternalSpec, run_pipeline
from backend.config.settings import settings

router = APIRouter()

class FromPromptBody(BaseModel):
    prompt: str
    rows: int = Field(ge=1, le=settings.max_rows, default=2000)
    seed: int | None = None
    locale: str | None = settings.default_locale      # <-- no engine

@router.post("/from-prompt")
async def from_prompt(body: FromPromptBody):
    try:
        spec = InternalSpec(
            columns={},  # Direct mode: model returns columns
            rows=body.rows,
            seed=body.seed,
            locale=body.locale or settings.default_locale,
            rules=[],
            source_kind="prompt",
            prompt_notes=body.prompt,
        )
        csv_bytes, filename = await run_pipeline(spec)
        return Response(
            content=csv_bytes,
            media_type="text/csv",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'}
        )
    except Exception as e:
        raise HTTPException(400, f"from-prompt failed: {e}")

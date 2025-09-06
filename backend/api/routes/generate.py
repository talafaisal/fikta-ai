# backend/api/routes/generate.py
import os
from typing import Annotated, Optional, Union
from fastapi import APIRouter, UploadFile, File, Form
from pydantic import conint

from backend.core.genrate_tabular_data import _generate_with_model


RowsType = conint(ge=1, le=500)

router = APIRouter()


# ✅ Groq Endpoint
@router.post("/generate-data")
async def generate_data_groq(
    rows: Annotated[RowsType, Form()],  # type: ignore
    prompt: Annotated[Optional[str], Form()] = None,
    csv: Annotated[Optional[Union[UploadFile, str]], File()] = None
):
    model = os.getenv("GROQ_MODEL", "llama-3.1-70b-versatile")  # default Groq model
    return await _generate_with_model(
        provider="groq",
        model=model,
        rows=rows,
        prompt=prompt,
        csv=csv,
    )



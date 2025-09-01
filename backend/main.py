from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.config.settings import settings
from backend.api.routes.from_schema import router as schema_router
from backend.api.routes.from_csv import router as csv_router
from backend.api.routes.from_prompt import router as prompt_router

app = FastAPI(
    title=settings.app_name,
    description="Generate realistic CSV from CSV/Schema/Prompt.",
    version=settings.app_version,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_allow_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health", tags=["system"])
def health():
    return {"status": "ok", "service": "fikta.ai", "version": settings.app_version}

app.include_router(schema_router, prefix="/generate", tags=["from-schema"])
app.include_router(csv_router,    prefix="/generate", tags=["from-csv"])
app.include_router(prompt_router, prefix="/generate", tags=["from-prompt"])

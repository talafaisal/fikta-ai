from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.api.routes.generate import router as generate_router
from backend.config.settings import settings
from backend.api.routes.health import router as health_router

app = FastAPI(
    title=settings.app_name,
    description="AI-powered mock data generation platform",
    version=settings.app_version,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router, prefix="/health", tags=["health"])
app.include_router(generate_router, prefix="/api", tags=["generate"])

@app.get("/")
async def root():
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "status": "running",
        "docs": "/docs"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)
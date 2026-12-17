from fastapi import FastAPI

from backend.api.routers.system import (
    router as system_router,
)

from backend.api.routers.analysis import (
    router as analysis_router,
)


app = FastAPI(
    title="InsightAI API",
    description="AI-powered retail data analysis platform",
    version="0.1.0",
)

app.include_router(system_router)
app.include_router(analysis_router)

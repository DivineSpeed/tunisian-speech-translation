from fastapi import FastAPI

from backend.app.api.routes_asr import router as asr_router
from backend.app.api.routes_health import router as health_router
from backend.app.api.routes_st import router as st_router
from backend.app.config import API_PREFIX


app = FastAPI(title="Kelma API", version="0.2.0")
app.include_router(asr_router, prefix=API_PREFIX)
app.include_router(st_router, prefix=API_PREFIX)
app.include_router(health_router, prefix=API_PREFIX)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.models.base import engine, Base
from app.routers import tasks, outputs, dashboard

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="星鉴 API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(tasks.router)
app.include_router(outputs.router)
app.include_router(dashboard.router)


@app.get("/api/health")
def health_check():
    return {"status": "ok", "app": "星鉴 Star Appraisal"}

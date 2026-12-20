from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from cors_config import allowed_origins
from privacy import install_privacy_handlers
from api.routes import router
from database import engine
from models import schema
import uvicorn

schema.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Smart Resume Screener API", version="1.0.0", description="API for parsing and scoring resumes against JDs")

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins(),
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

install_privacy_handlers(app)

app.include_router(router, prefix="/api")


@app.get("/health", tags=["Health"])
def health_check():
    """Return service health status."""
    return {"status": "ok"}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)

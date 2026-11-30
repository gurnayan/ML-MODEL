import os
import sys
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

# Ensure SocialShield root is on python path
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(CURRENT_DIR, ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from backend.database.session import init_db
from backend.routes.analysis import router as analysis_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("[*] Starting SocialShield AI backend server...")
    init_db()
    print("[+] Database initialized.")
    yield
    print("[*] Shutting down SocialShield AI backend...")

app = FastAPI(
    title="SocialShield AI - Advertisement Transparency Engine",
    description="AI-powered advertising analysis identifying claims, disclaimers, visual prominence disparity, and persuasive techniques.",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)
# CORS configuration for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://socialshield-frontend.vercel.app",
        "https://socialshield-frontend-p3tvm5k9y-gurnayan.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static demo samples and uploads directory
SAMPLES_DIR = os.path.join(PROJECT_ROOT, "demo_samples")
UPLOADS_DIR = os.path.join(PROJECT_ROOT, "uploads")
os.makedirs(SAMPLES_DIR, exist_ok=True)
os.makedirs(UPLOADS_DIR, exist_ok=True)

app.mount("/static/samples", StaticFiles(directory=SAMPLES_DIR), name="samples")
app.mount("/static/uploads", StaticFiles(directory=UPLOADS_DIR), name="uploads")

# Include routes
app.include_router(analysis_router)

@app.get("/")
def root():
    return {
        "app": "SocialShield AI",
        "purpose": "AI-powered advertisement transparency & claim-qualification prominence analysis",
        "status": "online",
        "docs": "/docs"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)

import os
import logging
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from dotenv import load_dotenv

from routes.news import router as news_router
from routes.ai import router as ai_router

load_dotenv()

# Configure structured logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("ab_gul_news")

app = FastAPI(
    title="aB Gul News API",
    description="Backend API for aB Gul News featuring real-time news retrieval and AI grounded reasoning.",
    version="1.0.0"
)

# CORS Middleware to allow React frontend connection
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "*"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Exception handler to sanitize any unhandled exceptions
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Global exception on {request.url.path}: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={"detail": "An unexpected error occurred. Please try again later."}
    )

# Register routes
app.include_router(news_router, prefix="/api")
app.include_router(ai_router, prefix="/api")

@app.get("/api/health", tags=["Health"])
async def health_check():
    news_key_configured = bool(os.getenv("NEWS_API_KEY", "").strip())
    hf_token_configured = bool(os.getenv("HF_TOKEN", "").strip())
    hf_model = os.getenv("HF_MODEL", "Qwen/Qwen3.8-Flash-Next")
    
    return {
        "status": "healthy",
        "app": "aB Gul News API",
        "version": "1.0.0",
        "services": {
            "news_api": "connected" if news_key_configured else "fallback_mode (no key in .env)",
            "ai_engine": f"active ({hf_model})" if hf_token_configured else "fallback_synthesis_mode (no token in .env)"
        }
    }

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    host = os.getenv("HOST", "127.0.0.1")
    uvicorn.run("main:app", host=host, port=port, reload=True)

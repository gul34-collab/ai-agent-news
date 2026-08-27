from fastapi import APIRouter, HTTPException
from models.schemas import ChatRequest, ChatResponse, SummaryRequest, SummaryResponse
from services.ai_service import AIService

router = APIRouter(prefix="/ai", tags=["AI"])

@router.post("/chat", response_model=ChatResponse)
async def ai_chat(payload: ChatRequest):
    if not payload.message or not payload.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty.")
    
    try:
        response = await AIService.chat_with_news(
            user_message=payload.message,
            history=payload.history
        )
        return response
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail="AI assistant is temporarily unavailable. Please try again."
        )

@router.post("/summary", response_model=SummaryResponse)
async def ai_summary(payload: SummaryRequest):
    if not payload.title or not payload.title.strip():
        raise HTTPException(status_code=400, detail="Article title is required.")
    
    try:
        response = await AIService.summarize_article(
            title=payload.title,
            description=payload.description or "",
            content=payload.content or "",
            url=payload.url or ""
        )
        return response
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail="AI summary is temporarily unavailable for this article. Please try again."
        )

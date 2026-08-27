from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from models.schemas import NewsResponse
from services.news_service import NewsService

router = APIRouter(prefix="/news", tags=["News"])

@router.get("/latest", response_model=NewsResponse)
async def get_latest_news(pageSize: int = Query(20, ge=1, le=50)):
    try:
        res = await NewsService.get_latest_news(page_size=pageSize)
        return res
    except Exception as e:
        # Never expose raw keys or traces
        raise HTTPException(
            status_code=500,
            detail="Unable to load latest news right now. Please try again."
        )

@router.get("/search", response_model=NewsResponse)
async def search_news(
    q: str = Query(..., description="Search query keywords or phrases"),
    pageSize: int = Query(20, ge=1, le=100),
    page: int = Query(1, ge=1, le=100)
):
    q_clean = q.strip() if q else ""
    if not q_clean:
        raise HTTPException(
            status_code=400,
            detail="Search query cannot be empty. Please enter a valid keyword or phrase."
        )
    try:
        res = await NewsService.search_news(query=q_clean, page_size=pageSize, page=page)
        return res
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to complete search for '{q_clean}' right now. Please try again."
        )

@router.get("/category/{category}", response_model=NewsResponse)
async def get_category_news(category: str, pageSize: int = Query(20, ge=1, le=50)):
    try:
        res = await NewsService.get_category_news(category=category, page_size=pageSize)
        return res
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to load news for category '{category}' right now."
        )

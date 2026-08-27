from typing import List, Optional
from pydantic import BaseModel, Field

class Article(BaseModel):
    title: str
    description: Optional[str] = ""
    image: Optional[str] = ""
    source: str = "News"
    publishedAt: str = ""
    url: str
    category: Optional[str] = "general"
    content: Optional[str] = ""

class NewsResponse(BaseModel):
    status: str = "ok"
    totalResults: int = 0
    articles: List[Article] = []
    category: Optional[str] = None
    query: Optional[str] = None
    cached: Optional[bool] = False

class ChatMessage(BaseModel):
    role: str # "user" or "assistant"
    content: str

class ChatRequest(BaseModel):
    message: str
    history: Optional[List[ChatMessage]] = Field(default_factory=list)

class SourceCitation(BaseModel):
    title: str
    source: str
    url: str

class ChatResponse(BaseModel):
    reply: str
    sources: List[SourceCitation] = []
    timestamp: str

class SummaryRequest(BaseModel):
    title: str
    description: Optional[str] = ""
    content: Optional[str] = ""
    url: Optional[str] = ""

class SummaryResponse(BaseModel):
    title: str
    summary: str
    source: Optional[str] = None

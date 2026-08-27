import os
import time
import logging
from typing import Dict, Any, List, Optional
import httpx
from dotenv import load_dotenv
from models.schemas import Article, NewsResponse

load_dotenv()

logger = logging.getLogger(__name__)

NEWS_API_BASE_URL = "https://newsapi.org/v2"
NEWS_API_KEY = os.getenv("NEWS_API_KEY", "").strip()

# In-memory cache: { cache_key: { "timestamp": float, "data": NewsResponse } }
CACHE: Dict[str, Dict[str, Any]] = {}
CACHE_TTL_SECONDS = 300  # 5 minutes cache

DEFAULT_FALLBACK_IMAGES = {
    "technology": "https://images.unsplash.com/photo-1518770660439-4636190af475?w=800&auto=format&fit=crop&q=80",
    "ai": "https://images.unsplash.com/photo-1677442136019-21780efad99a?w=800&auto=format&fit=crop&q=80",
    "business": "https://images.unsplash.com/photo-1611974789855-9c2a0a7236a3?w=800&auto=format&fit=crop&q=80",
    "sports": "https://images.unsplash.com/photo-1461896836934-ffe607ba8211?w=800&auto=format&fit=crop&q=80",
    "science": "https://images.unsplash.com/photo-1507668077129-56e32842fceb?w=800&auto=format&fit=crop&q=80",
    "health": "https://images.unsplash.com/photo-1505751172876-fa1923c5c528?w=800&auto=format&fit=crop&q=80",
    "entertainment": "https://images.unsplash.com/photo-1514525253161-7a46d19cd819?w=800&auto=format&fit=crop&q=80",
    "pakistan": "https://images.unsplash.com/photo-1588668214407-6ea9a6d8c272?w=800&auto=format&fit=crop&q=80",
    "world": "https://images.unsplash.com/photo-1526778548025-fa2f459cd5c1?w=800&auto=format&fit=crop&q=80",
    "general": "https://images.unsplash.com/photo-1585829365295-ab7cd400c167?w=800&auto=format&fit=crop&q=80",
}

# Rich fallback articles if NewsAPI key is not configured or rate limit is reached
FALLBACK_DATA: List[Dict[str, Any]] = [
    {
        "title": "Pakistan Accelerates Digital Transformation with New Tech and AI Initiatives",
        "description": "The Ministry of IT and national technology councils unveil groundbreaking digital literacy and AI infrastructure investments to boost regional tech exports.",
        "image": "https://images.unsplash.com/photo-1588668214407-6ea9a6d8c272?w=800&auto=format&fit=crop&q=80",
        "source": "Dawn News",
        "publishedAt": "2026-08-27T10:30:00Z",
        "url": "https://www.dawn.com",
        "category": "pakistan",
        "content": "Pakistan is making bold strides in modernizing its digital backbone. In recent announcements, national leaders and tech leaders launched a series of high-impact AI compute initiatives."
    },
    {
        "title": "Next-Generation Open Intelligence Models Redefine Global Productivity",
        "description": "Leading researchers and open-source foundations release hyper-efficient reasoning models capable of edge computation and high-speed factual synthesis.",
        "image": "https://images.unsplash.com/photo-1677442136019-21780efad99a?w=800&auto=format&fit=crop&q=80",
        "source": "TechCrunch",
        "publishedAt": "2026-08-27T09:15:00Z",
        "url": "https://techcrunch.com",
        "category": "technology",
        "content": "The global landscape for generative AI has shifted toward streamlined, ultra-fast reasoning engines that deliver exceptional performance on everyday hardware."
    },
    {
        "title": "Global Markets Rally as Central Banks Signal Balanced Economic Growth",
        "description": "International indices surged after key inflation and employment reports pointed toward resilient trade momentum and expanding technology sectors.",
        "image": "https://images.unsplash.com/photo-1611974789855-9c2a0a7236a3?w=800&auto=format&fit=crop&q=80",
        "source": "Bloomberg",
        "publishedAt": "2026-08-27T08:45:00Z",
        "url": "https://www.bloomberg.com",
        "category": "business",
        "content": "Stock markets worldwide experienced broad-based gains today as investors welcomed strong corporate earnings and stabilized inflation metrics across leading economies."
    },
    {
        "title": "Pakistan Cricket Team Begins Intensive Training Camp Ahead of Champions Trophy",
        "description": "National squad assembled in Lahore for high-intensity physical and tactical drills under the guidance of international coaching staff.",
        "image": "https://images.unsplash.com/photo-1531415074968-036ba1b575da?w=800&auto=format&fit=crop&q=80",
        "source": "Geo Super",
        "publishedAt": "2026-08-27T08:00:00Z",
        "url": "https://www.geosuper.tv",
        "category": "sports",
        "content": "The Pakistan national cricket team has kicked off their high-performance preparation camp, focusing on strategic match simulations and fast bowling rotations."
    },
    {
        "title": "Breakthrough in Fusion Energy Research Delivers Record Net-Energy Output",
        "description": "Physicists achieve unprecedented magnetic containment stability, marking a critical milestone toward scalable clean fusion power plants.",
        "image": "https://images.unsplash.com/photo-1507668077129-56e32842fceb?w=800&auto=format&fit=crop&q=80",
        "source": "Nature Science",
        "publishedAt": "2026-08-27T07:20:00Z",
        "url": "https://www.nature.com",
        "category": "science",
        "content": "A milestone experiment conducted at an international research facility demonstrated sustained net energy generation for more than 10 consecutive minutes."
    },
    {
        "title": "United Nations Convenes Summit on Sustainable Infrastructure and Climate Resilience",
        "description": "Delegates from over 140 nations assemble to finalize global climate adaptation targets and green infrastructure financing frameworks.",
        "image": "https://images.unsplash.com/photo-1526778548025-fa2f459cd5c1?w=800&auto=format&fit=crop&q=80",
        "source": "Reuters",
        "publishedAt": "2026-08-27T06:50:00Z",
        "url": "https://www.reuters.com",
        "category": "world",
        "content": "Global leaders emphasize urgent collaborative actions to safeguard vulnerable ecosystems and modernize energy grids using renewable technologies."
    },
    {
        "title": "New Clinical Study Demonstrates Major Health Benefits of Balanced Circadian Habits",
        "description": "Medical researchers reveal how structured sleep schedules and natural light exposure significantly improve metabolic and cardiovascular vitality.",
        "image": "https://images.unsplash.com/photo-1505751172876-fa1923c5c528?w=800&auto=format&fit=crop&q=80",
        "source": "HealthLine Daily",
        "publishedAt": "2026-08-27T05:30:00Z",
        "url": "https://www.healthline.com",
        "category": "health",
        "content": "Comprehensive clinical trials conducted over two years show that synchronizing daily routine with natural light patterns provides measurable longevity benefits."
    },
    {
        "title": "Autonomous AI Agents Reshape Modern Software Engineering and Design Workflows",
        "description": "Development teams report 40% efficiency gains as autonomous reasoning agents seamlessly handle unit testing, refactoring, and documentation.",
        "image": "https://images.unsplash.com/photo-1518770660439-4636190af475?w=800&auto=format&fit=crop&q=80",
        "source": "Ars Technica",
        "publishedAt": "2026-08-27T04:15:00Z",
        "url": "https://arstechnica.com",
        "category": "ai",
        "content": "Software engineering is undergoing a rapid evolution as intelligent coding assistants move from simple autocompletion to end-to-end task execution."
    }
]

def _get_fallback_image(category: str) -> str:
    cat = (category or "general").lower()
    return DEFAULT_FALLBACK_IMAGES.get(cat, DEFAULT_FALLBACK_IMAGES["general"])

def _normalize_raw_article(raw: Dict[str, Any], fallback_category: str = "general") -> Optional[Article]:
    title = raw.get("title") or ""
    if not title or title.strip() == "[Removed]":
        return None
    
    source_name = "News Source"
    if isinstance(raw.get("source"), dict):
        source_name = raw.get("source", {}).get("name") or "News Source"
    elif isinstance(raw.get("source"), str):
        source_name = raw.get("source")

    description = raw.get("description") or ""
    if description == "[Removed]" or not description:
        description = raw.get("content") or "Read the full story from the original source."
    if len(description) > 300:
        description = description[:297] + "..."

    image = raw.get("urlToImage") or raw.get("image") or _get_fallback_image(fallback_category)
    published_at = raw.get("publishedAt") or raw.get("published_at") or "Recently"
    url = raw.get("url") or "#"

    return Article(
        title=title.strip(),
        description=description.strip(),
        image=image,
        source=source_name.strip(),
        publishedAt=published_at,
        url=url,
        category=fallback_category,
        content=raw.get("content") or description
    )

def _get_from_cache(cache_key: str) -> Optional[NewsResponse]:
    if cache_key in CACHE:
        cached = CACHE[cache_key]
        if time.time() - cached["timestamp"] < CACHE_TTL_SECONDS:
            data: NewsResponse = cached["data"]
            data.cached = True
            return data
    return None

def _set_cache(cache_key: str, data: NewsResponse):
    CACHE[cache_key] = {
        "timestamp": time.time(),
        "data": data
    }

async def fetch_from_news_api(endpoint: str, params: Dict[str, Any], category: str = "general") -> Optional[NewsResponse]:
    api_key = os.getenv("NEWS_API_KEY", "").strip()
    if not api_key:
        logger.info("NEWS_API_KEY is not set. Using curated seed data.")
        return None

    # Pass API key securely in header instead of URL parameter
    headers = {
        "X-Api-Key": api_key,
        "User-Agent": "aBGulNews/1.0 (Windows NT 10.0; Win64; x64) FastAPI/NewsApp",
        "Accept": "application/json"
    }
    
    try:
        async with httpx.AsyncClient(timeout=12.0, headers=headers) as client:
            response = await client.get(f"{NEWS_API_BASE_URL}/{endpoint}", params=params)
            
            if response.status_code == 200:
                data = response.json()
                raw_articles = data.get("articles", [])
                total_results = data.get("totalResults", len(raw_articles))
                normalized_articles: List[Article] = []
                
                for item in raw_articles:
                    art = _normalize_raw_article(item, fallback_category=category)
                    if art:
                        normalized_articles.append(art)
                
                # Return normalized response even if articles list is empty (0 results)
                return NewsResponse(
                    status="ok",
                    totalResults=total_results,
                    articles=normalized_articles,
                    category=category,
                    cached=False
                )
            elif response.status_code == 400:
                logger.warning(f"NewsAPI 400 Bad Request: {response.text[:200]}")
                return NewsResponse(
                    status="error",
                    totalResults=0,
                    articles=[],
                    category=category,
                    cached=False
                )
            elif response.status_code == 401:
                logger.error("NewsAPI 401 Unauthorized: Invalid or missing API key.")
                return None
            elif response.status_code == 429:
                logger.warning("NewsAPI 429 Rate Limit Exceeded.")
                return None
            else:
                logger.warning(f"NewsAPI returned status {response.status_code}: {response.text[:200]}")
                return None
    except Exception as e:
        logger.error(f"Error fetching from NewsAPI: {str(e)}")
        return None

def _get_fallback_news(category: Optional[str] = None, query: Optional[str] = None) -> NewsResponse:
    articles = []
    cat_lower = (category or "").lower().strip()
    query_lower = (query or "").lower().strip()

    for item in FALLBACK_DATA:
        matches_cat = True
        matches_query = True

        if cat_lower and cat_lower not in ["all", "latest", ""]:
            if cat_lower == "ai":
                matches_cat = item.get("category") in ["ai", "technology"]
            elif cat_lower == "world":
                matches_cat = item.get("category") in ["world", "general", "science"]
            else:
                matches_cat = item.get("category") == cat_lower

        if query_lower:
            text = f"{item.get('title', '')} {item.get('description', '')} {item.get('content', '')} {item.get('category', '')}".lower()
            query_words = [w for w in query_lower.split() if len(w) > 1]
            matches_query = any(word in text for word in query_words) if query_words else False

        if matches_cat and matches_query:
            art = _normalize_raw_article(item, fallback_category=item.get("category", "general"))
            if art:
                articles.append(art)

    # For category fallback without query, if empty, populate general fallback
    if not articles and not query_lower:
        for item in FALLBACK_DATA:
            art = _normalize_raw_article(item, fallback_category=item.get("category", "general"))
            if art:
                articles.append(art)

    return NewsResponse(
        status="ok",
        totalResults=len(articles),
        articles=articles,
        category=category,
        query=query,
        cached=False
    )

class NewsService:
    @staticmethod
    async def get_latest_news(page_size: int = 20) -> NewsResponse:
        cache_key = f"latest_{page_size}"
        cached = _get_from_cache(cache_key)
        if cached:
            return cached

        # Attempt to fetch top headlines with language=en from NewsAPI
        api_res = await fetch_from_news_api("top-headlines", {"language": "en", "pageSize": page_size}, category="general")
        
        if api_res and api_res.articles:
            _set_cache(cache_key, api_res)
            return api_res

        # Fallback to category general if needed
        api_res_gen = await fetch_from_news_api("top-headlines", {"category": "general", "language": "en", "pageSize": page_size}, category="general")
        if api_res_gen and api_res_gen.articles:
            _set_cache(cache_key, api_res_gen)
            return api_res_gen

        # Fallback curated
        fallback = _get_fallback_news()
        _set_cache(cache_key, fallback)
        return fallback

    @staticmethod
    async def get_category_news(category: str, page_size: int = 20) -> NewsResponse:
        cat_clean = (category or "").lower().strip()
        if not cat_clean or cat_clean in ["all", "latest"]:
            return await NewsService.get_latest_news(page_size)

        cache_key = f"cat_{cat_clean}_{page_size}"
        cached = _get_from_cache(cache_key)
        if cached:
            return cached

        api_res = None
        # Handle special category mapping
        if cat_clean == "pakistan":
            api_res = await fetch_from_news_api("everything", {"q": "Pakistan", "language": "en", "sortBy": "publishedAt", "pageSize": page_size}, category="pakistan")
        elif cat_clean == "ai":
            api_res = await fetch_from_news_api("everything", {"q": "Artificial Intelligence OR AI", "language": "en", "sortBy": "publishedAt", "pageSize": page_size}, category="ai")
        elif cat_clean == "world":
            api_res = await fetch_from_news_api("everything", {"q": "world news OR international", "language": "en", "sortBy": "publishedAt", "pageSize": page_size}, category="world")
        elif cat_clean in ["business", "entertainment", "general", "health", "science", "sports", "technology"]:
            api_res = await fetch_from_news_api("top-headlines", {"category": cat_clean, "language": "en", "pageSize": page_size}, category=cat_clean)
            if not api_res or not api_res.articles:
                api_res = await fetch_from_news_api("everything", {"q": cat_clean, "language": "en", "sortBy": "publishedAt", "pageSize": page_size}, category=cat_clean)
        else:
            api_res = await fetch_from_news_api("everything", {"q": cat_clean, "language": "en", "sortBy": "publishedAt", "pageSize": page_size}, category=cat_clean)

        if api_res and api_res.articles:
            _set_cache(cache_key, api_res)
            return api_res

        fallback = _get_fallback_news(category=cat_clean)
        _set_cache(cache_key, fallback)
        return fallback

    @staticmethod
    async def search_news(query: str, page_size: int = 20, page: int = 1) -> NewsResponse:
        q_clean = (query or "").strip()
        if not q_clean:
            return await NewsService.get_latest_news(page_size)

        cache_key = f"search_{q_clean.lower()}_{page_size}_{page}"
        cached = _get_from_cache(cache_key)
        if cached:
            return cached

        # Attempt search on everything endpoint using relevancy sort and language=en
        api_res = await fetch_from_news_api(
            "everything",
            {
                "q": q_clean,
                "language": "en",
                "sortBy": "relevancy",
                "pageSize": page_size,
                "page": page
            },
            category="search"
        )
        
        if api_res is not None:
            api_res.query = q_clean
            _set_cache(cache_key, api_res)
            return api_res

        # Fallback to local data matching keywords only if NewsAPI is unavailable
        fallback = _get_fallback_news(query=q_clean)
        fallback.query = q_clean
        _set_cache(cache_key, fallback)
        return fallback

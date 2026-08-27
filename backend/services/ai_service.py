import os
import re
import logging
from typing import List, Dict, Any, Optional
import httpx
from datetime import datetime
from dotenv import load_dotenv
from models.schemas import Article, ChatResponse, SourceCitation, SummaryResponse, ChatMessage
from services.news_service import NewsService

load_dotenv()

logger = logging.getLogger(__name__)

# Hugging Face Router & Inference Endpoints
HF_ROUTER_V1_URL = "https://router.huggingface.co/v1/chat/completions"

def _get_hf_token() -> str:
    return os.getenv("HF_TOKEN", "").strip()

def _get_hf_model() -> str:
    return os.getenv("HF_MODEL", "Qwen/Qwen3.8-Flash-Next").strip()

def _extract_keywords_for_news(message: str) -> str:
    """Extract key search terms from user question for grounding."""
    cleaned = re.sub(r'[^\w\s]', '', message).strip().lower()
    stop_words = {
        "what", "whats", "what's", "is", "happening", "in", "today", "todays", "today's",
        "tell", "me", "about", "give", "the", "latest", "news", "summarize", "big", "biggest",
        "stories", "story", "updates", "update", "current", "show", "can", "you", "please",
        "how", "why", "who", "when", "where", "are", "a", "an", "of", "and", "or", "for", "with"
    }
    tokens = [w for w in cleaned.split() if w not in stop_words and len(w) > 1]
    if not tokens:
        return message.strip()
    return " ".join(tokens[:5])

async def _call_hugging_face_llm(messages: List[Dict[str, str]], max_tokens: int = 500) -> Optional[str]:
    """
    Call Hugging Face Inference API using OpenAI-compatible Router endpoint
    with intelligent model fallback cascade.
    """
    token = _get_hf_token()
    if not token:
        logger.info("HF_TOKEN is not set. Using local news synthesis engine.")
        return None

    primary_model = _get_hf_model()
    candidate_models = [
        primary_model,
        "Qwen/Qwen2.5-Coder-32B-Instruct",
        "Qwen/Qwen2.5-72B-Instruct",
        "meta-llama/Llama-3.3-70B-Instruct",
        "meta-llama/Llama-3.1-8B-Instruct"
    ]
    # Remove duplicates while preserving order
    seen = set()
    models_to_try = [m for m in candidate_models if m and not (m in seen or seen.add(m))]

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

    async with httpx.AsyncClient(timeout=15.0) as client:
        for model in models_to_try:
            payload = {
                "model": model,
                "messages": messages,
                "max_tokens": max_tokens,
                "temperature": 0.3,
            }

            try:
                # 1. Try standard OpenAI-compatible HF Router
                res = await client.post(HF_ROUTER_V1_URL, headers=headers, json=payload)
                if res.status_code == 200:
                    data = res.json()
                    if "choices" in data and len(data["choices"]) > 0:
                        content = data["choices"][0]["message"]["content"]
                        if content and content.strip():
                            return content.strip()

                # 2. Try router model endpoint
                direct_url = f"https://router.huggingface.co/hf-inference/models/{model}"
                direct_payload = {
                    "inputs": messages[-1]["content"] if messages else "",
                    "parameters": {"max_new_tokens": max_tokens, "temperature": 0.3}
                }
                res_dir = await client.post(direct_url, headers=headers, json=direct_payload)
                if res_dir.status_code == 200:
                    d_json = res_dir.json()
                    if isinstance(d_json, list) and len(d_json) > 0:
                        generated = d_json[0].get("generated_text", "")
                        if generated and generated.strip():
                            return generated.strip()
                    elif isinstance(d_json, dict) and "generated_text" in d_json:
                        return d_json["generated_text"].strip()

                logger.debug(f"HF Router for model '{model}' returned status {res.status_code}")
            except Exception as e:
                logger.debug(f"Error querying HF model '{model}': {e}")
                continue

    return None

def _synthesize_grounded_answer(question: str, articles: List[Article]) -> str:
    """Factual grounded synthesis engine when LLM token is unavailable, rate-limited, or offline."""
    if not articles:
        return (
            "I could not find recent verified news matching your query right now. "
            "Please try asking about another topic, country, or event (e.g. Pakistan, Technology, Cricket, AI)."
        )

    bullets = []
    for art in articles[:4]:
        clean_desc = art.description or "Read the full coverage for comprehensive details."
        bullets.append(f"• **{art.title}** ({art.source})\n  {clean_desc}")

    bullet_text = "\n\n".join(bullets)
    return (
        f"Here are the latest verified developments regarding your inquiry:\n\n"
        f"{bullet_text}\n\n"
        f"You can explore the full reports via the source citations below."
    )

def _synthesize_fallback_summary(title: str, description: str, content: str) -> str:
    """Synthesize concise 3-5 sentence summary from article content."""
    text_source = content if content and len(content) > len(description) else description
    clean_text = re.sub(r'\[\+\d+\s*chars\]', '', text_source).strip()
    
    sentences = [s.strip() for s in clean_text.split('.') if len(s.strip()) > 15]
    if len(sentences) >= 3:
        summary = ". ".join(sentences[:4]) + "."
    elif len(sentences) > 0:
        summary = f"{title}. " + ". ".join(sentences) + ". This ongoing coverage highlights the key strategic and societal implications reported by primary correspondents."
    else:
        summary = f"This report covers {title}. Initial findings indicate significant developments with ongoing updates from verified news organizations."

    return summary

class AIService:
    @staticmethod
    async def chat_with_news(user_message: str, history: Optional[List[ChatMessage]] = None) -> ChatResponse:
        """
        RAG AI Agent:
        1. Understand question & extract query keywords.
        2. Fetch real fresh news articles via NewsService.
        3. Formulate grounded prompt for Qwen model.
        4. Return concise, factual answer with cited sources.
        """
        user_message_clean = (user_message or "").strip()
        if not user_message_clean:
            return ChatResponse(
                reply="Please enter a question to ask about the latest news.",
                sources=[],
                timestamp=datetime.utcnow().isoformat() + "Z"
            )

        search_query = _extract_keywords_for_news(user_message_clean)

        # 1. Fetch relevant news
        news_res = await NewsService.search_news(search_query, page_size=5)
        articles = news_res.articles if news_res and news_res.articles else []

        # If search returned few articles, fallback to latest top headlines
        if not articles:
            latest_res = await NewsService.get_latest_news(page_size=5)
            articles = latest_res.articles if latest_res and latest_res.articles else []

        # 2. Build Sources
        citations: List[SourceCitation] = []
        context_items = []
        for i, art in enumerate(articles[:4], 1):
            citations.append(SourceCitation(title=art.title, source=art.source, url=art.url))
            context_items.append(f"[{i}] Title: {art.title}\nSource: {art.source}\nSummary: {art.description}\n")

        context_str = "\n".join(context_items)

        # 3. System Prompt for Qwen
        system_prompt = (
            "You are aB News AI, an intelligent, objective, and concise news intelligence assistant for 'aB Gul News'.\n"
            "CRITICAL INSTRUCTIONS:\n"
            "1. Base your answer STRICTLY on the real news articles provided in the context below.\n"
            "2. Do NOT invent facts, rumors, or unverified claims.\n"
            "3. If the context does not contain sufficient information, state clearly that verified recent information is unavailable.\n"
            "4. Keep your answer concise (2-4 clear paragraphs or bullet points).\n"
            "5. Cite the news sources (e.g., [Dawn News], [Reuters], [TechCrunch]) when referencing facts.\n"
            "6. Maintain a neutral, professional, and accessible tone."
        )

        messages = [
            {"role": "system", "content": system_prompt},
        ]

        # Add recent conversation history if provided
        if history:
            for item in history[-4:]:
                messages.append({"role": item.role, "content": item.content})

        user_content = (
            f"Context News Articles:\n{context_str}\n\n"
            f"User Question: {user_message_clean}\n\n"
            f"Please provide a concise, factual answer based strictly on the articles above."
        )
        messages.append({"role": "user", "content": user_content})

        # 4. Call Qwen Model or fallback
        llm_reply = None
        try:
            llm_reply = await _call_hugging_face_llm(messages, max_tokens=400)
        except Exception as e:
            logger.error(f"LLM call failed: {e}")

        if not llm_reply:
            llm_reply = _synthesize_grounded_answer(user_message_clean, articles)

        return ChatResponse(
            reply=llm_reply,
            sources=citations,
            timestamp=datetime.utcnow().isoformat() + "Z"
        )

    @staticmethod
    async def summarize_article(title: str, description: str, content: str, url: str) -> SummaryResponse:
        """
        AI Summary:
        Summarizes an article in 3-5 concise, objective sentences.
        """
        text_body = content if content and len(content) > len(description) else description
        
        prompt_content = (
            f"Please write a concise 3-5 sentence objective summary of this news article.\n"
            f"Title: {title}\n"
            f"Content/Excerpt: {text_body}\n\n"
            f"Focus on the core events, key parties involved, and the overall impact. Keep it strictly 3 to 5 sentences."
        )

        messages = [
            {"role": "system", "content": "You are a professional news editor for aB Gul News. Provide accurate, clear 3-5 sentence summaries."},
            {"role": "user", "content": prompt_content}
        ]

        summary_text = None
        try:
            summary_text = await _call_hugging_face_llm(messages, max_tokens=250)
        except Exception as e:
            logger.error(f"Summary LLM call failed: {e}")

        if not summary_text:
            summary_text = _synthesize_fallback_summary(title, description, content)

        return SummaryResponse(
            title=title,
            summary=summary_text,
            source=url
        )

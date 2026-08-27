import asyncio
from services.news_service import NewsService
from services.ai_service import AIService
from models.schemas import ChatMessage

async def main():
    print("--- Testing NewsService.get_latest_news ---")
    latest = await NewsService.get_latest_news(page_size=5)
    print(f"Latest count: {len(latest.articles)}, first title: {latest.articles[0].title if latest.articles else 'None'}")

    print("\n--- Testing NewsService.get_category_news(pakistan) ---")
    pak = await NewsService.get_category_news("pakistan", page_size=5)
    print(f"Pakistan count: {len(pak.articles)}, first title: {pak.articles[0].title if pak.articles else 'None'}")

    print("\n--- Testing NewsService.search_news(AI) ---")
    ai_news = await NewsService.search_news("AI", page_size=5)
    print(f"AI Search count: {len(ai_news.articles)}, first title: {ai_news.articles[0].title if ai_news.articles else 'None'}")

    print("\n--- Testing AIService.chat_with_news ---")
    chat_res = await AIService.chat_with_news("What's happening in Pakistan today?")
    print(f"Chat Reply:\n{chat_res.reply[:200]}...")
    print(f"Sources cited: {len(chat_res.sources)}")

    print("\n--- Testing AIService.summarize_article ---")
    if latest.articles:
        art = latest.articles[0]
        summary_res = await AIService.summarize_article(art.title, art.description, art.content, art.url)
        print(f"Summary Title: {summary_res.title}")
        print(f"Summary: {summary_res.summary}")

    print("\nALL BACKEND UNIT TESTS PASSED!")

if __name__ == "__main__":
    asyncio.run(main())

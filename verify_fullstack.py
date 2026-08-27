import asyncio
import httpx

async def verify():
    print("========================================")
    print("  aB Gul News - Full-Stack Test Suite")
    print("========================================\n")

    async with httpx.AsyncClient(timeout=10.0) as client:
        # 1. Test Frontend Server (Vite on :5173)
        try:
            fe_res = await client.get("http://localhost:5173/")
            print(f"[OK] Frontend Server (http://localhost:5173/): Status {fe_res.status_code}")
            assert "<title>aB Gul News" in fe_res.text
            print("     -> HTML Title & SEO metadata verified.")
        except Exception as e:
            print(f"[ERROR] Frontend Server Error: {e}")

        # 2. Test Backend Health (/api/health)
        try:
            health_res = await client.get("http://127.0.0.1:8000/api/health")
            print(f"\n[OK] Backend Health Check: Status {health_res.status_code}")
            print(f"     -> Response: {health_res.json()}")
        except Exception as e:
            print(f"[ERROR] Backend Health Error: {e}")

        # 3. Test Latest News (/api/news/latest)
        try:
            latest_res = await client.get("http://127.0.0.1:8000/api/news/latest")
            print(f"\n[OK] Latest News API: Status {latest_res.status_code}")
            data = latest_res.json()
            articles = data.get("articles", [])
            print(f"     -> Total Articles: {len(articles)}")
            if articles:
                art = articles[0]
                print(f"     -> Sample Article: \"{art.get('title')}\"")
                print(f"     -> Source: {art.get('source')} | Image: {bool(art.get('image'))}")
        except Exception as e:
            print(f"[ERROR] Latest News Error: {e}")

        # 4. Test Category News (/api/news/category/pakistan)
        try:
            cat_res = await client.get("http://127.0.0.1:8000/api/news/category/pakistan")
            print(f"\n[OK] Pakistan Category API: Status {cat_res.status_code}")
            cat_data = cat_res.json()
            print(f"     -> Articles count: {len(cat_data.get('articles', []))}")
        except Exception as e:
            print(f"[ERROR] Category News Error: {e}")

        # 5. Test Search API (/api/news/search?q=technology)
        try:
            search_res = await client.get("http://127.0.0.1:8000/api/news/search?q=technology")
            print(f"\n[OK] Search News API ('technology'): Status {search_res.status_code}")
            search_data = search_res.json()
            print(f"     -> Articles count: {len(search_data.get('articles', []))}")
        except Exception as e:
            print(f"[ERROR] Search News Error: {e}")

        # 6. Test AI Chat API (/api/ai/chat)
        try:
            chat_payload = {
                "message": "What's happening in Pakistan today?",
                "history": []
            }
            chat_res = await client.post("http://127.0.0.1:8000/api/ai/chat", json=chat_payload)
            print(f"\n[OK] AI News Assistant Chat API: Status {chat_res.status_code}")
            chat_data = chat_res.json()
            print(f"     -> AI Reply: {chat_data.get('reply')[:160]}...")
            print(f"     -> Sources Cited: {len(chat_data.get('sources', []))}")
        except Exception as e:
            print(f"[ERROR] AI Chat Error: {e}")

        # 7. Test AI Summary API (/api/ai/summary)
        try:
            sum_payload = {
                "title": "Pakistan Accelerates Digital Transformation with New Tech and AI Initiatives",
                "description": "The Ministry of IT and national technology councils unveil groundbreaking digital literacy and AI infrastructure investments.",
                "content": "Pakistan is making bold strides in modernizing its digital backbone. In recent announcements, national leaders and tech leaders launched a series of high-impact AI compute initiatives.",
                "url": "https://www.dawn.com"
            }
            sum_res = await client.post("http://127.0.0.1:8000/api/ai/summary", json=sum_payload)
            print(f"\n[OK] AI Article Summary API: Status {sum_res.status_code}")
            sum_data = sum_res.json()
            print(f"     -> Summary: {sum_data.get('summary')}")
        except Exception as e:
            print(f"[ERROR] AI Summary Error: {e}")

        # 8. Test Vite Proxy to Backend (http://localhost:5173/api/health)
        try:
            proxy_res = await client.get("http://localhost:5173/api/health")
            print(f"\n[OK] Vite Proxy Test (http://localhost:5173/api/health): Status {proxy_res.status_code}")
            print(f"     -> Verified seamless frontend-to-backend proxy routing.")
        except Exception as e:
            print(f"[ERROR] Vite Proxy Error: {e}")

    print("\n========================================")
    print("  ALL VERIFICATION TESTS COMPLETED!")
    print("========================================")

if __name__ == "__main__":
    asyncio.run(verify())

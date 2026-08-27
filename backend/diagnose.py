import asyncio
import os
import httpx
from dotenv import load_dotenv

load_dotenv()

NEWS_KEY = os.getenv("NEWS_API_KEY", "").strip()
HF_TOKEN = os.getenv("HF_TOKEN")
HF_MODEL = os.getenv("HF_MODEL", "Qwen/Qwen3.8-Flash-Next").strip()

async def test_newsapi():
    print("--- 1. Testing NewsAPI ---")
    if not NEWS_KEY:
        print("[ERROR] Configuration Error: NEWS_API_KEY is not configured in backend/.env. Please set NEWS_API_KEY to test NewsAPI.")
        return

    headers = {
        "X-Api-Key": NEWS_KEY,
        "User-Agent": "aBGulNews/1.0"
    }
    async with httpx.AsyncClient(timeout=15.0) as client:
        # Top headlines
        r1 = await client.get(
            "https://newsapi.org/v2/top-headlines",
            params={"country": "us"},
            headers=headers
        )
        print(f"Top-headlines status: {r1.status_code}")
        print(f"Top-headlines body: {r1.text[:300]}")

        # Everything / Search
        r2 = await client.get(
            "https://newsapi.org/v2/everything",
            params={"q": "Pakistan", "sortBy": "publishedAt"},
            headers=headers
        )
        print(f"Everything query status: {r2.status_code}")
        print(f"Everything body: {r2.text[:300]}")

async def test_hf():
    print("\n--- 2. Testing Hugging Face API ---")
    if not HF_TOKEN or not HF_TOKEN.strip():
        print("[ERROR] Configuration Error: HF_TOKEN is missing or not configured. Please set HF_TOKEN in backend/.env to test Hugging Face inference.")
        return

    token = HF_TOKEN.strip()
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

    # Test router chat completions
    async with httpx.AsyncClient(timeout=30.0) as client:
        # Try HF router chat
        payload = {
            "model": HF_MODEL,
            "messages": [{"role": "user", "content": "Hello, respond with 1 sentence."}],
            "max_tokens": 100
        }
        print(f"Testing HF Router chat endpoint with model {HF_MODEL}...")
        try:
            r_chat = await client.post(
                "https://router.huggingface.co/hf-inference/v1/chat/completions",
                headers=headers,
                json=payload
            )
            print(f"HF Router Chat status: {r_chat.status_code}, response: {r_chat.text[:300]}")
        except Exception as e:
            print(f"HF Router Chat error: {e}")

        # Try api-inference v1 chat completions
        print("Testing api-inference.huggingface.co v1 chat...")
        try:
            r_api = await client.post(
                "https://api-inference.huggingface.co/v1/chat/completions",
                headers=headers,
                json=payload
            )
            print(f"api-inference chat status: {r_api.status_code}, response: {r_api.text[:300]}")
        except Exception as e:
            print(f"api-inference chat error: {e}")

        # Try direct model inference
        print("Testing direct model inference...")
        try:
            r_dir = await client.post(
                f"https://api-inference.huggingface.co/models/{HF_MODEL}",
                headers=headers,
                json={"inputs": "Hello, respond with 1 sentence."}
            )
            print(f"Direct model status: {r_dir.status_code}, response: {r_dir.text[:300]}")
        except Exception as e:
            print(f"Direct model error: {e}")

async def main():
    await test_newsapi()
    await test_hf()

if __name__ == "__main__":
    asyncio.run(main())

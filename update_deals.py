import os
import json
import random
import urllib.parse
import requests

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
AMAZON_TAG = os.environ.get("AMAZON_TAG", "dealverseai-21")

with open("deals.json", "r", encoding="utf-8") as f:
    products = json.load(f)

random.shuffle(products)

def build_safe_url(item):
    if item.get("custom_url", "").strip():
        return item["custom_url"].strip()
    if item.get("asin", "").strip():
        return f"https://www.amazon.in/dp/{item['asin'].strip()}/?tag={AMAZON_TAG}"
    q = urllib.parse.quote_plus(item.get("search_query") or item["name"])
    return f"https://www.amazon.in/s?k={q}&tag={AMAZON_TAG}"

def refresh_with_gemini(items):
    if not GEMINI_API_KEY:
        for p in items:
            p["affiliate_url"] = build_safe_url(p)
        return items

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={GEMINI_API_KEY}"

    prompt = f"""
    You are an Indian Amazon Affiliate Marketing Expert. Refresh ONLY 'ai_verdict' and 'btn_text' for all {len(items)} products below to make them urgent and high-converting for Indian shoppers.
    Rules:
    1. Keep ALL other fields ('name', 'search_query', 'asin', 'custom_url', 'price', 'mrp', 'discount', 'category', 'emoji', 'img', 'rating', 'reviews') EXACTLY unchanged.
    2. Write a fresh, punchy 'ai_verdict' (max 42 characters).
    3. Set 'btn_text' to one of: "Buy on Amazon", "Grab Deal on Amazon", "Claim Deal on Amazon", "Check Deal on Amazon".
    
    Products: {json.dumps(items, ensure_ascii=False)}
    Return ONLY a valid JSON array with no markdown formatting.
    """

    try:
        response = requests.post(
            url,
            json={"contents": [{"parts": [{"text": prompt}]}]},
            timeout=45
        )
        raw_text = response.json()["candidates"][0]["content"]["parts"][0]["text"]
        clean_json = raw_text.replace("```json", "").replace("```", "").strip()
        updated = json.loads(clean_json)
        if isinstance(updated, list) and len(updated) == len(items):
            for p in updated:
                p["affiliate_url"] = build_safe_url(p)
            return updated
    except Exception as e:
        print("Gemini API fallback used:", e)

    for p in items:
        p["affiliate_url"] = build_safe_url(p)
    return items

final_deals = refresh_with_gemini(products)

with open("deals.json", "w", encoding="utf-8") as f:
    json.dump(final_deals, f, indent=2, ensure_ascii=False)

print(f"Successfully updated {len(final_deals)} Amazon cards with tag={AMAZON_TAG}")

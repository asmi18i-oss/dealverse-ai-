import os
import json
import requests

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
AMAZON_TAG = os.environ.get("AMAZON_TAG", "dealverse-21")

with open("deals.json", "r", encoding="utf-8") as f:
    products = json.load(f)

def refresh_with_gemini(items):
    if not GEMINI_API_KEY:
        for p in items:
            p["affiliate_url"] = f"https://www.amazon.in/dp/{p['asin']}/?tag={AMAZON_TAG}"
        return items

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={GEMINI_API_KEY}"

    prompt = f"""
    You are an Indian Amazon Affiliate Marketing Expert. Refresh the 'ai_verdict' and 'btn_text' for all {len(items)} products below to make them high-converting, urgent, and engaging for Indian shoppers.
    Rules:
    1. Keep 'name', 'price', 'mrp', 'discount', 'asin', 'category', 'img', 'rating', 'reviews' EXACTLY unchanged.
    2. Set 'affiliate_url' strictly to: "https://www.amazon.in/dp/" + asin + "/?tag={AMAZON_TAG}"
    3. Write a fresh, punchy 'ai_verdict' (max 42 characters).
    4. Set 'btn_text' to one of: "⚡ GET DEAL ON AMAZON", "🔥 CLAIM ON AMAZON", "⚡ GRAB DEAL ON AMAZON".
    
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
            return updated
    except Exception as e:
        print("Gemini API fallback used:", e)

    for p in items:
        p["affiliate_url"] = f"https://www.amazon.in/dp/{p['asin']}/?tag={AMAZON_TAG}"
    return items

final_deals = refresh_with_gemini(products)

with open("deals.json", "w", encoding="utf-8") as f:
    json.dump(final_deals, f, indent=2, ensure_ascii=False)

print(f"Successfully updated {len(final_deals)} Amazon cards with tag={AMAZON_TAG}")

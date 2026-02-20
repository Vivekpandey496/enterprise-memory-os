import requests
from bs4 import BeautifulSoup
import json

# 1) URL of the FAQ page
faq_url = "https://global.almosafer.com/en/faq"

# 2) Make the HTTP request
response = requests.get(faq_url, headers={
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
})
html = response.text

# 3) Parse with BeautifulSoup
soup = BeautifulSoup(html, "html.parser")

# 4) Find FAQ items
# This may vary depending on how HTML is structured.
# Use browser DevTools to inspect FAQ block once first.
faq_items = soup.find_all("div", class_="faq-item")

faqs = []
for item in faq_items:
    # Find question
    q_tag = item.find("h3") or item.find("button")
    question = q_tag.get_text(strip=True) if q_tag else ""

    # Find answer
    a_tag = item.find("p")
    answer = a_tag.get_text(strip=True) if a_tag else ""

    if question and answer:
        faqs.append({
            "question": question,
            "answer": answer
        })

# 5) Save to JSON file
with open("almosafer_faq.json", "w", encoding="utf-8") as f:
    json.dump(faqs, f, indent=2, ensure_ascii=False)

print(f"Extracted {len(faqs)} FAQ entries")


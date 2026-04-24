import requests
from bs4 import BeautifulSoup
import re
import json

#  Helper: clean raw text 
def clean_text(text):
    text = re.sub(r'\[.*?\]', '', text)   # remove [1], [citation needed]
    text = re.sub(r'\s+', ' ', text)      # collapse whitespace
    text = text.strip()
    return text

#  Scraper 1: Wikipedia 
def scrape_wikipedia(page_title, topic_label):
    url = f"https://en.wikipedia.org/wiki/{page_title}"
    headers = {"User-Agent": "Mozilla/5.0 (NLP-Research-Bot)"}
    response = requests.get(url, headers=headers, timeout=10)
    soup = BeautifulSoup(response.text, "html.parser")

    for tag in soup.select("sup, .reference, .mw-editsection, table"):
        tag.decompose()

    content_div = soup.find("div", {"id": "mw-content-text"})
    paragraphs = content_div.find_all("p")[:6]
    text = " ".join(clean_text(p.get_text()) for p in paragraphs if len(p.get_text()) > 80)

    return {
        "source": "Wikipedia",
        "url": url,
        "topic": topic_label,
        "content": text
    }

#  Scraper 2: General Blog / Article 
def scrape_article(url, source_name, topic_label):
    headers = {"User-Agent": "Mozilla/5.0 (NLP-Research-Bot)"}
    response = requests.get(url, headers=headers, timeout=10)
    soup = BeautifulSoup(response.text, "html.parser")

    for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
        tag.decompose()

    paragraphs = soup.find_all("p")
    text = " ".join(clean_text(p.get_text()) for p in paragraphs if len(p.get_text()) > 60)
    text = text[:2500]

    return {
        "source": source_name,
        "url": url,
        "topic": topic_label,
        "content": text
    }

# Run all scrapers 
if __name__ == "__main__":
    corpus = []

    print("Scraping Wikipedia pages...")
    corpus.append(scrape_wikipedia("Artificial_intelligence",    "Artificial Intelligence Overview"))
    corpus.append(scrape_wikipedia("Machine_learning",           "Machine Learning"))
    corpus.append(scrape_wikipedia("Deep_learning",              "Deep Learning"))
    corpus.append(scrape_wikipedia("Natural_language_processing","Natural Language Processing"))

    print("Scraping blog article...")
    corpus.append(scrape_article(
        "https://en.wikipedia.org/wiki/Applications_of_artificial_intelligence",
        "Blog – Wikipedia",
        "Applications of AI"
    ))

    with open("corpus.json", "w", encoding="utf-8") as f:
        json.dump(corpus, f, indent=2, ensure_ascii=False)

    print(f"Corpus saved with {len(corpus)} documents.")
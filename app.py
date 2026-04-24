from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import json
import re

app = Flask(__name__, static_folder="static")
CORS(app)

# ── Load corpus once at startup ──────────────────────────────────
with open("corpus.json", "r", encoding="utf-8") as f:
    CORPUS = json.load(f)

# ── Keyword search through corpus ────────────────────────────────
def search_corpus(query):
    query_words = set(re.findall(r'\w+', query.lower()))
    stop_words  = {"what", "is", "the", "are", "a", "of", "in", "how", "does", "do", "tell", "me", "about"}
    keywords    = query_words - stop_words

    results = []
    for doc in CORPUS:
        combined = (doc["topic"] + " " + doc["content"]).lower()
        score    = sum(1 for kw in keywords if kw in combined)
        if score > 0:
            results.append((score, doc))

    results.sort(key=lambda x: x[0], reverse=True)
    return [doc for _, doc in results[:3]]

# ── Simple extractive answer generator ──────────────────────────
def generate_answer(query, docs):
    if not docs:
        return "Sorry, I couldn't find relevant information in the corpus for that query."

    answer_parts = []
    for doc in docs:
        sentences = re.split(r'(?<=[.!?]) +', doc["content"])
        query_words = set(re.findall(r'\w+', query.lower()))
        best = sorted(sentences, key=lambda s: sum(1 for w in query_words if w in s.lower()), reverse=True)
        top_sent = best[:3]
        answer_parts.append(f"[{doc['source']} – {doc['topic']}]\n" + " ".join(top_sent))

    return "\n\n".join(answer_parts)

# ── Routes ───────────────────────────────────────────────────────
@app.route("/")
def index():
    return send_from_directory("static", "index.html")

@app.route("/api/ask", methods=["POST"])
def ask():
    data  = request.get_json()
    query = data.get("question", "").strip()
    if not query:
        return jsonify({"error": "Empty question"}), 400
    docs   = search_corpus(query)
    answer = generate_answer(query, docs)
    return jsonify({"answer": answer, "sources_used": len(docs)})

@app.route("/api/corpus")
def get_corpus():
    return jsonify(CORPUS)

if __name__ == "__main__":
    app.run(debug=True, port=5000)
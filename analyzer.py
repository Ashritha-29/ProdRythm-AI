import re
from collections import Counter

from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from ml_models import classify_category_ml

_vader = SentimentIntensityAnalyzer()

# ---- RULE-BASED: keyword lists (not machine learning) ----
CATEGORY_KEYWORDS = {
    "Bug": ["bug", "crash", "error", "broken", "fail", "not working", "doesn't work",
            "freeze", "glitch", "stuck", "lost data", "can't login", "cannot login"],
    "Billing": ["billing", "charge", "charged", "invoice", "refund", "payment",
                "price", "pricing", "subscription", "overcharged", "renewal"],
    "Performance": ["slow", "lag", "loading", "performance", "takes forever",
                    "timeout", "delay", "speed"],
    "UI/UX": ["ui", "ux", "design", "layout", "confusing", "navigation", "button",
              "interface", "hard to find", "intuitive", "clutter", "menu"],
    "Customer Support": ["support", "agent", "response time", "no reply", "helpdesk",
                         "ticket", "customer service", "waiting for reply"],
    "Feature Request": ["add", "wish", "would love", "please add", "feature",
                        "should have", "need option", "integration", "support for",
                        "it would be great", "missing"],
}

URGENT_WORDS = ["crash", "data loss", "lost data", "security", "hacked", "urgent",
                "charged twice", "overcharged", "can't login", "cannot login",
                "unable to login", "blocking", "unusable", "immediately", "asap"]

EXTRA_STOP_WORDS = {"app", "like", "just", "really", "use", "using", "used",
                    "would", "could", "get", "got", "also", "one", "make", "very"}


def analyze_sentiment(text: str):
    """REAL NLP: VADER lexicon + rules sentiment model. Returns (label, score)."""
    score = _vader.polarity_scores(text)["compound"]
    if score >= 0.05:
        return "Positive", score
    if score <= -0.05:
        return "Negative", score
    return "Neutral", score


def classify_category(text: str) -> str:
    """RULE-BASED: counts keyword matches per category; highest wins."""
    text = text.lower()
    scores = {
        cat: sum(1 for kw in kws if kw in text)
        for cat, kws in CATEGORY_KEYWORDS.items()
    }
    best = max(scores, key=scores.get)
    return best if scores[best] > 0 else "Other"


def detect_priority(text: str, sentiment: str, category: str, rating: int) -> str:
    """RULE-BASED: points system -> High / Medium / Low."""
    text = text.lower()
    points = 0
    if any(word in text for word in URGENT_WORDS):
        points += 3
    if sentiment == "Negative":
        points += 1
    if rating is not None and rating <= 2:
        points += 1
    if category in ("Bug", "Billing", "Performance"):
        points += 1
    if points >= 3:
        return "High"
    if points == 2:
        return "Medium"
    return "Low"


def extract_keywords(text: str, top_n: int = 5) -> str:
    """Frequency-based keywords (stop words removed). Not machine learning."""
    words = re.findall(r"[a-z]{3,}", text.lower())
    stop = ENGLISH_STOP_WORDS.union(EXTRA_STOP_WORDS)
    counts = Counter(w for w in words if w not in stop)
    return ", ".join(w for w, _ in counts.most_common(top_n))


def summarize(text: str, max_chars: int = 140) -> str:
    """Extractive summary: first sentence, trimmed. Not generative AI."""
    first = re.split(r"(?<=[.!?])\s+", text.strip())[0]
    return first if len(first) <= max_chars else first[: max_chars - 3] + "..."


def analyze_feedback(title: str, description: str, rating: int = 3) -> dict:
    """Run every analysis step and return results ready to store."""
    full_text = f"{title}. {description}"
    sentiment, score = analyze_sentiment(full_text)
    category = classify_category_ml(full_text)
    return {
        "sentiment": sentiment,
        "sentiment_score": round(score, 3),
        "category": category,
        "priority": detect_priority(full_text, sentiment, category, rating),
        "keywords": extract_keywords(full_text),
        "summary": summarize(description),
    }
from functools import lru_cache

import numpy as np

CATEGORY_EXAMPLES = {
    "Bug": [
        "The application crashes and shows an error message.",
        "A feature stopped working and the screen is stuck.",
        "My data got lost after I clicked save.",
        "Something is broken and does not respond when I use it.",
        "The system throws an exception and I cannot continue.",
    ],
    "Feature Request": [
        "I would like you to build a new option for this.",
        "It would be helpful if the product supported an additional capability.",
        "Please consider adding an integration with another tool.",
        "We are missing a function that our team needs.",
        "Can you introduce a new setting so we can customise this?",
    ],
    "Billing": [
        "I was charged the wrong amount for my plan.",
        "My payment went through twice and I need my money back.",
        "The invoice does not match what I agreed to pay.",
        "The subscription price changed without notice.",
        "I cancelled but I am still being billed.",
    ],
    "UI/UX": [
        "The screen layout is confusing and hard to understand.",
        "I cannot figure out where to find this setting.",
        "The design is cluttered and difficult to navigate.",
        "The text and colours are hard to read.",
        "The workflow needs too many steps to complete a simple action.",
    ],
    "Performance": [
        "The page takes a very long time to load.",
        "Everything is slow and laggy when I use it.",
        "The application becomes unresponsive with large amounts of data.",
        "There is a long delay before results appear.",
        "It freezes for a while whenever many people use it at once.",
    ],
    "Customer Support": [
        "The support team has not replied to my request.",
        "I waited a long time to get help from an agent.",
        "The person I talked to could not solve my problem.",
        "Nobody answers my emails or chat messages.",
        "The helpdesk was rude and unhelpful.",
    ],
    "Other": [
        "I really enjoy using this product, thanks.",
        "I have a general question about the company.",
        "Just sharing some positive thoughts about my experience.",
        "Where can I learn more about your services?",
        "Thank you to everyone on the team.",
    ],
}

_cache = {}


@lru_cache(maxsize=1)
def get_model():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer("all-MiniLM-L6-v2")


def embed(texts):
    """Turn texts into meaning vectors (cached so repeated texts are instant)."""
    texts = list(texts)
    missing = [t for t in set(texts) if t not in _cache]
    if missing:
        vectors = get_model().encode(missing, normalize_embeddings=True)
        for t, v in zip(missing, vectors):
            _cache[t] = v
    return np.array([_cache[t] for t in texts])


@lru_cache(maxsize=1)
def _prototypes():
    return {cat: embed(examples) for cat, examples in CATEGORY_EXAMPLES.items()}


def classify_category_ml(text: str) -> str:
    """Zero-shot classification: pick the category whose examples are closest in meaning."""
    v = embed([text])[0]
    scores = {cat: float(np.max(vecs @ v)) for cat, vecs in _prototypes().items()}
    return max(scores, key=scores.get)
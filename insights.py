import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

PRIORITY_SCORE = {"High": 3, "Medium": 2, "Low": 1}
DEFAULT_EFFORT = {"Bug": 2, "Billing": 2, "Performance": 4, "UI/UX": 3,
                  "Feature Request": 4, "Customer Support": 3, "Other": 3}

QUESTIONS = [
    "What are customers complaining about the most?",
    "Which feature should we build next?",
    "What is the biggest usability problem?",
    "What changed in customer sentiment this month?",
    "Summarise the top five customer concerns.",
]


# ---------- Similar-complaint grouping (ML/NLP: TF-IDF + cosine similarity) ----------
def group_similar(df: pd.DataFrame, threshold: float = 0.5) -> pd.DataFrame:
    df = df.reset_index(drop=True).copy()
    texts = (df["title"] + ". " + df["description"]).tolist()
    tfidf = TfidfVectorizer(stop_words="english").fit_transform(texts)
    sim = cosine_similarity(tfidf)
    group = [-1] * len(df)
    gid = 0
    for i in range(len(df)):
        if group[i] != -1:
            continue
        for j in range(i, len(df)):
            if group[j] == -1 and sim[i][j] >= threshold:
                group[j] = gid
        gid += 1
    df["group_id"] = group
    return df


def build_issue_groups(df: pd.DataFrame, threshold: float = 0.5) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame()
    g = group_similar(df, threshold)
    rows = []
    for gid, part in g.groupby("group_id"):
        rows.append({
            "group_id": gid,
            "issue": part["title"].mode().iloc[0],
            "category": part["category"].mode().iloc[0],
            "product": part["product"].mode().iloc[0],
            "reports": len(part),
            "high_priority": int((part["priority"] == "High").sum()),
            "avg_rating": round(part["rating"].mean(), 1),
            "negative_share": round((part["sentiment"] == "Negative").mean(), 2),
            "impact": round(part["priority"].map(PRIORITY_SCORE).mean(), 1),
        })
    return pd.DataFrame(rows).sort_values("reports", ascending=False).reset_index(drop=True)


def actionable_groups(groups: pd.DataFrame) -> pd.DataFrame:
    """Keep groups that are problems or feature requests (drop praise)."""
    if groups.empty:
        return groups
    mask = (
        (groups["negative_share"] >= 0.5)
        | (groups["avg_rating"] <= 2.9)
        | (groups["category"] == "Feature Request")
    )
    return groups[mask].reset_index(drop=True)


def complaints(groups: pd.DataFrame) -> pd.DataFrame:
    if groups.empty:
        return groups
    mask = ((groups["negative_share"] >= 0.5) | (groups["avg_rating"] <= 2.9)) & (
        groups["category"] != "Feature Request"
    )
    return groups[mask].sort_values("reports", ascending=False)


# ---------- RICE prioritisation (formula-based, not ML) ----------
def _reason(r) -> str:
    return (f"{int(r['reports'])} similar reports ({int(r['high_priority'])} high priority), "
            f"avg rating {r['avg_rating']}, impact {r['impact']}/3, "
            f"effort {int(r['effort'])}/5 -> RICE {r['rice']}")


def add_rice(groups: pd.DataFrame) -> pd.DataFrame:
    d = groups.copy()
    if d.empty:
        return d
    if "effort" not in d.columns:
        d["effort"] = d["category"].map(DEFAULT_EFFORT).fillna(3)
    d["confidence"] = (0.5 + 0.1 * d["reports"]).clip(upper=1.0).round(2)
    d["rice"] = (d["reports"] * d["impact"] * d["confidence"] / d["effort"]).round(1)
    pct = d["rice"].rank(pct=True, method="max")
    d["suggested_priority"] = pct.apply(
        lambda p: "High" if p > 0.67 else ("Medium" if p > 0.34 else "Low"))
    d["reason"] = d.apply(_reason, axis=1)
    return d.sort_values("rice", ascending=False).reset_index(drop=True)


# ---------- Module 6: template-based insights (NOT an LLM) ----------
def _lines(rows: pd.DataFrame) -> str:
    return "\n".join(f"- **{r['issue']}**: {r['reports']} reports ({r['category']})"
                     for _, r in rows.iterrows())


def answer_question(question: str, df: pd.DataFrame) -> str:
    if df.empty:
        return "No feedback available yet."
    df = df.copy()
    df["date"] = pd.to_datetime(df["created_at"])
    groups = build_issue_groups(df)
    comp = complaints(groups)
    ranked = add_rice(actionable_groups(groups))

    if question == QUESTIONS[0]:
        return "Top complaints:\n" + _lines(comp.head(3)) if not comp.empty else "No complaints found."

    if question == QUESTIONS[1]:
        feats = ranked[ranked["category"] == "Feature Request"]
        if feats.empty:
            return "No feature requests found."
        top = feats.iloc[0]
        return f"Build next: **{top['issue']}**.\n\nWhy: {top['reason']}"

    if question == QUESTIONS[2]:
        ux = comp[comp["category"] == "UI/UX"]
        if ux.empty:
            return "No significant usability problems found."
        return "Biggest usability problems:\n" + _lines(ux.head(2))

    if question == QUESTIONS[3]:
        now = df["date"].max()
        recent = df[df["date"] > now - pd.Timedelta(days=30)]
        prev = df[(df["date"] <= now - pd.Timedelta(days=30))
                  & (df["date"] > now - pd.Timedelta(days=60))]
        if recent.empty or prev.empty:
            return "Not enough history to compare the last 30 days with the 30 days before."
        neg_r = (recent["sentiment"] == "Negative").mean() * 100
        neg_p = (prev["sentiment"] == "Negative").mean() * 100
        return (f"Last 30 days: {neg_r:.0f}% negative, avg rating {recent['rating'].mean():.2f} "
                f"({len(recent)} items).\n\nPrevious 30 days: {neg_p:.0f}% negative, "
                f"avg rating {prev['rating'].mean():.2f} ({len(prev)} items).\n\n"
                f"Change in negative share: {neg_r - neg_p:+.0f} percentage points.")

    if question == QUESTIONS[4]:
        return "Top 5 customer concerns:\n" + _lines(comp.head(5)) if not comp.empty else "No concerns found."

    return "Unknown question."
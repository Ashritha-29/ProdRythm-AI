<<<<<<< HEAD
# ProdRythm-AI
=======
#  ProdRythm AI
>>>>>>> 205571d (Add README, ML classifier, evaluation and screenshots)

**Turning customer voices into smarter product decisions.**

ProdRythm AI is an MVP that converts unstructured customer feedback into prioritised product
decisions: it analyses feedback with NLP, groups similar complaints, ranks work with a RICE model
and tracks tasks on a simple roadmap board. Built by Ashritha as a product-management and
AI/ML portfolio project. All data is **synthetic** (a fictional SaaS called "TaskFlow").

<<<<<<< HEAD
=======
![Dashboard](docs/screenshots/dashboard.png)

>>>>>>> 205571d (Add README, ML classifier, evaluation and screenshots)
## Problem
Product teams receive feedback from many channels, but it is scattered and repetitive. It is hard to see
what customers dislike, which problems repeat, and what to build next.

## What is implemented (MVP)
| Module | Feature | Technique |
|---|---|---|
| Feedback management | Submission form, history, filters, SQLite storage | Streamlit, SQLite |
| AI analysis | Sentiment (Positive / Negative / Neutral) | **VADER** (pretrained lexicon-based NLP model) |
| AI analysis | Category classification | **Zero-shot sentence embeddings** (`all-MiniLM-L6-v2`), compared against a keyword baseline |
| AI analysis | Similar-issue grouping | **Sentence embeddings + cosine similarity** |
| AI analysis | Priority (High / Medium / Low) | Rule-based points system |
| AI analysis | Keywords, summary | Word frequency; first-sentence extractive summary (not ML) |
| Analytics | Dashboard with filters: totals, sentiment, categories, priority, trends, top issues, top feature requests | Pandas, Plotly |
| Prioritisation | RICE scoring with editable effort and plain-language explanation | Formula-based |
| Roadmap | Convert issues to tasks; Backlog / To Do / In Progress / Completed; sprint assignment | SQLite, Streamlit |
| AI Insights | Answers to 5 common PM questions | **Template-based on computed data, not an LLM** |

## Model evaluation (category classification)
Evaluated on 28 hand-written, unseen sentences (4 per category) that deliberately avoid obvious keywords.

| Method | Accuracy |
|---|---|
| Keyword rules | 11/28 = 39% |
| Sentence-embedding model (zero-shot) | 23/28 = 82% |

Caveats: the test set is small, so results are indicative rather than statistically robust, and the test
sentences were written to be hard for keyword rules. The remaining errors are mostly between neighbouring
categories (for example UI/UX vs Performance). Sentiment (VADER) has not been formally evaluated.

## Architecture
Streamlit UI -> analysis engine (`analyzer.py`, `ml_models.py`) -> SQLite (`database.py`)
-> grouping, RICE and insights (`insights.py`) -> dashboard, prioritisation, roadmap pages.

## Product documentation
- [Product Requirements Document](docs/PRD.md): problem, personas, requirements, user stories,
  acceptance criteria, RICE model, KPIs, risks.

<<<<<<< HEAD
## Run locally
=======
## Run locally
>>>>>>> 205571d (Add README, ML classifier, evaluation and screenshots)

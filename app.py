import pandas as pd
import plotly.express as px
import streamlit as st

from analyzer import analyze_feedback
from database import (add_feedback, add_task, get_all_feedback, get_tasks,
                      init_db, update_task)
from insights import (QUESTIONS, actionable_groups, add_rice, answer_question,
                      build_issue_groups, complaints)
import plotly.io as pio
pio.templates.default = "plotly_white"
px.defaults.color_discrete_sequence = ["#6C5CE7", "#00B894", "#FDCB6E", "#E17055", "#0984E3", "#A29BFE"]

st.set_page_config(page_title="ProdRythm AI", page_icon="🎯", layout="wide")
init_db()
st.markdown("""
<style>
#MainMenu, footer {visibility: hidden;}
.block-container {padding-top: 1.5rem; max-width: 1250px;}
[data-testid="stSidebar"] {background: #1E1B3A;}
[data-testid="stSidebar"] * {color: #FFFFFF !important;}
[data-testid="stMetric"] {background:#F4F3FF; padding:14px 16px; border-radius:12px; border:1px solid #E4E1FF;}
[data-testid="stToolbar"] {visibility: hidden;}
h1, h2, h3 {color:#1E1B3A; font-weight:700;}
[data-testid="stFormSubmitButton"] button, .stButton > button {
    background:#6C5CE7; color:#FFFFFF; border:0; border-radius:8px; padding:0.5rem 1.2rem;}
[data-testid="stFormSubmitButton"] button:hover, .stButton > button:hover {background:#5847D6; color:#FFFFFF;}
</style>
""", unsafe_allow_html=True)

PRODUCTS = ["Mobile App", "Web Dashboard", "Reports", "Notifications",
            "Billing & Subscription", "Integrations", "Onboarding"]
FEEDBACK_TYPES = ["Complaint", "Suggestion", "Praise", "Question", "Bug Report"]
STATUSES = ["Backlog", "To Do", "In Progress", "Completed"]
SPRINTS = ["Unassigned", "Sprint 1", "Sprint 2", "Sprint 3"]
SENT_COLORS = {"Positive": "#2ca02c", "Negative": "#d62728", "Neutral": "#7f7f7f"}

st.sidebar.title("🎯 ProdRythm AI")
st.sidebar.caption("Turning customer voices into smarter product decisions.")
page = st.sidebar.radio("Navigate", [
    "Dashboard", "Submit Feedback", "Feedback History",
    "Prioritisation", "Roadmap", "AI Insights"])


def show(fig):
    fig.update_layout(margin=dict(t=50, b=20, l=10, r=10), height=340)
    st.plotly_chart(fig, use_container_width=True)


def load_df():
    df = get_all_feedback()
    if not df.empty:
        df["date"] = pd.to_datetime(df["created_at"])
    return df


# ---------- Dashboard ----------
def dashboard_page():
    st.header("Product Analytics Dashboard")
    df = load_df()
    if df.empty:
        st.info("No feedback yet. Run seed_data.py or submit feedback.")
        return

    c1, c2, c3 = st.columns(3)
    products = c1.multiselect("Product", sorted(df["product"].unique()))
    cats = c2.multiselect("Category", sorted(df["category"].unique()))
    min_d, max_d = df["date"].dt.date.min(), df["date"].dt.date.max()
    date_range = c3.date_input("Date range", (min_d, max_d), min_value=min_d, max_value=max_d)

    d = df.copy()
    if products:
        d = d[d["product"].isin(products)]
    if cats:
        d = d[d["category"].isin(cats)]
    if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
        d = d[(d["date"].dt.date >= date_range[0]) & (d["date"].dt.date <= date_range[1])]
    if d.empty:
        st.warning("No feedback matches these filters.")
        return

    total = len(d)
    pos, neg, neu = [(d["sentiment"] == s).sum() for s in ("Positive", "Negative", "Neutral")]
    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("Total feedback", total)
    k2.metric("Positive", f"{pos} ({pos / total:.0%})")
    k3.metric("Negative", f"{neg} ({neg / total:.0%})")
    k4.metric("Neutral", f"{neu} ({neu / total:.0%})")
    k5.metric("Avg rating", f"{d['rating'].mean():.2f} / 5")

    a, b = st.columns(2)
    with a:
        s = d["sentiment"].value_counts().rename_axis("sentiment").reset_index(name="count")
        show(px.pie(s, names="sentiment", values="count", hole=0.5, color="sentiment",
                    color_discrete_map=SENT_COLORS, title="Sentiment split"))
    with b:
        c = d["category"].value_counts().rename_axis("category").reset_index(name="count")
        show(px.bar(c, x="category", y="count", title="Feedback by category"))

    a, b = st.columns(2)
    with a:
        p = d["priority"].value_counts().rename_axis("priority").reset_index(name="count")
        show(px.bar(p, x="priority", y="count", color="priority",
                    category_orders={"priority": ["High", "Medium", "Low"]},
                    color_discrete_map={"High": "#d62728", "Medium": "#ff7f0e", "Low": "#2ca02c"},
                    title="Priority-wise feedback"))
    with b:
        w = d.groupby([pd.Grouper(key="date", freq="W"), "sentiment"]).size().reset_index(name="count")
        show(px.line(w, x="date", y="count", color="sentiment", markers=True,
                     color_discrete_map=SENT_COLORS, title="Feedback over time (weekly)"))

    a, b = st.columns(2)
    with a:
        t = d.groupby(pd.Grouper(key="date", freq="W"))["rating"].mean().dropna().reset_index()
        show(px.line(t, x="date", y="rating", markers=True, range_y=[1, 5],
                     title="Customer satisfaction trend (avg rating, weekly)"))
    groups = build_issue_groups(d)
    with b:
        comp = complaints(groups).head(8)
        if not comp.empty:
            show(px.bar(comp.sort_values("reports"), x="reports", y="issue", orientation="h",
                        color="category", title="Most reported issues"))
    feats = groups[groups["category"] == "Feature Request"].head(5) if not groups.empty else groups
    if not feats.empty:
        show(px.bar(feats.sort_values("reports"), x="reports", y="issue", orientation="h",
                    title="Most requested features"))


# ---------- Submit Feedback ----------
def submit_page():
    st.header("Submit Customer Feedback")
    st.caption("Demo product: TaskFlow (a fictional project-management SaaS). All data is synthetic.")
    with st.form("feedback_form", clear_on_submit=True):
        title = st.text_input("Feedback title *")
        description = st.text_area("Detailed description *", height=150)
        col1, col2 = st.columns(2)
        feedback_type = col1.selectbox("Feedback type", FEEDBACK_TYPES)
        product = col2.selectbox("Product / feature", PRODUCTS)
        rating = st.slider("Customer rating", 1, 5, 3)
        submitted = st.form_submit_button("Submit feedback")

    if submitted:
        if not title.strip() or not description.strip():
            st.error("Please fill in both the title and the description.")
            return
        result = analyze_feedback(title, description, rating)
        add_feedback({"title": title.strip(), "description": description.strip(),
                      "feedback_type": feedback_type, "product": product,
                      "rating": rating, **result})
        st.success("Feedback saved and analysed!")
        c1, c2, c3 = st.columns(3)
        c1.metric("Sentiment", result["sentiment"], f"{result['sentiment_score']}")
        c2.metric("Category", result["category"])
        c3.metric("Priority", result["priority"])
        st.write(f"**Keywords:** {result['keywords']}")
        st.write(f"**Summary:** {result['summary']}")


# ---------- Feedback History ----------
def history_page():
    st.header("Feedback History")
    df = get_all_feedback()
    if df.empty:
        st.info("No feedback yet.")
        return
    c1, c2, c3 = st.columns(3)
    sentiments = c1.multiselect("Sentiment", sorted(df["sentiment"].unique()))
    categories = c2.multiselect("Category", sorted(df["category"].unique()))
    priorities = c3.multiselect("Priority", ["High", "Medium", "Low"])
    if sentiments:
        df = df[df["sentiment"].isin(sentiments)]
    if categories:
        df = df[df["category"].isin(categories)]
    if priorities:
        df = df[df["priority"].isin(priorities)]
    st.caption(f"Showing {len(df)} feedback items")
    st.dataframe(df[["created_at", "title", "product", "rating", "sentiment",
                     "category", "priority", "summary", "keywords"]],
                 use_container_width=True, hide_index=True)


# ---------- Prioritisation ----------
def prioritisation_page():
    st.header("Product Prioritisation (RICE)")
    df = get_all_feedback()
    if df.empty:
        st.info("No feedback yet.")
        return

    threshold = st.slider("Grouping strictness (semantic similarity)", 0.4, 0.9, 0.65, 0.05,
                          help="Higher = only near-identical feedback is grouped together.")
    base = add_rice(actionable_groups(build_issue_groups(df, threshold)))
    if base.empty:
        st.info("No actionable issues found.")
        return

    st.caption("RICE = (Reach × Impact × Confidence) ÷ Effort. Reach = number of similar reports "
               "(grouped by semantic similarity using sentence embeddings). Impact comes from priority levels. "
               "Edit **Effort** (1 = easy, 5 = hard); the ranking updates automatically.")
    edited = st.data_editor(
        base[["issue", "category", "reports", "high_priority", "impact", "effort"]],
        hide_index=True, use_container_width=True, key=f"effort_editor_{threshold}",
        disabled=["issue", "category", "reports", "high_priority", "impact"],
        column_config={"effort": st.column_config.NumberColumn("Effort (1-5)", min_value=1, max_value=5, step=1)})
    base["effort"] = edited["effort"].values
    ranked = add_rice(base)

    st.subheader("Ranked backlog")
    st.dataframe(ranked[["issue", "category", "reports", "impact", "confidence", "effort",
                         "rice", "suggested_priority"]],
                 use_container_width=True, hide_index=True)
    show(px.bar(ranked.head(10).sort_values("rice"), x="rice", y="issue", orientation="h",
                color="suggested_priority", title="Top items by RICE score"))

    st.subheader("Why these items?")
    for _, r in ranked.head(5).iterrows():
        st.markdown(f"**{r['issue']}** ({r['suggested_priority']}): {r['reason']}")

    st.subheader("Turn feedback into a task")
    choice = st.selectbox("Select an item", ranked["issue"])
    if st.button("Create task"):
        row = ranked[ranked["issue"] == choice].iloc[0]
        title = f"[{row['category']}] {row['issue']}"
        existing = get_tasks()
        if not existing.empty and title in existing["title"].values:
            st.warning("A task for this item already exists.")
        else:
            add_task({"title": title, "description": str(row["reason"]),
                      "category": str(row["category"]), "priority": str(row["suggested_priority"]),
                      "rice_score": float(row["rice"])})
            st.success("Task added to the Backlog. Open the Roadmap page.")


# ---------- Roadmap ----------
def roadmap_page():
    st.header("Product Roadmap and Task Board")
    tasks = get_tasks()
    if tasks.empty:
        st.info("No tasks yet. Create some on the Prioritisation page.")
        return
    view = st.selectbox("Sprint view", ["All"] + SPRINTS)
    if view != "All":
        tasks = tasks[tasks["sprint"] == view]
    cols = st.columns(len(STATUSES))
    for col, status in zip(cols, STATUSES):
        subset = tasks[tasks["status"] == status]
        col.subheader(f"{status} ({len(subset)})")
        for _, t in subset.iterrows():
            with col.container(border=True):
                st.markdown(f"**{t['title']}**")
                st.caption(f"{t['priority']} priority | RICE {t['rice_score']}")
                new_status = st.selectbox("Status", STATUSES, index=STATUSES.index(t["status"]),
                                          key=f"st_{t['id']}")
                new_sprint = st.selectbox("Sprint", SPRINTS, index=SPRINTS.index(t["sprint"]),
                                          key=f"sp_{t['id']}")
                if new_status != t["status"] or new_sprint != t["sprint"]:
                    update_task(int(t["id"]), new_status, new_sprint)
                    st.rerun()


# ---------- AI Insights ----------
def insights_page():
    st.header("AI Insights")
    st.caption("Answers are computed from your data using TF-IDF grouping, RICE and trend maths. "
               "They are template-based, not generated by an LLM (LLM assistant = future enhancement).")
    q = st.selectbox("Ask a question", QUESTIONS)
    st.markdown(answer_question(q, get_all_feedback()))


{"Dashboard": dashboard_page, "Submit Feedback": submit_page,
 "Feedback History": history_page, "Prioritisation": prioritisation_page,
 "Roadmap": roadmap_page, "AI Insights": insights_page}[page]()
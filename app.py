import streamlit as st

from analyzer import analyze_feedback
from database import add_feedback, get_all_feedback, init_db

st.set_page_config(page_title="ProdRythm AI", page_icon="🎯", layout="wide")
init_db()  # creates the database table if it doesn't exist

PRODUCTS = ["Mobile App", "Web Dashboard", "Reports", "Notifications",
            "Billing & Subscription", "Integrations", "Onboarding"]
FEEDBACK_TYPES = ["Complaint", "Suggestion", "Praise", "Question", "Bug Report"]

# ---------- Sidebar navigation ----------
st.sidebar.title("🎯 ProdRythm AI")
st.sidebar.caption("Turning customer voices into smarter product decisions.")
page = st.sidebar.radio("Navigate", ["Submit Feedback", "Feedback History"])


# ---------- Page 1: Submit Feedback ----------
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
        add_feedback({
            "title": title.strip(),
            "description": description.strip(),
            "feedback_type": feedback_type,
            "product": product,
            "rating": rating,
            **result,
        })
        st.success("Feedback saved and analysed!")
        c1, c2, c3 = st.columns(3)
        c1.metric("Sentiment", result["sentiment"], f"{result['sentiment_score']}")
        c2.metric("Category", result["category"])
        c3.metric("Priority", result["priority"])
        st.write(f"**Keywords:** {result['keywords']}")
        st.write(f"**Summary:** {result['summary']}")


# ---------- Page 2: Feedback History ----------
def history_page():
    st.header("Feedback History")
    df = get_all_feedback()
    if df.empty:
        st.info("No feedback yet. Submit some on the 'Submit Feedback' page.")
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
    st.dataframe(
        df[["created_at", "title", "product", "rating", "sentiment",
            "category", "priority", "summary", "keywords"]],
        use_container_width=True,
        hide_index=True,
    )


if page == "Submit Feedback":
    submit_page()
else:
    history_page()
import random
from datetime import datetime, timedelta

from analyzer import analyze_feedback
from database import add_feedback, clear_feedback, init_db

random.seed(42)
init_db()

# (weight, title, description, product, type, (min_rating, max_rating))
T = [
    (8, "App crashes when exporting report", "The app crashes every time I export a report to Excel. This is blocking my work.", "Reports", "Bug Report", (1, 2)),
    (5, "Cannot login after update", "I cannot login since the latest update. It shows an error and I am stuck on the login screen.", "Mobile App", "Bug Report", (1, 2)),
    (4, "Tasks disappear after saving", "Some tasks disappear after saving, it is a serious bug and I lost data.", "Web Dashboard", "Bug Report", (1, 2)),
    (4, "Push notifications stopped working", "Push notifications are not working on my phone since last week. Very annoying.", "Notifications", "Bug Report", (2, 3)),
    (7, "Charged twice this month", "I was charged twice for my subscription this month. Please refund the extra payment immediately.", "Billing & Subscription", "Complaint", (1, 2)),
    (5, "Pricing is confusing", "The pricing page is confusing and the renewal price is higher than expected. I am not happy with it.", "Billing & Subscription", "Complaint", (2, 3)),
    (3, "Invoice download missing", "I cannot find my invoice anywhere. The billing history should have a download option. This is annoying.", "Billing & Subscription", "Complaint", (2, 3)),
    (9, "Dashboard is very slow", "The dashboard takes forever to load when we have many projects. The loading delay is frustrating.", "Web Dashboard", "Complaint", (1, 3)),
    (5, "Mobile app lags a lot", "The mobile app lags a lot and is slow when scrolling through large task lists. It is frustrating.", "Mobile App", "Complaint", (2, 3)),
    (7, "Navigation is confusing", "The navigation menu is confusing and it is hard to find the settings. The layout feels cluttered.", "Web Dashboard", "Complaint", (2, 3)),
    (4, "Love the new design", "The new interface looks great and the design is intuitive. Really enjoying it.", "Web Dashboard", "Praise", (4, 5)),
    (3, "Buttons too small on mobile", "The buttons are too small on the mobile interface and hard to tap. It is annoying.", "Mobile App", "Complaint", (2, 3)),
    (10, "Please add dark mode", "It would be great if you could add a dark mode. Love the app otherwise.", "Web Dashboard", "Suggestion", (3, 5)),
    (6, "Need Slack integration", "Please add a Slack integration so our team gets updates in one place. It would be great.", "Integrations", "Suggestion", (3, 5)),
    (5, "Add recurring tasks", "We wish you had recurring tasks. This feature is missing and would save us hours.", "Web Dashboard", "Suggestion", (3, 4)),
    (4, "Calendar sync wanted", "Please add Google Calendar sync. It would be great to see deadlines in my calendar.", "Integrations", "Suggestion", (3, 5)),
    (6, "Support is slow to reply", "I have been waiting for reply from customer service for five days. The response time is terrible.", "Web Dashboard", "Complaint", (1, 2)),
    (3, "Helpful support agent", "The support agent solved my problem fast and was very friendly. Great customer service.", "Web Dashboard", "Praise", (5, 5)),
    (4, "Great product overall", "TaskFlow has made our team much more productive. Highly recommend it.", "Web Dashboard", "Praise", (5, 5)),
    (5, "Question about team limits", "How many team members are allowed on the basic plan?", "Billing & Subscription", "Question", (3, 3)),
    (4, "How to rename workspace", "How do I change the name of my workspace?", "Web Dashboard", "Question", (3, 3)),
    (4, "Service availability", "Which countries is the service available in?", "Billing & Subscription", "Question", (3, 3)),
    (3, "Looking for documentation", "Where can I read the developer documentation?", "Integrations", "Question", (3, 3)),
    (3, "Onboarding walkthrough was helpful", "The onboarding walkthrough was clear and helped me get started fast.", "Onboarding", "Praise", (4, 5)),
]
SUFFIXES = ["", " Please fix this soon.", " Very disappointing.", " Our whole team is affected."]

clear_feedback()
now = datetime.now()
weights = [t[0] for t in T]
N = 110
for _ in range(N):
    _, title, desc, product, ftype, (lo, hi) = random.choices(T, weights=weights)[0]
    rating = random.randint(lo, hi)
    if rating <= 3:
        desc += random.choice(SUFFIXES)
    when = now - timedelta(days=random.randint(0, 59), hours=random.randint(0, 23),
                           minutes=random.randint(0, 59))
    add_feedback({
        "title": title, "description": desc, "feedback_type": ftype,
        "product": product, "rating": rating,
        "created_at": when.strftime("%Y-%m-%d %H:%M:%S"),
        **analyze_feedback(title, desc, rating),
    })
print(f"Inserted {N} synthetic feedback items.")
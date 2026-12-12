from analyzer import analyze_feedback
from database import init_db

init_db()
print("Database ready.\n")

samples = [
    ("App crashes on login", "The app crashes every time I try to log in and I lost data. This is urgent.", 1),
    ("Please add dark mode", "It would be great if you could add a dark mode. Love the app otherwise.", 4),
    ("Charged twice", "I was charged twice for my subscription this month. Need a refund.", 2),
    ("Dashboard is slow", "The dashboard takes forever to load with large reports.", 2),
]

for title, desc, rating in samples:
    print(title, "->", analyze_feedback(title, desc, rating), "\n")
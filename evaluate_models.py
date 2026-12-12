from analyzer import classify_category
from ml_models import classify_category_ml

TEST = [
    ("Whenever I attach a file the whole page freezes and I have to restart it.", "Bug"),
    ("My tasks keep vanishing after I refresh the browser.", "Bug"),
    ("Getting a 500 error when I try to save my profile.", "Bug"),
    ("Sync between phone and desktop is broken since Tuesday.", "Bug"),
    ("Would love to be able to assign one task to multiple people.", "Feature Request"),
    ("Can you build an option to export boards as PDF?", "Feature Request"),
    ("A time tracking tool would make this perfect for our agency.", "Feature Request"),
    ("We need Microsoft Teams connectivity for notifications.", "Feature Request"),
    ("My card was debited again even after I cancelled the plan.", "Billing"),
    ("I upgraded but the invoice still shows the old amount.", "Billing"),
    ("Why did the yearly plan cost jump after renewal?", "Billing"),
    ("Still waiting on my money back for the duplicate transaction.", "Billing"),
    ("I spent ten minutes looking for where to change my password.", "UI/UX"),
    ("Too many icons on the toolbar, I don't know what half of them do.", "UI/UX"),
    ("The colours make text hard to read.", "UI/UX"),
    ("Creating a project takes far too many clicks and screens.", "UI/UX"),
    ("Opening a large board takes more than a minute.", "Performance"),
    ("Search results show up after an awkward long pause.", "Performance"),
    ("Everything gets sluggish when more than ten people are online.", "Performance"),
    ("Page keeps spinning for ages when I filter tasks.", "Performance"),
    ("Sent three emails to your helpdesk and nobody has answered.", "Customer Support"),
    ("The representative I chatted with had no idea how the product works.", "Customer Support"),
    ("It took two weeks to get a response about my account.", "Customer Support"),
    ("Live chat is only open during hours when I am asleep.", "Customer Support"),
    ("Our whole team loves it, thank you!", "Other"),
    ("Do you have a roadmap webinar next month?", "Other"),
    ("Just wanted to say the onboarding emails were nicely written.", "Other"),
    ("Which countries is the service available in?", "Other"),
]

rule_ok = ml_ok = 0
for text, truth in TEST:
    r, m = classify_category(text), classify_category_ml(text)
    rule_ok += r == truth
    ml_ok += m == truth
    flag = "" if (r == truth and m == truth) else "   <-- check"
    print(f"{truth:17} | rules: {r:17} | ML: {m:17} | {text[:45]}{flag}")

n = len(TEST)
print(f"\nRule-based accuracy: {rule_ok}/{n} = {rule_ok / n:.0%}")
print(f"Embedding-model accuracy: {ml_ok}/{n} = {ml_ok / n:.0%}")
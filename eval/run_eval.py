import json
import csv
import sys
import datetime
import time

from src.safety import run_sql
from src.agent import answer_question


# Evaluation version name
label = sys.argv[1] if len(sys.argv) > 1 else "run"

# Load evaluation questions
with open("eval/eval_set.json", "r", encoding="utf-8") as file:
    items = json.load(file)


# Normalize results before comparison
def norm(rows):
    return sorted(
        tuple(round(v, 2) if isinstance(v, float) else v for v in row)
        for row in rows
    )


correct = 0

print("\nStarting AI Agent Evaluation...\n")

for item in items:

    question = item["question"]
    gold_sql = item["gold_sql"]

    # Execute correct SQL
    gold = run_sql(gold_sql)

    print("Waiting 8 sec")
    time.sleep(8)  # Wait for 8 seconds to avoid rate limits
    # Get AI-generated answer
    predicted = answer_question(question)

    # Compare results
    good = (
        predicted["success"]
        and gold["ok"]
        and norm(predicted["rows"]) == norm(gold["rows"])
    )

    if good:
        correct += 1

    print("PASS" if good else "FAIL", "-", question)

    if not good:
        print("Gold SQL:", gold_sql)
        print("Predicted SQL:", predicted.get("sql"))
    
    if gold["ok"]:
        print("Expected Results:", gold["rows"][:5])
    
    if predicted["success"]:
        print("Actual Results:", predicted["rows"][:5])
    else:
        print("Agent Error:", predicted.get("attempts"))
    
    print("-" * 60)


# Calculate accuracy
accuracy = 100 * correct / len(items)

print("\nEvaluation completed!")
print("Accuracy: %.1f%% (%d/%d)" % (
    accuracy,
    correct,
    len(items)
))


# Save evaluation results
with open("eval/results.csv", "a", newline="", encoding="utf-8") as file:

    writer = csv.writer(file)

    writer.writerow([
        datetime.date.today(),
        label,
        "%.1f" % accuracy
    ])

print("\nResults saved to eval/results.csv")
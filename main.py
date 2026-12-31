from src.agent import answer_question
from src.memory import rewrite_question

print("AI Data Analyst Agent Started!")
print("Type 'quit' to exit.")

history = []

while True:

    question = input("\nAsk your question: ")

    if question.lower() == "quit":
        break

    # Process question using the agent
    # Rewrite the question using previous conversation history
    standalone_question = rewrite_question(history, question)

    print("\nUnderstanding your question:", standalone_question)
    
    print("\nProcessing your question...")

# Process the rewritten question
    result = answer_question(standalone_question)

    if result.get("clarification"):
        print("\nAI needs clarification:")
        print(result["clarification"])

    elif result["success"]:
        history.append((standalone_question, result["sql"]))

        history.append((standalone_question, result["sql"]))

# Keep only the last 5 conversations
        history = history[-5:]
        print("\nSQL:", result["sql"])
        print("Columns:", result["columns"])
        print("Results:", result["rows"])
        print("\nExplanation:")
        print(result.get("explanation", "No explanation available."))

        chart = result.get("chart")

        if chart is not None:
            print("\nDisplaying chart...")
            chart.show()
        else:
            print("\nNo suitable chart available for this result.")

    else:
        print("Query failed.")
        print(result["attempts"])
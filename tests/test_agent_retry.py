import src.agent as agent

# Temporarily give the agent an incorrect SQL query
agent.generate_sql = lambda question, schema: (
    "SELECT CustomerName FROM Customer"
)

# Ask the agent to correct and execute it
result = agent.answer_question("Show all customer names")

print("\nFINAL RESULT")
print("Success:", result["success"])
print("Correction attempts:", len(result["attempts"]))

if result["success"]:
    print("Corrected SQL:", result["sql"])
    print("Results:", result["rows"][:5])
    print("\nPASS: Agent successfully corrected the SQL!")
else:
    print("\nFAIL: Agent could not correct the SQL.")
    print("Attempts:", result["attempts"])
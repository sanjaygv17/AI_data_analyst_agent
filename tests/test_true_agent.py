from src.agent_tools import agent_answer

questions = [
    "How many customers are there?",
    "Show me the names of 5 customers.",
    "Which countries have customers?"
]

for question in questions:

    print("\n" + "=" * 50)
    print("QUESTION:", question)

    answer = agent_answer(question)

    print("\nFINAL ANSWER:")
    print(answer)
from src.llm import ask_llm


system =  """
You are a technical interviewer.
Ask challenging SQL interview questions.
Give short and professional answers.
"""

answer = input("Enter your answer or SQL question: ")

messages = [
    {
        "role": "user",
        "content": answer,
    }
]

response = ask_llm(
    system=system,
    messages=messages,
    max_tokens=1000
)

print("\nGemini Response:")
print(response)
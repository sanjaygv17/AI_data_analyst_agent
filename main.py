from app.db import execute_query
from src.schema import get_full_schema
from src.sqlgen import generate_sql


# Get database schema
schema = get_full_schema()

print("AI Data Analyst Agent Started!")
print("Ask questions about the Chinook database.")
print("Type 'quit' to exit.\n")


while True:

    question = input("Ask your question: ")

    if question.lower() == "quit":
        print("Exiting application...")
        break

    try:
        # Step 1: Generate SQL using Gemini
        sql = generate_sql(question, schema)

        print("\nGenerated SQL:")
        print(sql)

        # Step 2: Execute generated SQL
        result = execute_query(sql)

        # Step 3: Display results
        if result["success"]:
            print("\nQuery Results:")

            for row in result["data"][:10]:
                print(row)

            if not result["data"]:
                print("No results found.")

        else:
            print("\nSQL Execution Error:", result["error"])

    except Exception as error:
        print("\nApplication Error:", error)

    print("\n" + "-" * 50 + "\n")
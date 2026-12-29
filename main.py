from src.schema import get_full_schema
from src.sqlgen import generate_sql
from src.safety import validate, run_sql


# Get database schema
schema = get_full_schema()

print("AI Data Analyst Agent Started!")
print("Type 'quit' to exit.")

while True:

    question = input("\nAsk your question: ")

    if question.lower() == "quit":
        break

    # Generate SQL using AI
    sql = generate_sql(question, schema)

    print("\nGenerated SQL:")
    print(sql)

    # Validate SQL
    is_safe, result = validate(sql)

    if not is_safe:
        print("\nSECURITY ALERT:", result)
        continue

    # Execute SQL using read-only connection
    output = run_sql(result)

    if output["ok"]:

        print("\nQuery Results:")
        print("Columns:", output["columns"])

        for row in output["rows"]:
            print(row)

    else:

        print("\nDatabase Error:", output["error"])
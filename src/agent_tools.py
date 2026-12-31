from src.llm import client, MODEL_NAME
from src.safety import validate, run_sql
from src.retrieval import top_tables, schema_for
from google.genai import types
import json

with open("data/glossary.json", "r", encoding="utf-8") as file:
    GLOSSARY = json.load(file)

GLOSSARY_TEXT = "\n".join(
    f"- {term}: {definition}"
    for term, definition in GLOSSARY.items()
)

# Define available tools
TOOLS = [
    types.FunctionDeclaration(
        name="list_tables",
        description="List all database table names.",
        parameters_json_schema={
            "type": "object",
            "properties": {}
        }
    ),

    types.FunctionDeclaration(
        name="describe_table",
        description="Show columns and three sample rows of a table.",
        parameters_json_schema={
            "type": "object",
            "properties": {
                "name": {"type": "string"}
            },
            "required": ["name"]
        }
    ),

    types.FunctionDeclaration(
        name="run_query",
        description="Execute a read-only SQL SELECT query.",
        parameters_json_schema={
            "type": "object",
            "properties": {
                "sql": {"type": "string"}
            },
            "required": ["sql"]
        }
    )
]

TOOL_CONFIG = types.Tool(function_declarations=TOOLS)


SYSTEM = f"""
You are an AI data analyst.

BUSINESS DEFINITIONS:
{GLOSSARY_TEXT}

Use the available tools to explore the database.
Use list_tables to find tables.
Use describe_table to understand columns.
Use run_query to answer questions.

Follow the business definitions consistently.

If a question is ambiguous or its metric is unclear,
ask the user a clarification question instead of guessing.

Do not generate SQL when clarification is required.

If a query produces an error, correct it and try again.
Never modify the database.

Finally, provide a short answer in simple English.
"""


# Execute selected tool
def run_tool(name, args):

    if name == "list_tables":
        return run_sql(
            "SELECT name FROM sqlite_master WHERE type='table'"
        )

    if name == "describe_table":

        table_name = args["name"]

        result = run_sql(
            "SELECT name FROM sqlite_master WHERE type='table'"
        )

        if not result["ok"]:
            return result

        valid_tables = [row[0] for row in result["rows"]]

        if table_name not in valid_tables:
            return {"ok": False, "error": "Table does not exist"}

        columns = run_sql(
            'PRAGMA table_info("%s")' % table_name
        )

        sample = run_sql(
            'SELECT * FROM "%s" LIMIT 3' % table_name
        )

        return {
            "columns": columns,
            "sample": sample
        }

    if name == "run_query":

        ok, sql_result = validate(args["sql"])

        if not ok:
            return {"ok": False, "error": sql_result}

        return run_sql(sql_result)

    return {"ok": False, "error": "Unknown tool"}


# Main AI agent loop
def agent_answer(question, max_rounds=8):
    results = top_tables(question, k=4)

    tables = [item["table"] for item in results]

    relevant_schema = schema_for(tables)

# Send question and retrieved schema to Gemini
    prompt = f"""
    Question: {question}

    Relevant Database Schema:
    {relevant_schema}

    Use the available tools to answer the question.
    """

    contents = [
        types.Content(
            role="user",
            parts=[types.Part.from_text(text=question)]
        )
    ]

    for round_number in range(max_rounds):

        print("\nRound:", round_number + 1)

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM,
                tools=[TOOL_CONFIG],
                max_output_tokens=1000
            )
        )

        # Check whether the model requested a tool
        function_calls = response.function_calls

        if not function_calls:
            return response.text or "No answer generated."

        # Save the model's tool request
        contents.append(response.candidates[0].content)

        function_responses = []

        for function_call in function_calls:

            print("Tool selected:", function_call.name)
            print("Arguments:", function_call.args)

            output = run_tool(
                function_call.name,
                function_call.args
            )

            function_responses.append(
                types.Part.from_function_response(
                    name=function_call.name,
                    response={"result": str(output)[:4000]}
                )
            )

        # Send tool results back to Gemini
        contents.append(
    types.Content(
        role="user",
        parts=function_responses
    )
)

    return "Stopped: maximum number of steps reached."
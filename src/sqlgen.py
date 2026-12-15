from src.llm import ask_llm

SYSTEM = """
You are an expert SQLite analyst.

Given a database schema and a question, write ONE SQLite SELECT query.

Rules:
1. Use only tables and columns that exist in the schema.
2. Generate SQLite-compatible SQL.
3. Return ONLY the SQL query.
4. Do not include explanations.
5. Do not use markdown or code blocks.
"""

def clean_sql(text):
    text = text.strip()

    if text.startswith("```"):
        text = text.strip("`")

    if text.lower().startswith("sql"):
        text = text[3:]

    return text.strip().rstrip(";")

def generate_sql(question, schema):
    prompt = f"""
Schema:
{schema}

Question:
{question}
"""

    response = ask_llm(
        SYSTEM,
        [{"role": "user", "content": prompt}]
    )

    return clean_sql(response)
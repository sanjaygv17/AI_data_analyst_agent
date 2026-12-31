from time import perf_counter

from src.schema import get_full_schema
from src.sqlgen import generate_sql, fix_sql
from src.safety import validate, run_sql
from src.llm import ask_llm
from src.charts import make_chart


# Get database schema
SCHEMA = get_full_schema()


def explain(question, sql, columns, rows):

    data = "Columns: %s\nRows: %s" % (
        columns,
        rows[:20]
    )

    system = (
        "Answer the question in 2-3 plain English sentences "
        "using ONLY the data provided. "
        "Do not invent numbers or information."
    )

    prompt = (
        "Question: %s\nSQL: %s\n%s"
        % (question, sql, data)
    )

    return ask_llm(
        system,
        [{"role": "user", "content": prompt}]
    )

def answer_question(question, max_tries=3, include_explanation=True):

    # First SQL generation
    sql = generate_sql(question, SCHEMA)

    # Check whether the AI needs clarification
    if sql.strip().upper().startswith("CLARIFY:"):
        return {
            "success": False,
            "clarification": sql.strip()[len("CLARIFY:"):].strip(),
            "sql": None,
            "attempts": []
        }

    # Store failed attempts
    attempts = []
    last_execution_ms = None

    # Retry maximum 3 times
    for i in range(max_tries):

        print(f"\nAttempt {i + 1} of {max_tries}")

        # Step 1: Validate SQL
        ok, result = validate(sql)

        if ok:

            # Step 2: Execute safe SQL
            sql = result
            execution_started = perf_counter()
            output = run_sql(sql)
            last_execution_ms = (perf_counter() - execution_started) * 1000

            # Step 3: Check execution result
            if output["ok"] and output["rows"]:
                chart = make_chart(output["columns"], output["rows"])

                explanation = None

                if include_explanation:
                    explanation = explain(
                    question,
                    sql,
                    output["columns"],
                    output["rows"]
                )

                return {
    "success": True,
    "sql": sql,
    "columns": output["columns"],
    "rows": output["rows"],
    "chart": chart,
    "explanation": explanation,
    "execution_ms": last_execution_ms,
    "attempts": attempts
}

            problem = output.get("error") or "Query returned no rows"

        else:

            problem = result

        # Store the failed attempt
        attempts.append({
            "sql": sql,
            "problem": problem
        })

        print("Problem:", problem)

        # Step 4: Ask AI to correct SQL
        sql = fix_sql(
            question,
            SCHEMA,
            sql,
            problem
        )

    # All attempts failed
    return {
        "success": False,
        "sql": sql,
        "execution_ms": last_execution_ms,
        "attempts": attempts
    }
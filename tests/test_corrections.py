from src.agent import answer_question

# Intentionally incorrect SQL
from src.schema import get_full_schema
from src.sqlgen import fix_sql
from src.safety import validate, run_sql

schema = get_full_schema()

question = "Show all customer names"

bad_sql = "SELECT CustomerName FROM Customer"

problem = "no such column: CustomerName"

print("Original SQL:")
print(bad_sql)

print("\nSending error to Claude...")

corrected_sql = fix_sql(
    question,
    schema,
    bad_sql,
    problem
)

print("\nCorrected SQL:")
print(corrected_sql)

print("\nValidating corrected SQL...")

ok, result = validate(corrected_sql)

if ok:

    output = run_sql(result)

    if output["ok"]:
        print("\nSUCCESS! SQL was corrected.")
        print("Results:", output["rows"][:5])

    else:
        print("\nExecution failed:", output["error"])

else:

    print("\nValidation failed:", result)
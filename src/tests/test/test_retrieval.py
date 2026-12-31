from src.retrieval import top_tables, schema_for
from src.schema import get_full_schema

question = "Which customers generated the highest revenue?"

# Get complete database schema
full_schema = get_full_schema()

# Retrieve relevant tables
results = top_tables(question, k=4)

tables = [result["table"] for result in results]

# Get retrieved schema
retrieved_schema = schema_for(tables)

# Compare sizes
print("\nFULL SCHEMA SIZE:")
print(len(full_schema), "characters")

print("\nRETRIEVED SCHEMA SIZE:")
print(len(retrieved_schema), "characters")

reduction = (
    (len(full_schema) - len(retrieved_schema))
    / len(full_schema)
) * 100

print("\nPROMPT SIZE REDUCTION:")
print(round(reduction, 2), "%")
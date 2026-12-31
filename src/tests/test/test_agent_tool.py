from src.agent_tools import run_tool

print("\n1. TESTING LIST TABLES")

result = run_tool("list_tables", {})
print(result)


print("\n2. TESTING DESCRIBE TABLE")

result = run_tool("describe_table", {
    "name": "Customer"
})
print(result)


print("\n3. TESTING SQL QUERY")

result = run_tool("run_query", {
    "sql": "SELECT FirstName, LastName FROM Customer LIMIT 5"
})
print(result)


print("\n4. TESTING INVALID SQL")

result = run_tool("run_query", {
    "sql": "DELETE FROM Customer"
})
print(result)
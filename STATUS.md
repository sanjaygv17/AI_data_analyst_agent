# AI Data Analyst Agent – Project Status

**Project:** Build an AI Data Analyst Agent – Text-to-SQL Agent with Self-Correction, Safety, Charts and Evaluation  
**LLM Provider:** Google Gemini  
**Database:** SQLite – Chinook Database  
**Programming Language:** Python 3.11.7  
**Current Progress:** Phase 7 Completed – Phase 8 Pending

---

## 1. Project Overview

The AI Data Analyst Agent is a Python-based application that allows users to ask questions about database information using natural language.

The system converts natural-language questions into SQL queries, executes them against an SQLite database, and provides answers in simple English.

The project includes SQL safety validation, automatic SQL correction, AI tool calling, and semantic database schema retrieval.

## 2. Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.11.7 |
| LLM Provider | Google Gemini |
| LLM SDK | google-genai |
| Database | SQLite |
| Database | Chinook |
| SQL Validation | SQLGlot |
| Data Processing | NumPy |
| Embeddings | Sentence Transformers |
| Embedding Model | all-MiniLM-L6-v2 |
| Environment | Python Virtual Environment |
| IDE | Visual Studio Code |

## 3. Phase-wise Progress

### Phase 0 – Environment Setup: COMPLETED

- Python environment configured.
- Virtual environment created.
- Required dependencies installed.
- Gemini API configured using environment variables.
- Project folder structure created.

### Phase 1 – SQL and Database Fundamentals: COMPLETED

- Studied SQL fundamentals.
- Explored Chinook SQLite database.
- Practised SELECT, WHERE, ORDER BY, GROUP BY and aggregate functions.
- Practised SQL JOIN operations.

### Phase 2 – LLM Integration: COMPLETED

- Integrated Google Gemini API.
- Created `src/llm.py`.
- Implemented reusable `ask_llm()` function.
- Configured API key through `.env`.
- Successfully tested natural-language interaction with Gemini.

### Phase 3 – Basic Text-to-SQL: COMPLETED

- Implemented database schema retrieval.
- Created SQL generation functionality.
- Integrated natural-language questions with SQL generation.
- Successfully generated and executed SQL queries.

### Phase 4 – SQL Safety: COMPLETED

- Implemented `src/safety.py`.
- Integrated SQLGlot for SQL parsing and validation.
- Allowed SELECT queries.
- Blocked INSERT, UPDATE, DELETE and DROP operations.
- Implemented read-only SQLite database connections.
- Created automated safety tests.

**Test result:** 6 safety tests passed.

### Phase 5 – SQL Self-Correction: CORE IMPLEMENTATION COMPLETED

- Created `fix_sql()` functionality.
- Implemented automatic SQL error detection.
- Integrated LLM-based SQL correction.
- Created `src/agent.py`.
- Implemented a maximum three-attempt correction loop.
- Tested automatic correction using an intentionally incorrect SQL query.

**Successful test:**

Incorrect SQL:
`SELECT CustomerName FROM Customer`

Detected error:
`no such column: CustomerName`

Corrected SQL:
`SELECT FirstName || ' ' || LastName FROM Customer LIMIT 100`

**Result:** Successfully corrected and executed the query.

Note: The three-scenario recovery validation remains pending.

### Phase 6 – AI Tool Calling Agent: CORE IMPLEMENTATION COMPLETED

- Created `src/agent_tools.py`.
- Implemented three AI tools:
  - `list_tables()`
  - `describe_table()`
  - `run_query()`
- Integrated Gemini function calling.
- Implemented an AI-controlled tool execution loop.
- Added a maximum of eight rounds.
- Added tool-call logging.
- Preserved SQL safety validation.

**Successful test results:**

| Question | Result |
|---|---|
| How many customers are there? | 59 customers |
| Show me the names of 5 customers. | Successfully retrieved five names |
| Which countries have customers? | Successfully retrieved 24 countries |

### Phase 7 – Schema Retrieval Using RAG: CORE IMPLEMENTATION COMPLETED

- Installed Sentence Transformers and NumPy.
- Downloaded `all-MiniLM-L6-v2` embedding model.
- Created `data/table_descriptions.json`.
- Added descriptions for all 11 Chinook database tables.
- Created `src/retrieval.py`.
- Implemented semantic table retrieval using embeddings.
- Implemented similarity scoring.
- Implemented relevant database schema retrieval.
- Integrated RAG with the Gemini tool-calling agent.

**Test question:**

"Which customers generated the highest revenue?"

**Retrieved tables:**

| Table | Similarity Score |
|---|---:|
| Invoice | 0.299 |
| Customer | 0.298 |
| InvoiceLine | 0.233 |
| Employee | 0.168 |

**Schema-size comparison:**

| Measurement | Result |
|---|---:|
| Full database schema | 4,158 characters |
| Retrieved schema | 2,224 characters |
| Prompt-size reduction | 46.51% |

**Result:** Semantic retrieval and Gemini integration tested successfully.

**Known limitation:** Retrieval may miss tables required for JOIN operations. Foreign-key-related table expansion and retrieval evaluation remain future improvements.

---

## 4. Current Project Folder Structure

```text
AI Data Analyst Agent/
│
├── data/
│   ├── Chinook_Sqlite.sqlite
│   └── table_descriptions.json
│
├── src/
│   ├── __init__.py
│   ├── llm.py
│   ├── schema.py
│   ├── sqlgen.py
│   ├── safety.py
│   ├── agent.py
│   ├── agent_tools.py
│   └── retrieval.py
│
├── tests/
│   └── test_safety.py
│
├── eval/
│
├── main.py
├── test_llm.py
├── test_agent_retry.py
├── test_agent_tool.py
├── test_true_agent.py
├── test_retrieval.py
│
├── .env
├── .gitignore
└── requirements.txt
```

## 5. Important Test Results

| Test | Status |
|---|---|
| Gemini API connection | PASS |
| SQL generation | PASS |
| SQL validation | PASS |
| Read-only database execution | PASS |
| SQL self-correction | PASS |
| AI tool selection | PASS |
| Database table listing | PASS |
| Table description retrieval | PASS |
| SQL query execution through tools | PASS |
| Invalid SQL blocking | PASS |
| Embedding generation | PASS |
| Semantic table retrieval | PASS |
| Schema-size comparison | PASS |
| RAG and Gemini integration | PASS |

---

## 6. Pending Work

### Phase 8 – Business Definitions and Clarifying Questions
- Create business glossary.
- Define business terms such as revenue, profit and top customers.
- Add glossary context to prompts.
- Implement clarification questions for ambiguous requests.

### Phase 9 – Data Visualization
- Integrate Plotly.
- Generate suitable charts based on query results.
- Support bar charts, line charts and pie charts.

### Phase 10 – Conversation Memory
- Maintain conversation context.
- Support follow-up questions.
- Remember relevant previous queries.

### Phase 11 – Evaluation
- Create evaluation dataset.
- Compare SQL accuracy.
- Evaluate self-correction and tool-calling agents.
- Measure execution success and response quality.

### Phase 12 – Streamlit User Interface
- Build interactive web interface.
- Add natural-language query input.
- Display SQL queries and results.
- Display generated charts.

### Phase 13 – Logging and Monitoring
- Record user questions.
- Record generated SQL.
- Track execution errors.
- Monitor query performance.

### Phase 14 – Deployment
- Prepare application for deployment.
- Configure environment variables securely.
- Test the deployed application.

---

## 7. Current Achievement

The project has successfully progressed through the core implementations of Phases 0–7.

The current system supports:

1. Natural-language database questions.
2. Gemini-powered SQL generation and responses.
3. SQL safety validation.
4. Automatic SQL error correction.
5. AI-driven function/tool calling.
6. Semantic database schema retrieval using RAG.
7. Reduced schema prompt size through relevant table selection.

**Next milestone:** Phase 8 – Business Definitions and Clarifying Questions.

**Overall status:** Core AI agent and RAG functionality implemented. Remaining phases focus on improving intelligence, visualization, evaluation, user experience and deployment.
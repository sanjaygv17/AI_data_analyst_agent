import json
import numpy as np

from sentence_transformers import SentenceTransformer
from src.schema import DB_PATH
import sqlite3


# Load the embedding model
print("Loading embedding model...")

model = SentenceTransformer("all-MiniLM-L6-v2")


# Load table descriptions
with open("data/table_descriptions.json", "r", encoding="utf-8") as file:
    DESCS = json.load(file)


# Get table names
NAMES = list(DESCS.keys())


# Convert table descriptions into embeddings
VECS = model.encode(
    [name + ": " + DESCS[name] for name in NAMES],
    normalize_embeddings=True
)


def top_tables(question, k=4):

    # Convert user question into embedding
    question_vector = model.encode(
        [question],
        normalize_embeddings=True
    )[0]

    # Calculate similarity
    scores = VECS @ question_vector

    # Get the top relevant tables
    indices = np.argsort(-scores)[:k]

    return [
        {
            "table": NAMES[i],
            "score": float(scores[i])
        }
        for i in indices
    ]


def schema_for(tables):

    con = sqlite3.connect(DB_PATH)

    output = []

    for table in tables:

        row = con.execute(
            "SELECT sql FROM sqlite_master WHERE name=?",
            (table,)
        ).fetchone()

        if row:
            output.append(row[0])

    con.close()

    return "\n\n".join(output)
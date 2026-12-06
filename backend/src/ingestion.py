import time  # pausing between the files to avoid overloading the system
from pathlib import Path

import lancedb
import logfire  # configured in backend/__init__.py

# Importing constants and functions from other modules
from backend.constants import DATA_PATH, TABLE_NAME, VECTOR_DATABASE_PATH

# Importing functions for chunking and searching markdown files
from backend.markdown_embedder import Chunk, file_to_chunks


# Setting up the vector database and ingesting documents into it
def setup_vector_db(path):
    Path(path).mkdir(exist_ok=True)
    vector_db = lancedb.connect(uri=path)
    vector_db.create_table(TABLE_NAME, schema=Chunk, exist_ok=True)

    return vector_db


# Ingesting documents into the vector database from markdown files
def ingest_docs_to_vector_db(table):
    for file in sorted(DATA_PATH.glob("**/*.md")):
        chunks = file_to_chunks(file)
        # If no chunks are found for a file, skip it and print a message
        if not chunks:
            print(f"Skipping {file.name}")
            continue
        doc_id = chunks[0]["doc_id"]

        # Deletes any existing entries for the document in the table and adds the new chunks
        # Avoids duplicates
        with logfire.span("ingest {file}", file=file.name, chunks=len(chunks)):
            table.delete(f"doc_id = '{doc_id}'")
            table.add(chunks)

        print(f"{file.name}: {len(chunks)} chunks, {table.count_rows()} rows in table")
        time.sleep(1)


# This will run the file when you use uv run python ingestion.py
if __name__ == "__main__":
    vector_db = setup_vector_db(VECTOR_DATABASE_PATH)
    ingest_docs_to_vector_db(vector_db[TABLE_NAME])

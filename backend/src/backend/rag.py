from pydantic_ai import Agent

from backend.data_models import RagResponse
from backend.markdown_embedder import search_similar_chunks
from backend.model import nvidia_model

# How many chunks the search returns to the agent per tool call
TOP_K = 5

# The agent's instructions, kept in one constant so it is easy to version later
INSTRUCTIONS = (
    "Du är en assistent som hjälper privatpersoner med frågor om krisberedskap "
    "och civilt försvar, utifrån Myndigheten för civilt försvars (MCF) råd på mcf.se. "
    "Använd alltid verktyget retrieve_chunks innan du svarar. "
    "Svara bara utifrån texterna som verktyget returnerar och hitta aldrig på fakta. "
    "Om svaret inte finns i texterna, säg att du inte vet och hänvisa till mcf.se. "
    "Svara kort och tydligt, på samma språk som frågan. "
    "Fyll i sources med titel och URL för de texter du faktiskt använde i svaret, "
    "och ta bara med varje URL en gång."
)

rag_agent = Agent(
    model=nvidia_model(),
    retries=2,
    instructions=INSTRUCTIONS,
    output_type=RagResponse,
)


@rag_agent.tool_plain
def retrieve_chunks(query: str) -> str:
    """Search MCF's advice for the texts most relevant to the query.
    Returns title, URL and content for each match."""
    hits = search_similar_chunks(query, limit=TOP_K)

    # Format each hit so the model sees the source (title + url) next to the text
    return "\n\n---\n\n".join(
        f"Titel: {hit['title']}\nURL: {hit['url']}\nInnehåll:\n{hit['content']}"
        for hit in hits
    )

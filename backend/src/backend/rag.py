import logfire
from pydantic_ai import Agent, RunContext
from pydantic_evals.evaluators import LLMJudge
from pydantic_evals.online_capability import OnlineEvaluation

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

# INSTRUCTIONS above is the fallback, used if the prompt can't be fetched
# (e.g. no LOGFIRE_API_KEY or no version published yet).
system_prompt = logfire.var(name="prompt__mcf_rag_agent", type=str, default=INSTRUCTIONS)

judge = LLMJudge(
    rubric=(
        "Svaret besvarar frågan direkt, bygger på MCF:s texter "
        "och anger minst en källa från mcf.se."
    ),
    model=nvidia_model(),
    include_input=True,
)

rag_agent = Agent(
    model=nvidia_model(),
    retries=2,
    deps_type=str,  # the prompt text is passed in on every run (see api.py)
    output_type=RagResponse,
    capabilities=[OnlineEvaluation(evaluators=[judge])],
)


@rag_agent.instructions
def instructions(ctx: RunContext[str]) -> str:
    """Use the prompt version that api.py fetched from Logfire."""
    return ctx.deps


# --- end prompt versioning ---


@rag_agent.tool_plain
def retrieve_chunks(query: str) -> str:
    """Search MCF's advice for the texts most relevant to the query.
    Returns title, URL and content for each match."""
    with logfire.span("vector search", query=query) as span:
        hits = search_similar_chunks(query, limit=TOP_K)
        # Which chunks were found and how close they were (lower = more similar)
        span.set_attribute(
            "hits",
            [f"{hit['_distance']:.3f} {hit['title']} – {hit['heading']}" for hit in hits],
        )

    # Format each hit so the model sees the source (title + url) next to the text
    return "\n\n---\n\n".join(
        f"Titel: {hit['title']}\nURL: {hit['url']}\nInnehåll:\n{hit['content']}" for hit in hits
    )

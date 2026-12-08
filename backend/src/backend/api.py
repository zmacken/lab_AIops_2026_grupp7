import logfire
from fastapi import FastAPI

from backend.data_models import Prompt, RagResponse
from backend.rag import rag_agent, system_prompt

app = FastAPI()

logfire.configure()
logfire.instrument_pydantic_ai()
logfire.instrument_fastapi(app)



# First endpoint, check if the server is running
@app.get("/test")
async def health():
    return {"status": "ok"}


# 4.Second endpoint,
@app.post("/chat")
async def chat(query: Prompt) -> RagResponse:
    with system_prompt.get(label="production") as resolved:
        result = await rag_agent.run(query.prompt, deps=resolved.value)
    return result.output

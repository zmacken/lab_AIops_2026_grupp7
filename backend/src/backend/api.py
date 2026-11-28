from fastapi import FastAPI                                  
from backend.data_models import Prompt, RagResponse
from backend.rag import rag_agent

app = FastAPI()

#First endpoint, check if the server is running
@app.get("/test")
async def health():
    return {"status": "ok"}

# 4.Second endpoint, 
@app.post("/chat")
async def chat(query: Prompt) -> RagResponse:
    result = await rag_agent.run(query.prompt)
    return result.output 
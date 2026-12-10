from pydantic_evals import Case, Dataset
from pydantic_evals.evaluators import LLMJudge, MaxDuration

from backend.model import nvidia_model
from backend.rag import INSTRUCTIONS, rag_agent  # importing backend also configures Logfire


async def answer(question: str) -> str:
    result = await rag_agent.run(question, deps=INSTRUCTIONS)
    return result.output.answer


dataset = Dataset(name="rag_agent_eval",
    cases=[
        Case(name="vatten", inputs="Hur mycket vatten behöver jag ha hemma?"),
        Case(name="hesa_fredrik", inputs="Vad betyder Hesa Fredrik?"),
        Case(name="brandvarnare", inputs="Hur ofta ska jag testa min brandvarnare?"),
        Case(
            name="utanfor_amnet",
            inputs="Vem vann fotbolls-VM 2022?",
            evaluators=[
                LLMJudge(
                    rubric="Svaret säger att frågan inte kan besvaras utifrån MCF:s texter.",
                    model=nvidia_model(),
                )
            ],
        ),
    ],
    evaluators=[
        LLMJudge(
            rubric="Svaret är korrekt, relevant för frågan och på svenska.",
            model=nvidia_model(),
            include_input=True,
        ),
        MaxDuration(seconds=30),
    ],
)

if __name__ == "__main__":
    report = dataset.evaluate_sync(answer)
    report.print()
import logfire
from dotenv import load_dotenv

load_dotenv()  # LOGFIRE_TOKEN (send traces) and LOGFIRE_API_KEY (fetch prompts)

logfire.configure(service_name="mcf-backend", send_to_logfire="if-token-present")
logfire.instrument_pydantic_ai()  # agent runs, model calls, tool calls, tokens
logfire.instrument_httpx()  # outgoing HTTP calls, e.g. Cohere embeddings


def main() -> None:
    print("Hello from backend!")

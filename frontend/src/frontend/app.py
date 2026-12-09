import os

import requests
import streamlit as st

BASE_URL = os.getenv("API_URL", default="http://localhost:8000")

TOPICS = {
    "Hemberedskap": "Vad behöver jag ha hemma för att klara mig en vecka?",
    "Brandsäkerhet": "Hur ofta ska jag testa min brandvarnare?",
    "Varningar": "Vad ska jag göra när jag hör signalen Viktigt meddelande till allmänheten?",
    "Extremväder": "Hur förbereder jag mig för en värmebölja?",
    "Försvaret": "Vad innebär höjd beredskap?",
}

CSS = """
<style>
.stApp { background-color: #f5f6f8; }
.header {
    background-color: #1b2a41; color: white;
    padding: 1.2rem 1.5rem; border-radius: 6px; margin-bottom: 1rem;
}
.header h1 { color: white; font-size: 1.8rem; margin: 0; }
.header p { color: #d6dde8; margin: 0.3rem 0 0 0; }
.disclaimer { font-size: 0.85rem; color: #555; }
</style>
"""


def ask_backend(question: str) -> dict:
    """Skicka till FastAPI backend och returnera svaret."""
    response = requests.post(f"{BASE_URL}/chat", json={"prompt": question}, timeout=60)
    response.raise_for_status()
    return response.json()


def show_answer(data: dict) -> None:
    """visa svaret och källorna i Streamlit."""
    st.markdown(data.get("answer", ""))
    sources = data.get("sources", [])
    if sources:
        st.markdown("**Källor**")
        for source in sources:
            title = source.get("title", "mcf.se")
            url = source.get("url", "")
            st.markdown(f"- [{title}]({url})" if url else f"- {title}")


def main():
    st.set_page_config(page_title="Beredskapsassistenten")
    st.markdown(CSS, unsafe_allow_html=True)

    st.markdown(
        """
        <div class="header">
            <h1>Beredskapsassistenten</h1>
            <p>Ställ frågor om krisberedskap, brandsäkerhet och civilt försvar.
            Svaren bygger på råden från mcf.se.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        '<p class="disclaimer">Detta är ett studentprojekt och inte en officiell tjänst '
        "från Myndigheten för civilt försvar. Kontrollera alltid råden på "
        '<a href="https://www.mcf.se">mcf.se</a>. Vid fara för liv: ring 112.</p>',
        unsafe_allow_html=True,
    )

    # konversationen sparas i sessionen för att kunna visa historiken
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Topic Buttons
    st.markdown("**Vanliga ämnen**")
    question = None
    for column, (topic, example) in zip(st.columns(len(TOPICS)), TOPICS.items(), strict=True):
        if column.button(topic, use_container_width=True):
            question = example

    # Visa historiken av meddelanden
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            if message["role"] == "user":
                st.markdown(message["content"])
            else:
                show_answer(message["content"])

    typed = st.chat_input("Skriv din fråga, t.ex. Hur mycket vatten behöver jag ha hemma?")
    question = typed or question

    if question:
        st.session_state.messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):
            try:
                with st.spinner("Söker bland MCF:s råd ..."):
                    data = ask_backend(question)
                show_answer(data)
                st.session_state.messages.append({"role": "assistant", "content": data})
            except requests.exceptions.RequestException as e:
                st.error(f"Kunde inte nå backend: {e}")
            except ValueError as e:
                st.error(f"Oväntat svar från backend: {e}")


if __name__ == "__main__":
    main()

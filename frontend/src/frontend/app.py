import streamlit as st
import requests
import os

BASE_URL = os.getenv("API_URL", default="http://localhost:8000")

def main():
    st.set_page_config(
        page_title="MCF Assistant",
        page_icon="🛡️"
    )

    st.title("MCF Assistant")

    st.write(
        "Ask questions about civil defence "
        "and emergency preparedness in Sweden"
    )

    question = st.text_input("Write your question:")
    
    if st.button("Send"):
        if question.strip():
            try:
                with st.spinner("Searching MCF knowledge base..."):
                    response = requests.post(
                        f"{BASE_URL}/rag/query",
                        json={"prompt": question},
                        timeout=60
                    )

                    response.raise_for_status()
                    data = response.json()

                st.subheader("Your question:")
                st.write(question)

                st.subheader("Answer:")
                if isinstance(data, str):
                    st.write(data)
                elif isinstance(data, dict):
                    st.write(data.get("answer", str(data)))

                sources = data.get("sources", [])
                if sources:
                    st.subheader("Sources:")
                    for source in sources:
                        if isinstance(source, dict):
                            title = source.get("title", "Source")
                            url = source.get("url", "")
                            if url:
                                st.markdown(f"- [{title}]({url})")
                            else:
                                st.markdown(f"- {title}")
                        else:
                            st.markdown(f"- {source}")

            except requests.exceptions.RequestException as e:
                st.error(f"Backend connection error: {e}")

            except (ValueError, KeyError) as e:
                st.error(f"Unexpected response: {e}")

        else:
            st.warning("Please enter a question.")


if __name__ == "__main__":
    main()
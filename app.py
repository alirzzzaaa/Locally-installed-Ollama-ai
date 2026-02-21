# app.py
import streamlit as st
import requests

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "llama3"  # or any model you pulled with ollama

# ========== Helper to call Ollama ==========
def ask_ollama(messages):
    """
    messages: list of dicts with {'role': 'user'/'assistant'/'system', 'content': '...'}
    """
    payload = {
        "model": MODEL_NAME,
        "messages": messages,
        "stream": False  # easier for a first version
    }
    response = requests.post(OLLAMA_URL, json=payload)
    response.raise_for_status()
    data = response.json()
    # Ollama's chat response: data["message"]["content"] for latest answer
    return data["message"]["content"]

# ========== Streamlit UI ==========
st.set_page_config(page_title="Local LLM Chat (Ollama + Streamlit)", layout="wide")
st.title("💬 Local LLM Chat (Ollama + Streamlit)")

# Initialize conversation history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Sidebar: model info and reset
with st.sidebar:
    st.header("Settings")
    st.write(f"Using model: **{MODEL_NAME}**")
    if st.button("Reset conversation"):
        st.session_state.messages = []
        st.experimental_rerun()

# Show conversation history
st.subheader("Conversation history")
for msg in st.session_state.messages:
    role = "🧑 User" if msg["role"] == "user" else "🤖 Assistant"
    with st.chat_message(role):
        st.markdown(msg["content"])

# User input at bottom
st.subheader("Ask something")
user_input = st.text_input("Your message:", key="user_input")

if st.button("Send") and user_input.strip():
    # 1) Add user message to history
    st.session_state.messages.append({"role": "user", "content": user_input})

    # 2) Build messages list for Ollama
    ollama_messages = st.session_state.messages.copy()

    # 3) Get response from local LLM
    with st.spinner("Thinking..."):
        try:
            answer = ask_ollama(ollama_messages)
        except Exception as e:
            answer = f"Error talking to Ollama API: {e}"

    # 4) Save assistant message
    st.session_state.messages.append({"role": "assistant", "content": answer})

    # 5) Rerun to refresh UI
    st.experimental_rerun()

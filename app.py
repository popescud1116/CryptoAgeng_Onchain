import datetime
import streamlit as st
import json
import time
import redis
from dotenv import load_dotenv
import os
from tool import analyze_crypto, ask_openai_via_primary
from prompts import system_prompt_handler
from datetime import datetime

load_dotenv()
MY_API_KEY = os.getenv("MY_API_KEY")

r = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)

start_date = datetime(2025, 1, 1)
end_date = datetime.utcnow()
from_timestamp = int(time.mktime(start_date.timetuple()))
to_timestamp = int(time.mktime(end_date.timetuple()))

st.set_page_config(page_title="Crypto AI Chat", page_icon="💬", layout="centered")
st.title("💬 AI-Powered Cryptocurrency Analyzer")

if st.button("🗑 Clear Chat History"):
    r.delete(MY_API_KEY)  # Remove from Redis
    st.session_state.messages = [{"role": "system", "content": system_prompt_handler()}]
    st.session_state.user_input = ""  # also clear input box
    st.success("Chat history cleared successfully!")
    st.rerun()

if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "system", "content": system_prompt_handler()}]
    r.set(MY_API_KEY, json.dumps(st.session_state.messages))
    
if "user_input" not in st.session_state:
    st.session_state.user_input = ""

user_input = st.text_input(
    "💡 Ask about a crypto token (e.g., 'Analyze Bitcoin'):",
    value=st.session_state.user_input,  # Keep last input
    key="persistent_input"
)

send_button = st.button("Send")

if send_button and user_input:
    st.session_state.user_input = user_input
    message_history = json.loads(r.get(MY_API_KEY))

    user_prompted_input = analyze_crypto(user_input)

    st.session_state.messages.append({"role": "user", "content": user_input})

    r.set(MY_API_KEY, json.dumps(st.session_state.messages))
    message_history.append(user_prompted_input)

    ai_reply = ask_openai_via_primary(message_history)

    st.session_state.messages.append({"role": "assistant", "content": ai_reply})
    r.set(MY_API_KEY, json.dumps(st.session_state.messages))

message_history = json.loads(r.get(MY_API_KEY))
if message_history:
    for msg in message_history:
        if msg["role"] == "user":
            st.markdown(f"🧑‍💻 **You:** {msg['content']}")
        elif msg["role"] == "assistant":
            st.markdown(f"🤖 **AI:** {msg['content']}")

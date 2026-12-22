import streamlit as st
from services.bike_service import BikeService
from services.groq_service import GroqService

st.set_page_config(page_title="AI Bike Assistant", page_icon="🤖", layout="wide")
st.title("🤖 Electric Bike AI Assistant")
st.caption("Ask questions about products in the current catalogue.")

try:
    bikes = BikeService().get_all_bikes()
except Exception as exc:
    st.error(f"Could not load bike catalogue: {exc}")
    st.stop()

if "bike_chat_history" not in st.session_state:
    st.session_state.bike_chat_history = []

for message in st.session_state.bike_chat_history:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

question = st.chat_input("Ask about prices, stock, categories or product descriptions...")
if question:
    st.session_state.bike_chat_history.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)
    with st.chat_message("assistant"):
        with st.spinner("Checking the catalogue..."):
            try:
                answer = GroqService().ask_question(question, bikes)
                st.markdown(answer)
                st.session_state.bike_chat_history.append(
                    {"role": "assistant", "content": answer}
                )
            except Exception as exc:
                st.error(f"Groq request failed: {exc}")

if st.button("Clear conversation"):
    st.session_state.bike_chat_history = []
    st.rerun()

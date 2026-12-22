import streamlit as st
from config.firebase_config import FirebaseConfig

st.set_page_config(
    page_title="Electric Bike Marketplace",
    page_icon="🚲",
    layout="wide",
)

try:
    FirebaseConfig.initialize()
except Exception as exc:
    st.error(f"Firebase initialization failed: {exc}")
    st.info("Check the Firebase secrets in Streamlit Cloud.")
    st.stop()

st.title("🚲 Electric Bike Marketplace")
st.write("Discover electric bikes, explore product details, and get help from our AI assistant.")
st.markdown("""
Use the pages in the sidebar:
- **Browse Bikes** — explore the available inventory.
- **Admin Panel** — securely manage bike listings and stock.
- **AI Assistant** — ask questions about the bikes currently in the catalogue.
""")
st.divider()
st.caption("Powered by Streamlit, Firebase and Groq.")

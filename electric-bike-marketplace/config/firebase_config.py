import streamlit as st
import firebase_admin
from firebase_admin import credentials, firestore

@st.cache_resource
def initialize_firebase():

    try:
        # Reuse existing Firebase app
        if firebase_admin._apps:
            app = firebase_admin.get_app()
        else:
            firebase_config = dict(
                st.secrets["firebase_service_account"]
            )

            firebase_config["private_key"] = (
                firebase_config["private_key"].replace("\\n", "\n")
            )

            cred = credentials.Certificate(firebase_config)

            app = firebase_admin.initialize_app(cred)

        return app

    except Exception as e:
        st.error(f"Firebase initialization failed: {e}")
        return None


firebase_app = initialize_firebase()

if firebase_app:
    db = firestore.client(app=firebase_app)

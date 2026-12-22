import firebase_admin
import streamlit as st
from firebase_admin import credentials, firestore, storage


class FirebaseConfig:
    """Initializes and exposes the Firebase Admin SDK clients."""

    _app = None

    @classmethod
    def initialize(cls):
        if cls._app is None:
            service_account = dict(st.secrets["firebase_service_account"])
            cred = credentials.Certificate(service_account)
            cls._app = firebase_admin.initialize_app(
                cred,
                {"storageBucket": st.secrets["firebase"]["storage_bucket"]},
            )
        return cls._app

    @classmethod
    def get_firestore(cls):
        cls.initialize()
        return firestore.client()

    @classmethod
    def get_storage_bucket(cls):
        cls.initialize()
        return storage.bucket()

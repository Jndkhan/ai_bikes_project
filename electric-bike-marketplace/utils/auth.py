import hmac
import streamlit as st


class AdminAuth:
    @staticmethod
    def is_logged_in() -> bool:
        return bool(st.session_state.get("admin_logged_in", False))

    @staticmethod
    def login() -> bool:
        if AdminAuth.is_logged_in():
            return True

        st.subheader("Administrator login")
        with st.form("admin_login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Login", use_container_width=True)

        if submitted:
            expected_user = str(st.secrets["admin"]["username"])
            expected_password = str(st.secrets["admin"]["password"])
            valid = (
                hmac.compare_digest(username, expected_user)
                and hmac.compare_digest(password, expected_password)
            )
            if valid:
                st.session_state["admin_logged_in"] = True
                st.rerun()
            st.error("Incorrect username or password.")
        return False

    @staticmethod
    def logout() -> None:
        st.session_state["admin_logged_in"] = False
        st.rerun()

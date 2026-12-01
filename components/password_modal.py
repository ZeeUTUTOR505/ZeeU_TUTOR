import streamlit as st
from services.auth_service import AuthService


def render_password_modal(state):

    st.markdown("""
    <style>
    /* Background overlay */
    .stApp:has(.st-key-password_modal)::before {
        content: "";
        position: fixed;
        inset: 0;
        background: rgba(15, 23, 42, 0.55);
        backdrop-filter: blur(3px);
        z-index: 9998;
    }

    /* Modal container */
    .st-key-password_modal {
        position: fixed !important;
        top: 50% !important;
        left: 50% !important;
        transform: translate(-50%, -50%) !important;
        width: min(420px, 90vw) !important;
        background: #ffffff !important;
        border-radius: 14px;
        padding: 28px !important;
        z-index: 9999 !important;
        box-shadow: 0 20px 60px rgba(0,0,0,0.18);
        border: 1px solid #e5e7eb;
    }

    /* Typography */
    .st-key-password_modal h3 {
        color: #1e293b !important;
        font-size: 23px !important;
        font-weight: 650 !important;
        margin-bottom: 5px;
    }

    .st-key-password_modal p {
        color: #64748b;
        font-size: 14px;
    }

    .st-key-password_modal label {
        color: #334155 !important;
        font-weight: 500 !important;
    }

    /* Password input */
    .st-key-password_modal input {
        border-radius: 8px !important;
        border: 1px solid #cbd5e1 !important;
        background: #ffffff !important;
        color: #1e293b !important;
    }

    .st-key-password_modal input:focus {
        border-color: #3157a4 !important;
        box-shadow: 0 0 0 2px rgba(49,87,164,0.12) !important;
    }

    /* Buttons */
    .st-key-password_modal button {
        border-radius: 8px !important;
        min-height: 42px;
        font-weight: 500;
    }

    /* Primary button */
    .st-key-password_modal div[data-testid="stColumn"]:first-child button {
        background: #24469c !important;
        color: white !important;
        border: 1px solid #24469c !important;
    }

    /* Secondary button */
    .st-key-password_modal div[data-testid="stColumn"]:last-child button {
        background: white !important;
        color: #475569 !important;
        border: 1px solid #cbd5e1 !important;
    }

    </style>
    """, unsafe_allow_html=True)

    with st.container(key="password_modal"):

        st.markdown("### Enter password")
        st.markdown("Please enter your password to continue.")

        user_input = st.text_input(
            "Password",
            type="password",
            key="password_modal_input",
            placeholder="Enter your password"
        )

        col1, col2 = st.columns(2)

        with col1:
            if st.button("Continue", use_container_width=True):
                if AuthService.validate(
                    user_input,
                    st.session_state.password_type
                ):
                    st.session_state.ask_password = False
                    state.go("select_exam")
                else:
                    st.error("Incorrect password. Please try again.")

        with col2:
            if st.button("Cancel", use_container_width=True):
                st.session_state.ask_password = False
                st.session_state.pop("password_modal_input", None)
                st.rerun()

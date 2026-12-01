import streamlit as st
from services.email_service import EmailService
from utils.common import Validator
import streamlit as st
from services.email_service import EmailService
from utils.common import Validator


class RegisterPage:

    def __init__(self, state):
        self.state = state

    def _inject_theme_css(self):
        st.markdown(
            """
            <style>
            .reg-hero {
                background: linear-gradient(135deg, #f8fafc 0%, #eff6ff 100%);
                border: 1px solid #bfdbfe;
                border-left: 6px solid #2563eb;
                border-radius: 14px;
                padding: 20px 24px;
                margin-bottom: 20px;
                box-shadow: 0 4px 14px rgba(15, 23, 42, 0.05);
            }
            .reg-hero-badge {
                display: inline-block;
                background: #dbeafe;
                color: #1d4ed8;
                font-weight: 700;
                font-size: 0.8rem;
                padding: 3px 10px;
                border-radius: 999px;
                margin-bottom: 8px;
            }
            .reg-hero-title {
                margin: 0 0 4px 0;
                color: #0f172a;
                font-size: 1.5rem;
                font-weight: 700;
            }
            .reg-hero-sub {
                margin: 0;
                color: #475569;
                font-size: 0.95rem;
            }
            .reg-section-header {
                margin: 18px 0 10px 0;
                padding-bottom: 6px;
                border-bottom: 1px solid #e2e8f0;
                color: #0f172a;
                font-size: 1.05rem;
                font-weight: 700;
            }
            .reg-section-sub {
                color: #64748b;
                font-size: 0.85rem;
                font-weight: 400;
                margin-left: 8px;
            }
            .field-label {
                font-weight: 600;
                font-size: 0.95rem;
                color: #0f172a;
                margin-top: 10px;
                margin-bottom: 6px;
            }
            div[data-testid="stTextInput"] input {
                border-radius: 12px !important;
                border: 1px solid #bfdbfe !important;
                background: #ffffff !important;
                color: #0f172a !important;
                padding: 0.65rem 0.9rem !important;
                box-shadow: 0 2px 6px rgba(15, 23, 42, 0.03);
            }
            div[data-testid="stTextInput"] input:focus {
                border-color: #2563eb !important;
                box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.14) !important;
            }
            div[data-testid="stButton"] > button {
                width: 100%;
                border-radius: 12px;
                border: 1px solid #bfdbfe;
                background: #ffffff;
                color: #0f172a;
                font-weight: 600;
                padding: 0.75rem 1rem;
                transition: all 0.18s ease;
                box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
            }
            div[data-testid="stButton"] > button:hover {
                background: #eff6ff;
                border-color: #2563eb;
                color: #1d4ed8;
                transform: translateY(-1px);
            }
            </style>
            """,
            unsafe_allow_html=True,
        )

    def render(self):
        self._inject_theme_css()

        st.markdown(
            """
            <div class="reg-hero">
                <div class="reg-hero-badge">STUDENT REGISTRATION</div>
                <div class="reg-hero-title">Course Registration</div>
                <p class="reg-hero-sub">
                    Enter your details below and our team will reach out to confirm your enrollment.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            """
            <div class="reg-section-header">
                Student Details
                <span class="reg-section-sub">• Required information</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown('<div class="field-label">Full Name</div>',
                    unsafe_allow_html=True)
        name = st.text_input(
            "Full Name",
            placeholder="e.g., Somchai Jaidee",
            label_visibility="collapsed",
            key="register_name",
        )

        st.markdown('<div class="field-label">Grade / Level</div>',
                    unsafe_allow_html=True)
        grade = st.text_input(
            "Grade / Level",
            placeholder="e.g., Grade 6, Grade 9, Grade 12",
            label_visibility="collapsed",
            key="register_grade",
        )

        st.markdown('<div class="field-label">Phone Number</div>',
                    unsafe_allow_html=True)
        phone = st.text_input(
            "Phone Number",
            placeholder="08xxxxxxxx",
            label_visibility="collapsed",
            key="register_phone",
        )

        st.markdown("<div style='height: 12px;'></div>",
                    unsafe_allow_html=True)

        if st.button("Submit Registration", key="submit_registration", use_container_width=True):
            if not name.strip():
                st.warning("Please enter your full name.")
            elif not grade.strip():
                st.warning("Please enter your grade or level.")
            elif not Validator.is_valid_phone(phone):
                st.warning("Please enter a valid phone number.")
            else:
                with st.spinner("Sending registration..."):
                    success = EmailService.send_register(
                        name=name.strip(),
                        grade=grade.strip(),
                        phone=phone.strip(),
                    )

                if success:
                    st.success(
                        "Registration submitted. We will contact you shortly.")
                else:
                    st.error(
                        "Could not send your registration. Please try again.")

        st.markdown("<div style='height: 10px;'></div>",
                    unsafe_allow_html=True)
        if st.button("Back to Home", key="back_to_home_from_register", use_container_width=True):
            self.state.go("home")

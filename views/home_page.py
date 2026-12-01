from pathlib import Path
import streamlit as st

from components.password_modal import render_password_modal
from views.home import render_home, render_teachers
from utils.image_utils import get_base64
from styles.main_style import apply_style


BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR.parent / "assets"


class HomePage:

    def __init__(self, state):
        self.state = state

        self.fb_icon = get_base64(ASSETS_DIR / "facebook.png")
        self.line_icon = get_base64(ASSETS_DIR / "line.png")
        self.phone_icon = get_base64(ASSETS_DIR / "phone.png")

    def _render_running_pets(self, items: list[dict]):
        """
        Renders animated items running along the top edge of the top notice
        without a text label.
        """
        walkers_html = ""
        for item in items:
            emoji = item.get("emoji", "🐈")
            duration = item.get("duration", "14s")
            delay = item.get("delay", "0s")
            bottom = item.get("bottom", "2px")
            size = item.get("size", "1.15rem")

            walkers_html += f"""
            <div class="pet-walker"
                 style="bottom: {bottom}; font-size: {size}; animation-duration: {duration}; animation-delay: {delay};"
                 onclick="
                    const msgs = ['✨ Keep going!', '📘 Math time!', '🔥 You got this!', '🐾 Running...'];
                    this.title = msgs[Math.floor(Math.random() * msgs.length)];
                 ">
                <span class="pet-sprite">{emoji}</span>
            </div>
            """

        st.html(f"""
<style>
.notice-pet-wrapper {{
    position: relative;
    width: 100%;
    margin-top: 14px;
    margin-bottom: 12px;
}}

.pet-runway {{
    position: relative;
    width: 100%;
    height: 24px;
    margin-bottom: -12px;
    overflow: hidden;
    pointer-events: none;
    z-index: 3;
}}

.pet-walker {{
    position: absolute;
    left: 0;
    line-height: 1;
    cursor: pointer;
    pointer-events: auto;
    animation-name: petPatrol;
    animation-timing-function: linear;
    animation-iteration-count: infinite;
}}

.pet-sprite {{
    display: inline-block;
    animation: petBounce 0.32s ease-in-out infinite alternate;
}}

.pet-walker:hover .pet-sprite {{
    animation: petBounce 0.16s ease-in-out infinite alternate;
}}

@keyframes petPatrol {{
    0% {{
        left: 16px;
        transform: scaleX(1);
    }}
    48% {{
        left: calc(100% - 44px);
        transform: scaleX(1);
    }}
    50% {{
        left: calc(100% - 44px);
        transform: scaleX(-1);
    }}
    98% {{
        left: 16px;
        transform: scaleX(-1);
    }}
    100% {{
        left: 16px;
        transform: scaleX(1);
    }}
}}

@keyframes petBounce {{
    0% {{
        transform: translateY(0px) rotate(-3deg);
    }}
    100% {{
        transform: translateY(-3px) rotate(3deg);
    }}
}}

.top-notice {{
    position: relative;
    background: #eff6ff;
    border: 1px solid #bfdbfe;
    border-left: 5px solid #0056d2;
    color: #003d99;
    border-radius: 10px;
    padding: 12px 16px 9px 16px;
    font-size: 0.88rem;
    font-weight: 600;
    margin-bottom: 0;
    z-index: 1;
}}
</style>

<div class="notice-pet-wrapper">
    <div class="pet-runway">
        {walkers_html}
    </div>
    <div class="top-notice">
        เปิดรับสมัครนักเรียนใหม่ ที่นั่งมีจำนวนจำกัด🔥🔥
    </div>
</div>
""")

    @staticmethod
    def load_style():

        css = apply_style("", "", "", "")

        st.html(f"""
<style>
{css}

.stApp {{
    background-color: #ffffff !important;
}}

/* Top announcement */
.top-notice {{
    background: #eff6ff;
    border: 1px solid #bfdbfe;
    border-left: 5px solid #0056d2;
    color: #003d99;
    border-radius: 10px;
    padding: 9px 16px;
    font-size: 0.88rem;
    font-weight: 600;
    margin-bottom: 12px;
}}

/* Navigation brand */
.nav-brand {{
    font-size: 1.25rem;
    font-weight: 800;
    color: #0056d2;
    letter-spacing: -0.02em;
    line-height: 2.35rem;
    white-space: nowrap;
}}

.nav-brand span {{
    color: #0f172a;
    font-weight: 700;
}}

/* General navigation buttons */
div[data-testid="stButton"] > button {{
    height: 2.35rem;
    min-height: 2.35rem;
    border-radius: 999px;
    border: 1px solid transparent;
    background: transparent;
    color: #1e293b;
    font-size: 0.84rem;
    font-weight: 600;
    padding: 0 0.65rem;
    transition: all 0.18s ease;
    box-shadow: none;
    white-space: nowrap;
}}

div[data-testid="stButton"] > button:hover {{
    background: #f1f5f9;
    border-color: #e2e8f0;
    color: #0056d2;
}}

/* Placement Test - Light Blue */
.st-key-nav_prelearn button {{
    background: #eaf4ff !important;
    border: 1px solid #c5e1ff !important;
    color: #0756a6 !important;
    font-weight: 700 !important;
    height: 2.55rem !important;
    border-radius: 999px !important;
    transition: all 0.2s ease;
}}

.st-key-nav_prelearn button:hover {{
    background: #d8ebff !important;
    border-color: #91c5ff !important;
    color: #00458f !important;
    box-shadow: 0 3px 9px rgba(0, 86, 210, 0.10);
    transform: translateY(-1px);
}}

/* Take Exam - Strong Blue */
.st-key-nav_exam button {{
    background: #2450c5 !important;
    border: 1px solid #2450c5 !important;
    color: #ffffff !important;
    font-weight: 700 !important;
    height: 2.55rem !important;
    border-radius: 999px !important;
    transition: all 0.2s ease;
}}

.st-key-nav_exam button:hover {{
    background: #193fa8 !important;
    border-color: #193fa8 !important;
    color: #ffffff !important;
    box-shadow: 0 3px 10px rgba(36, 80, 197, 0.22);
    transform: translateY(-1px);
}}

/* Register button */
.st-key-nav_register button {{
    height: 3rem !important;
    min-height: 3rem !important;
    border-radius: 999px !important;
    background: #0068c9 !important;
    border: 1px solid #0068c9 !important;
    color: #ffffff !important;
    font-size: 0.95rem !important;
    font-weight: 700 !important;
    letter-spacing: 0.01em;
    padding: 0 1rem !important;
    box-shadow: 0 3px 10px rgba(0, 86, 210, 0.18);
    transition: all 0.2s ease;
    white-space: nowrap;
}}

.st-key-nav_register button:hover {{
    background: #0056aa !important;
    border-color: #0056aa !important;
    color: #ffffff !important;
    box-shadow: 0 5px 14px rgba(0, 86, 210, 0.28);
    transform: translateY(-1px);
}}

.st-key-nav_register button:active {{
    transform: translateY(0);
    box-shadow: 0 2px 5px rgba(0, 86, 210, 0.2);
}}

/* Value strip */
.value-strip {{
    background: #0056d2;
    border-radius: 14px;
    padding: 18px 24px;
    margin: 18px 0 24px 0;
    display: flex;
    justify-content: space-around;
    align-items: center;
    flex-wrap: wrap;
    gap: 16px;
    color: #ffffff;
    box-shadow: 0 6px 18px rgba(0, 86, 210, 0.16);
}}

.value-item {{
    display: inline-flex;
    align-items: center;
    gap: 10px;
    font-size: 1rem;
    font-weight: 700;
}}

.value-badge {{
    width: 30px;
    height: 30px;
    border-radius: 999px;
    border: 1.5px solid rgba(255, 255, 255, 0.75);
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 0.85rem;
    font-weight: 800;
}}

/* Footer */
.footer {{
    background: #f8fafc;
    border-top: 1px solid #e2e8f0;
    padding: 35px 24px;
    margin-top: 35px;
    border-radius: 12px;
}}

.footer-content {{
    max-width: 1100px;
    margin: auto;
}}

.footer-title {{
    font-size: 1.2rem;
    font-weight: 800;
    color: #0f172a;
    margin-bottom: 20px;
}}

.footer-links {{
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 28px;
}}

.footer-item {{
    display: inline-flex;
    align-items: center;
    gap: 10px;
    color: #334155;
    text-decoration: none;
    font-size: 0.95rem;
    font-weight: 600;
    transition: color 0.2s ease;
}}

.footer-item:hover {{
    color: #0056d2;
}}

.footer-item img {{
    width: 26px;
    height: 26px;
    object-fit: contain;
}}

.st-key-nav_promo button {{
    padding: 0 1rem !important;
    font-size: 0.84rem !important;
}}
</style>
""")

    # --------------------------------------------------
    # NAVIGATION BAR
    # --------------------------------------------------

    def _render_navbar(self):

        cols = st.columns(
            [1.8, 1.35, 1.0, 1.15, 1.5, 1.0, 1.05, 1.85],
            vertical_alignment="center"
        )

        # Brand
        with cols[0]:
            st.html("""
<div class="nav-brand">
    ZeeU <span>Tutor</span>
</div>
""")

        # Placement Test
        with cols[1]:
            if st.button(
                "ก่อนเรียน",
                key="nav_prelearn",
                use_container_width=True
            ):
                st.session_state.password_type = "prelearn"
                st.session_state.ask_password = True

        # Take Exam
        with cols[2]:
            if st.button(
                "Exam",
                key="nav_exam",
                use_container_width=True
            ):
                st.session_state.password_type = "exam"
                st.session_state.ask_password = True

        # Courses
        with cols[3]:
            if st.button(
                "Courses",
                key="nav_courses",
                use_container_width=True
            ):
                st.toast(
                    "Secondary mathematics courses (M.1–M.6)",
                    icon="📘"
                )

        # Promotions
        with cols[4]:
            if st.button(
                "Promotions",
                key="nav_promo",
                use_container_width=True
            ):
                st.toast(
                    "10% off when registering with 2 or more students",
                    icon="🏷️"
                )

        # Trial Class
        with cols[5]:
            if st.button(
                "Trial",
                key="nav_trial",
                use_container_width=True
            ):
                st.toast(
                    "Free trial session and diagnostic check available",
                    icon="✏️"
                )

        # 24 Game
        with cols[6]:
            if st.button(
                "Game",
                key="nav_game",
                use_container_width=True
            ):
                self.state.go("game")

        # Register Online
        with cols[7]:
            if st.button(
                "Register",
                key="nav_register",
                use_container_width=True
            ):
                self.state.go("register")

    # --------------------------------------------------
    # VALUE STRIP
    # --------------------------------------------------

    def _render_value_strip(self):

        st.html("""
<div class="value-strip">

    <div class="value-item">
        <span class="value-badge">01</span>
        <span>Engaging Lessons</span>
    </div>

    <div class="value-item">
        <span class="value-badge">02</span>
        <span>Easy to Understand</span>
    </div>

    <div class="value-item">
        <span class="value-badge">03</span>
        <span>Proven Results</span>
    </div>

</div>
""")

    # --------------------------------------------------
    # MAIN PAGE
    # --------------------------------------------------

    def render(self):

        HomePage.load_style()
        self._render_running_pets(
            items=[
                {"emoji": "❄️", "duration": "12s", "delay": "0s", "bottom": "1px"},
                {"emoji": "☃️", "duration": "15s",
                    "delay": "-5s", "bottom": "-0.1px"},
                {"emoji": "𓂃 ˚.🎀༘⋆ ࣪⋆🧣˚ ༘", "duration": "16s",
                 "delay": "-11s", "bottom": "0px"},
                {"emoji": "🎅🏼", "duration": "11s",
                 "delay": "-14s", "bottom": "0px"},
            ]
        )

        # Navigation
        self._render_navbar()

        # Password modal
        if st.session_state.get("ask_password"):
            render_password_modal(self.state)

        # Homepage content
        render_home()

        # Features
        self._render_value_strip()

        # Teachers
        render_teachers()

        # Footer
        self.render_announcement()

    # --------------------------------------------------
    # FOOTER
    # --------------------------------------------------

    def render_announcement(self):

        st.html(f"""
<div class="footer">

    <div class="footer-content">

        <div class="footer-title">
            ZeeU TUTOR | Contact Us
        </div>

        <div class="footer-links">

            <a href="https://www.facebook.com/profile.php?id=61586686648790"
               target="_blank"
               rel="noopener noreferrer"
               class="footer-item">

                <img src="data:image/png;base64,{self.fb_icon}">
                <span>ZeeuTUTOR</span>

            </a>

            <a href="https://line.me/ti/g2/Xz8aX7jDsDKEsJKESX6-cCcWg8vNKrRNnLiy-g"
               target="_blank"
               rel="noopener noreferrer"
               class="footer-item">

                <img src="data:image/png;base64,{self.line_icon}">
                <span>OpenChat</span>

            </a>

            <a href="tel:0652941928"
               class="footer-item">

                <img src="data:image/png;base64,{self.phone_icon}">
                <span>065-294-1928</span>

            </a>

        </div>

    </div>

</div>
""")

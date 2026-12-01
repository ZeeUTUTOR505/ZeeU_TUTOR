import streamlit as st
import pytz
from datetime import datetime
import itertools
import operator
import random
from collections import Counter
import hashlib
from fractions import Fraction


class GamePage:

    def __init__(self, state):
        self.state = state

        self.ops = [
            ('+', operator.add),
            ('-', operator.sub),
            ('*', operator.mul),
            ('/', operator.truediv)
        ]

    def get_daily_seed(self, name, today_str):
        raw = f"{name}-{today_str}"
        return int(hashlib.md5(raw.encode()).hexdigest(), 16)

    def is_valid_set(self, s):
        count = Counter(s)
        return all(v <= 2 for v in count.values())

    def generate_expressions(self, a, b, c, d, op1, op2, op3):
        op1_sym, _ = op1
        op2_sym, _ = op2
        op3_sym, _ = op3

        return [
            f"(({a}{op1_sym}{b}){op2_sym}{c}){op3_sym}{d}",
            f"({a}{op1_sym}({b}{op2_sym}{c})){op3_sym}{d}",
            f"{a}{op1_sym}(({b}{op2_sym}{c}){op3_sym}{d})",
            f"{a}{op1_sym}({b}{op2_sym}({c}{op3_sym}{d}))",
            f"({a}{op1_sym}{b}){op2_sym}({c}{op3_sym}{d})"
        ]

    def solve_num(self, nums, ans):
        ans = Fraction(ans)

        for perm in set(itertools.permutations(nums)):
            a, b, c, d = map(Fraction, perm)

            for op1 in self.ops:
                for op2 in self.ops:
                    for op3 in self.ops:
                        expressions = self.generate_expressions(
                            a, b, c, d,
                            op1, op2, op3
                        )

                        for expr in expressions:
                            try:
                                result = eval(expr)
                                if result == ans:
                                    return expr
                            except ZeroDivisionError:
                                continue

        return None

    def generate_solvable_sets(self, n, ans, seed):
        digits = list(range(1, 10))
        all_sets = list(itertools.combinations_with_replacement(digits, 4))

        rng = random.Random(seed)
        rng.shuffle(all_sets)

        results = []
        for s in all_sets:
            if not self.is_valid_set(s):
                continue

            solution = self.solve_num(s, ans)
            if solution:
                results.append({
                    "digits": list(s),
                    "solution": solution
                })

            if len(results) >= n:
                break

        return results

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
            .game-meta-bar {
                display: flex;
                flex-wrap: wrap;
                gap: 12px;
                align-items: center;
                justify-content: space-between;
                background: #ffffff;
                border: 1px solid #bfdbfe;
                border-radius: 12px;
                padding: 14px 18px;
                margin-bottom: 16px;
                box-shadow: 0 2px 6px rgba(15, 23, 42, 0.03);
            }
            .game-meta-item {
                color: #0f172a;
                font-size: 0.95rem;
                font-weight: 600;
            }
            .game-target-pill {
                background: #eff6ff;
                border: 1px solid #93c5fd;
                color: #1d4ed8;
                font-weight: 700;
                font-size: 0.95rem;
                padding: 6px 14px;
                border-radius: 999px;
            }
            .puzzle-card {
                background: #ffffff;
                border: 1px solid #bfdbfe;
                border-left: 5px solid #2563eb;
                border-radius: 12px;
                padding: 14px 18px;
                margin-bottom: 10px;
                box-shadow: 0 2px 6px rgba(15, 23, 42, 0.03);
                display: flex;
                align-items: center;
                justify-content: space-between;
                gap: 12px;
            }
            .puzzle-index {
                background: #dbeafe;
                color: #1d4ed8;
                font-weight: 700;
                font-size: 0.82rem;
                padding: 4px 10px;
                border-radius: 999px;
                white-space: nowrap;
            }
            .puzzle-digits {
                color: #0f172a;
                font-size: 1.3rem;
                font-weight: 700;
                letter-spacing: 0.25rem;
                font-variant-numeric: tabular-nums;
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

        bkk_tz = pytz.timezone('Asia/Bangkok')
        now = datetime.now(bkk_tz)
        today_str = now.strftime("%Y-%m-%d")
        target = now.day

        st.markdown(
            """
            <div class="reg-hero">
                <div class="reg-hero-badge">DAILY NUMBER PUZZLE</div>
                <div class="reg-hero-title">Game 24</div>
                <p class="reg-hero-sub">
                    Combine all four digits using +, -, x, and ÷
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if "player_name" not in st.session_state:
            st.session_state.player_name = None

        if st.session_state.player_name is None:
            st.markdown(
                """
                <div class="reg-section-header">
                    Player Setup
                    <span class="reg-section-sub">• Required to generate today's sets</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

            st.markdown('<div class="field-label">Player Name</div>',
                        unsafe_allow_html=True)
            name = st.text_input(
                "Player Name",
                placeholder="e.g., Somchai",
                label_visibility="collapsed",
                key="game_player_name_input",
            )

            st.markdown("<div style='height: 12px;'></div>",
                        unsafe_allow_html=True)

            if st.button("Start Game", key="start_game_btn", use_container_width=True):
                if name.strip():
                    st.session_state.player_name = name.strip()
                    st.rerun()
                else:
                    st.warning("Please enter your name.")

            st.markdown("<div style='height: 10px;'></div>",
                        unsafe_allow_html=True)
            if st.button("Back to Home", key="back_to_home_from_game_login", use_container_width=True):
                self.state.go("home")

            return

        name = st.session_state.player_name

        st.markdown(
            f"""
            <div class="game-meta-bar">
                <div class="game-meta-item">Player: <strong>{name}</strong> &nbsp;•&nbsp; Date: <strong>{today_str}</strong></div>
                <div class="game-target-pill">Target Today: {target}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            """
            <div class="reg-section-header">
                Today's Number Sets
                <span class="reg-section-sub">• 10 solvable sets</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        seed = self.get_daily_seed(name, today_str)
        cache_key = f"game_sets_{name}_{today_str}"

        if cache_key not in st.session_state:
            st.session_state[cache_key] = self.generate_solvable_sets(
                10, target, seed
            )

        sets = st.session_state[cache_key]

        for i, item in enumerate(sets, 1):
            col1, col2 = st.columns([3, 1], vertical_alignment="center")

            digits_text = "  ".join(map(str, item["digits"]))

            with col1:
                st.markdown(
                    f"""
                    <div class="puzzle-card">
                        <span class="puzzle-index">Set #{i}</span>
                        <span class="puzzle-digits">{digits_text}</span>
                        <span style="width: 48px;"></span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            with col2:
                pwd_key = f"pwd_open_{i}"

                if st.button(f"Reveal #{i}", key=f"reveal_btn_{i}", use_container_width=True):
                    st.session_state[pwd_key] = not st.session_state.get(
                        pwd_key, False)

            if st.session_state.get(pwd_key, False):
                password = st.text_input(
                    f"Solution Password #{i}",
                    type="password",
                    placeholder="Enter password",
                    key=f"pwd_input_{i}",
                )

                if password == "game24":
                    st.success(f"{item['solution']} = {target}")
                elif password:
                    st.error("Incorrect password.")

        st.markdown("<div style='height: 12px;'></div>",
                    unsafe_allow_html=True)
        if st.button("Back to Home", key="back_to_home_from_game", use_container_width=True):
            self.state.go("home")

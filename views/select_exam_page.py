import streamlit as st


class SelectExamPage:
    LEVEL_GROUPS = [
        {
            "title": "ระดับประถมศึกษา - มัธยมต้น",
            "subtitle": "เนื้อหา ประถม - ม.ต้น",
            "levels": [
                ("p6", "ป.6", "ประถมศึกษาปีที่ 6"),
                ("m1", "ม.1", "มัธยมศึกษาปีที่ 1"),
                ("m2", "ม.2", "มัธยมศึกษาปีที่ 2"),
                ("m3", "ม.3", "มัธยมศึกษาปีที่ 3"),
            ],
        },
        {
            "title": "ระดับมัธยมศึกษาตอนปลาย",
            "subtitle": "เนื้อหา ม.ปลาย",
            "levels": [
                ("m4", "ม.4", "มัธยมศึกษาปีที่ 4"),
                ("m5", "ม.5", "มัธยมศึกษาปีที่ 5"),
                ("m6", "ม.6", "มัธยมศึกษาปีที่ 6"),
            ],
        },
        {
            "title": "เตรียมสอบ",
            "subtitle": "ชุดข้อสอบสำหรับเตรียมสอบเข้า",
            "levels": [
                ("pcc1", "PCC1", "หลักสูตร จุฬาภรณ์ ม.1"),
                ("pcc4", "PCC4", "หลักสูตร จุฬาภรณ์ ม.4"),
                ("skm1", "SKM1", "หลักสูตร สระแก้ว ม.1"),
                ("skm4", "SKM4", "หลักสูตร สระแก้ว ม.4"),
            ],
        },
    ]

    def __init__(self, state):
        self.state = state

    def _inject_theme_css(self):
        st.markdown(
            """
            <style>
            .exam-hero {
                background: linear-gradient(135deg, #f8fafc 0%, #eff6ff 100%);
                border: 1px solid #bfdbfe;
                border-left: 6px solid #2563eb;
                border-radius: 14px;
                padding: 20px 24px;
                margin-bottom: 20px;
                box-shadow: 0 4px 14px rgba(15, 23, 42, 0.05);
            }
            .exam-hero-badge {
                display: inline-block;
                background: #dbeafe;
                color: #1d4ed8;
                font-weight: 700;
                font-size: 0.8rem;
                padding: 3px 10px;
                border-radius: 999px;
                margin-bottom: 8px;
            }
            .exam-hero-title {
                margin: 0 0 4px 0;
                color: #0f172a;
                font-size: 1.5rem;
                font-weight: 700;
            }
            .exam-hero-sub {
                margin: 0;
                color: #475569;
                font-size: 0.95rem;
            }
            .group-header {
                margin: 18px 0 10px 0;
                padding-bottom: 6px;
                border-bottom: 1px solid #e2e8f0;
                color: #0f172a;
                font-size: 1.05rem;
                font-weight: 700;
            }
            .group-sub {
                color: #64748b;
                font-size: 0.85rem;
                font-weight: 400;
                margin-left: 8px;
            }
            /* Style Streamlit buttons cleanly */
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
            <div class="exam-hero">
                <div class="exam-hero-badge">SELECT LEVEL</div>
                <div class="exam-hero-title">เลือกระดับข้อสอบ</div>
                <p class="exam-hero-sub">
                    เลือกระดับชั้นหรือหลักสูตรที่ต้องการทำแบบทดสอบ
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        for group in self.LEVEL_GROUPS:
            st.markdown(
                f"""
                <div class="group-header">
                    {group["title"]}
                    <span class="group-sub">• {group["subtitle"]}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

            cols = st.columns(3)
            for idx, (lvl, short_label, desc) in enumerate(group["levels"]):
                with cols[idx % 3]:
                    if st.button(
                        f"{short_label} — {desc}",
                        key=f"select_level_{lvl}",
                        use_container_width=True,
                    ):
                        st.session_state.level = lvl
                        self.state.go("start_exam")

        st.markdown("<div style='height: 16px;'></div>",
                    unsafe_allow_html=True)
        if st.button("⬅ กลับหน้าหลัก", key="back_to_home_from_select"):
            self.state.go("home")

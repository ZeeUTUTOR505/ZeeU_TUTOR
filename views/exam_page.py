import streamlit as st
from services.exam_service import ExamService, ExamUnderDevelopmentError
from services.email_service import EmailService
from utils.common import LogSubmission, clean_student_name
import os
import random

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class ExamPage:

    def __init__(self, state):
        self.state = state

    def _inject_theme_css(self):
        st.markdown(
            """
            <style>
            .exam-setup-hero {
                background: linear-gradient(135deg, #f8fafc 0%, #eff6ff 100%);
                border: 1px solid #bfdbfe;
                border-left: 6px solid #2563eb;
                border-radius: 14px;
                padding: 20px 24px;
                margin: 12px 0 20px 0;
                box-shadow: 0 4px 14px rgba(15, 23, 42, 0.05);
            }
            .exam-setup-badge {
                display: inline-block;
                background: #dbeafe;
                color: #1d4ed8;
                font-weight: 700;
                font-size: 0.8rem;
                padding: 3px 10px;
                border-radius: 999px;
                margin-bottom: 8px;
            }
            .exam-setup-title {
                margin: 0 0 4px 0;
                color: #0f172a;
                font-size: 1.45rem;
                font-weight: 700;
            }
            .exam-setup-sub {
                margin: 0;
                color: #475569;
                font-size: 0.95rem;
            }
            .setup-section-label {
                color: #0f172a;
                font-size: 1rem;
                font-weight: 700;
                margin: 14px 0 6px 0;
            }
            div[data-testid="stTextInput"] input {
                border-radius: 10px;
                border: 1px solid #bfdbfe;
                background: #ffffff;
            }
            div[data-testid="stTextInput"] input:focus {
                border-color: #2563eb;
                box-shadow: 0 0 0 2px rgba(37, 99, 235, 0.15);
            }
            div[data-testid="stButton"] > button {
                border-radius: 12px;
                border: 1px solid #bfdbfe;
                background: #ffffff;
                color: #0f172a;
                font-weight: 600;
                padding: 0.65rem 1rem;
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

        if st.session_state.get("page") == "start_exam":
            self.render_start()
        else:
            self.render_exam()

    def render_start(self):
        if st.button("⬅ กลับหน้าเลือกข้อสอบ"):
            st.session_state.page = "select_exam"

        level_label = str(st.session_state.get("level", "")).upper()
        level_badge = f" • ระดับ {level_label}" if level_label else ""

        st.markdown(
            f"""
            <div class="exam-setup-hero">
                <div class="exam-setup-badge">EXAM{level_badge}</div>
                <div class="exam-setup-title">ก่อนเริ่มทำข้อสอบ</div>
                <p class="exam-setup-sub">
                    กรอกชื่อผู้สอบ เลือกประเภทแบบทดสอบ และเลือกชุดข้อสอบ
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            '<div class="setup-section-label">ชื่อผู้สอบ</div>', unsafe_allow_html=True)
        raw_name = st.text_input(
            "ชื่อ",
            placeholder="ชื่อ-นามสกุล",
            label_visibility="collapsed",
            key="exam_student_name_input",
        )
        name = clean_student_name(raw_name)

        is_prelearn = st.session_state.get("password_type") == "prelearn"

        if is_prelearn:
            test_type = "prelearn"
            st.markdown(
                """
                <div style="
                    background: #eff6ff;
                    border: 1px solid #bfdbfe;
                    border-radius: 10px;
                    padding: 10px 14px;
                    color: #1d4ed8;
                    font-weight: 600;
                    margin: 12px 0;
                ">
                    ประเภทแบบทดสอบ: Prelearn
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                '<div class="setup-section-label">ประเภทแบบทดสอบ</div>', unsafe_allow_html=True)
            test_type = st.radio(
                "ประเภท",
                ["Pre-test", "Post-test"],
                horizontal=True,
                label_visibility="collapsed",
                key="exam_test_type_radio",
            )

        st.markdown('<div class="setup-section-label">ชุดข้อสอบ</div>',
                    unsafe_allow_html=True)
        exam_set = st.radio(
            "ชุดข้อสอบ",
            [*range(1, 11)],
            horizontal=True,
            label_visibility="collapsed",
            key="exam_set_radio",
        )

        st.markdown("<div style='height: 12px;'></div>",
                    unsafe_allow_html=True)
        if st.button("เริ่มทำข้อสอบ ▶", key="start_exam_btn", use_container_width=True):
            if not name:
                st.warning("กรอกชื่อ")
            else:
                st.session_state.student_name = name
                st.session_state.test_type = test_type
                st.session_state.exam_set = exam_set
                self.state.go("exam")

    def render_exam(self):

        level = st.session_state.level
        name = st.session_state.student_name
        seed = hash(name)
        rnd = random.Random(seed)

        if st.button("⬅ กลับหน้าเลือกข้อสอบ"):
            st.session_state.page = "select_exam"

        st.title(f"ข้อสอบ {level.upper()}")
        st.write(f"👤 {name}")

        try:
            questions, path = ExamService.load(
                level,
                st.session_state.test_type,
                st.session_state.exam_set,
                name,
            )
        except ExamUnderDevelopmentError:
            ExamService.render_under_development(
                level,
                st.session_state.test_type,
                st.session_state.exam_set,
            )
            st.stop()

        user_answers = []

        for i, q in enumerate(questions, 1):
            st.subheader(f"ข้อ {i}")
            st.write(q["question"])

            if q.get("image"):
                image_path = os.path.join(BASE_DIR, q["image"])
                if os.path.exists(image_path):
                    st.image(image_path, width=300)

            if q["choices"]:
                choices = q["choices"].copy()
                rnd.shuffle(choices)

                ans = st.radio(
                    "เลือกคำตอบ",
                    choices,
                    key=f"q_{i}",
                    index=None
                )

            elif q["choices"] is None:
                ans = st.text_input(
                    "คำตอบ",
                    key=f"q_{i}"
                )

            else:
                ans = ""

            user_answers.append((q, ans))

        if st.button("ส่ง"):
            if not LogSubmission.can_submit(name, level, st.session_state.test_type):
                st.error("⛔ คุณส่งผลสอบไปแล้ว กรุณารอ 1 ชั่วโมงก่อนส่งใหม่")
                return

            score, detail = ExamService.score(user_answers)

            percentage = (score / len(questions)) * 100

            with st.spinner("📤 กำลังส่งผลสอบ... กรุณารอสักครู่"):

                EmailService.send_exam(
                    question_path=path,
                    student_name=name,
                    level=level,
                    test_type=st.session_state.test_type,
                    score=score,
                    total=len(questions),
                    result_detail=detail
                )

                LogSubmission.save_submit_time(
                    name, level, st.session_state.test_type)

            st.success(f"✅ ผลสอบถูกส่งเข้าระบบแล้ว!")

            if percentage >= 50:
                st.success(f"🎉 ยินดีด้วย! ได้คะแนนเกินครึ่งเลยน้า น้อง {name}")
            else:
                st.error(
                    f"❌ เสียใจด้วย! คะแนนไม่ถึงครึ่งนะ น้อง {name} ลองกลับไปทบทวนใหม่น้า")

            render_score_popup(name, percentage)


TOP_SCORE_POPUPS = [
    ("👑 ร่างทองลงประทับ",
     "ทะลุ 80% ไปเลยจ้า! ระดับนี้ไม่ใช่แค่มีสติแล้วนะ แต่คือเริ่ดจริง"),
    ("🤩 โหดเกินต้านจัด ๆ",
     "คะแนนระดับตัวท็อปขนาดนี้ รู้เลยว่าเข้าใจจริง! เก่งมากเลยนะ"),
    ("🚀 พุ่งแรงแซงทุกโค้ง",
     "เกิน 80% แบบสวย ๆ สับ ๆ! ตึงๆ รักษามาตรฐานไว้นะ"),
    ("🔥 ตึงจัดปลัดบอก",
     "เห็นคะแนนแล้วต้องยืนปรบมือให้เลย เกิน 80% แบบนี้เตรียมขึ้นแท่นคน(หู)ตึงเลย!"),
    ("👑 เกินไปปะเนี่ยยย!",
     "ทะลุ 80% เฉยเลยอะ?! เห็นเลยว่าตั้งใจและทุ่มเทมาขนาดไหน แบบนี้คือของจริงไม่จกตา!"),
    ("🤩 มงลงเลยทีนี้",
     "เกิน 80% ไปแล้ววว! ทุกข้อที่นั่งคิด ทุกชั่วโมงที่อดทนอ่าน มันออกดอกออกผลแล้ววันนี้ เก่งจนไม่รู้จะชมยังไงแล้วเนี่ย"),
    ("🚀 โคตรโหดอ่าาา",
     "คะแนนระดับนี้ไม่ได้มาเพราะดวงดีแน่ ๆ แต่เพราะตั้งใจทำมาเต็มที่จริง ๆ ยอมรับเลยว่าเก่งเกินเบอร์มาก!"),
    ("🔥 ตัวตึงของแทร่!",
     "เกิน 80% แบบสมศักดิ์ศรีคนตั้งใจจริงสุด ๆ! เห็นความพยายามแล้ว สุดจัด!"),
    ("✨ พีคจนต้องลุกขึ้นตบมือ",
     "เก่งเว่อร์อะพี่! ไม่ใช่แค่ทำได้ แต่คือตั้งใจทำมาแบบสุดทางจริง ๆ คะแนนนี้ อวดได้เลย ไม่ต้องกั๊ก!"),
]
HIGH_SCORE_POPUPS = [
    ("😏 เกินครึ่งแบบเนียน ๆ",
     "ทะลุครึ่งมาได้ซะงั้น นึกว่าจะตอบมั่วถูกซะอีก! รักษามาตรฐานความปั่นนี้ต่อไปนะ"),
    ("😎 โหดอยู่นะเนี่ย",
     "คะแนนเกินครึ่งแล้วจ้า แต่ยังประมาทไม่ได้นะ เดี๋ยวรอบหน้าโดนข้อสอบตบคืน"),
    ("🥳 ผ่านครึ่งแบบเท่ ๆ",
     "ยินดีด้วยนะ ได้เกินครึ่งแล้ว! พร้อมอวดเพื่อนยังว่าได้เกินครึ่งแล้วนะ"),
    ("😜 เก่งเกินคาดไปนิดนึง",
     "เกินครึ่งเฉยเลยอะ แสดงว่ายังมีสติอยู่บ้างตอนทำข้อสอบ อยู่นะเนี่ย!"),
    ("📐 พื้นฐานแน่นเกิ๊น",
     "จับจุดสูตรและวิธีคิดได้หลายข้อเลยนะเนี่ย ลองจับเวลาทำเพิ่มอีกนิด จะได้เก็บแต้มโหด ๆ"),
    ("🎯 เดาแม่นนะเรา",
     "ดูทรงมีหลักการ! เก็บจุดที่ยังพลาดเล็ก ๆ น้อย ๆ แล้วไปลุ้นท็อปรอบหน้า"),
    ("🔥 มาว่ะ",
     "เริ่มอ่านทางข้อสอบออกแล้ว รอบหน้าขอตึงๆ"),
    ("😏 เอ้า! ทำได้ด้วยนี่หว่า",
     "ตอนแรกนึกว่าจะมีแต่มั่ว ที่ไหนได้เกินครึ่งเฉยเลย แบบนี้ก็ไปต่อได้!!"),
    ("😂 รอดแบบมีทรง",
     "คะแนนเกินครึ่งมาแบบเฉียด ๆ แต่ก็ถือว่ารอดนะ รอบหน้าขอตึงกว่านี้หน่อย"),
    ("😎 วันนี้มือขึ้นนะ",
     "ทำได้ดีเลยนี่นา หลายข้อที่น่าจะพลาดเก็บได้หมด ลองอีกรอบดูว่าจะไปได้ไกลแค่ไหน"),
    ("🔥 เออ แบบนี้ค่อยน่าดูหน่อย",
     "คะแนนมาแล้วจ้า แสดงว่าวันนี้สมองยังทำงานอยู่ ลองเพิ่มความยากอีกหน่อย น่าจะสนุก eiei"),
    ("🤣 เกือบโดนแซวแล้วนะ",
     "แต่สุดท้ายก็เอาตัวรอดมาได้ เกินครึ่งแล้วถือว่าผ่านด่านแรก รอบหน้ามาเอาคะแนนให้เยอะกว่านี้"),
]

LOW_SCORE_POPUPS = [
    ("😭 เศร้าจนน้ำตาซึม...",
     "คะแนนไม่ถึงครึ่งอะ... เห็นแล้วใจบางเลยนะเนี่ย กลับไปทบทวนก่อนค่อยมาแก้มือนะ"),
    ("🥲 อกหักจากคะแนนเต็ม",
     "ไม่ถึงครึ่งไม่เป็นไรนะ แต่... ข้อสอบมันโหดหรือเราลืมสูตรกันแน่? ลองทวนดูอีกทีนะ"),
    ("💔 ปวดใจแทนเลยอะ",
     "คะแนนต่ำกว่าครึ่งไปนิดเดียวเอง... มั้งนะ? ไว้เดี่ยวมาลองใหม่นะ"),
    ("🔍 พลาดตรงไหนต้องตามไปแก้ตรงนั้น",
     "ลองดูว่าข้อที่พลาดเกิดจากตีโจทย์ผิด แทนค่าพลาด หรือคิดเลขผิด แล้วแก้ทีละจุด เดี๋ยวคะแนนพุ่งขึ้นแน่"),
    ("📚 แพ้ทางโจทย์พลิกแพลงนิดหน่อย",
     "บางข้อดูเหมือนยาก แต่จริง ๆ ก็ยากแหละ ลองฝึกโจทย์พื้นฐานเพิ่มอีกนิดจะมองออกง่ายขึ้นเยอะ"),
    ("🌱 จุดเริ่มต้นของการอัปเลเวล",
     "รอบนี้ยังเก็บแต้มได้ไม่ถึงครึ่ง แต่ รู้แล้วว่าบทไหนต้องเน้น! ทบทวนหัวข้อที่คะแนนน้อยก่อนเลยนะ"),
    ("😂 สมองฉันลาก่อน",
     "คะแนนต่ำกว่าครึ่งไปนิดเดียวเอง... ลองดูข้อที่ผิดทีละข้อ เดี๋ยวก็จับทางได้"),
    ("🥹 ยังไม่ถึงเวลาของเรา",
     "รอบนี้คะแนนอาจจะยังไม่เป็นใจ แต่ไม่เป็นไร ลองดูว่าพลาดตรงไหน แล้วกลับมาเอาคืนรอบหน้า"),
    ("😅 ข้อนี้เหมือนจะไม่ค่อยถูกกันนะ",
     "ดูเหมือนโจทย์จะชนะเราไปก่อนหนึ่งรอบ ลองกลับไปทบทวนตรงที่พลาด แล้วค่อยมาแก้มือ"),
    ("🫣 ขออภัยคะแนนนิดนึง",
     "คะแนนรอบนี้อาจจะดูแล้วต้องหลับตา แต่ยังแก้ทันนะ ลองทวนพื้นฐานอีกนิดแล้วกลับมาลุยใหม่"),
    ("🤣 คะแนนหายไปไหนหมดก่อน",
     "เอาใหม่ ๆ รอบนี้ถือว่า รอบซ้อม ดูเฉลยแล้วไล่ทำข้อที่ผิดอีกรอบ ครั้งหน้าค่อยเอาใหม่"),
]


# @st.dialog("ผลการทำแบบทดสอบ")
# def _show_score_dialog(title: str, badge_label: str, name: str, message: str, accent_color: str, state_key: str):
#     st.markdown(
#         f"""
#         <div style="
#             border-left: 5px solid {accent_color};
#             padding-left: 14px;
#             margin-bottom: 12px;
#         ">
#             <div style="font-size: 0.85rem; font-weight: 700; color: {accent_color}; margin-bottom: 4px;">
#                 {badge_label}
#             </div>
#             <div style="font-size: 1.25rem; font-weight: 700; color: #0f172a; margin-bottom: 6px;">
#                 {title}
#             </div>
#             <div style="font-size: 0.95rem; font-weight: 600; color: #334155;">
#                 น้อง {name}
#             </div>
#         </div>
#         <p style="color: #334155; font-size: 0.98rem; line-height: 1.6; margin: 0 0 12px 0;">
#             {message}
#         </p>
#         """,
#         unsafe_allow_html=True,
#     )

#     if st.button("รับทราบ / ปิดหน้าต่างนี้", key="close_funny_score_popup", use_container_width=True):
#         st.session_state[state_key] = True
#         st.rerun()


# def render_score_popup(name: str, percentage: float, state_key: str = "score_popup_dismissed"):
#     if st.session_state.get(state_key, False):
#         return

#     popup_key = f"score_popup_choice_{name}_{round(percentage, 2)}"
#     if popup_key not in st.session_state:
#         pool = HIGH_SCORE_POPUPS if percentage >= 50 else LOW_SCORE_POPUPS
#         st.session_state[popup_key] = random.choice(pool)

#     title, message = st.session_state[popup_key]
#     is_high = percentage >= 50
#     accent_color = "#2563eb" if is_high else "#dc2626"
#     badge_label = "🎉 ดีใจแบบสุด" if is_high else "😭 โหมดเศร้าจัดเต็ม"

#     _show_score_dialog(title, badge_label, name,
#                        message, accent_color, state_key)
@st.dialog("ผลการทำแบบทดสอบ")
def _show_score_dialog(title: str, badge_label: str, name: str, message: str, accent_color: str, state_key: str):
    st.markdown(
        f"""
        <div style="
            border-left: 5px solid {accent_color};
            padding-left: 14px;
            margin-bottom: 12px;
        ">
            <div style="font-size: 0.85rem; font-weight: 700; color: {accent_color}; margin-bottom: 4px;">
                {badge_label}
            </div>
            <div style="font-size: 1.25rem; font-weight: 700; color: #0f172a; margin-bottom: 6px;">
                {title}
            </div>
            <div style="font-size: 0.95rem; font-weight: 600; color: #334155;">
                น้อง {name}
            </div>
        </div>
        <p style="color: #334155; font-size: 0.98rem; line-height: 1.6; margin: 0 0 12px 0;">
            {message}
        </p>
        """,
        unsafe_allow_html=True,
    )

    if st.button("รับทราบ / ปิดหน้าต่างนี้", key="close_funny_score_popup", use_container_width=True):
        st.session_state[state_key] = True
        st.rerun()


def render_score_popup(name: str, percentage: float, state_key: str = "score_popup_dismissed"):
    if st.session_state.get(state_key, False):
        return

    popup_key = f"score_popup_choice_{name}_{round(percentage, 2)}"
    if popup_key not in st.session_state:
        if percentage > 80:
            pool = TOP_SCORE_POPUPS
        elif percentage >= 50:
            pool = HIGH_SCORE_POPUPS
        else:
            pool = LOW_SCORE_POPUPS
        st.session_state[popup_key] = random.choice(pool)

    title, message = st.session_state[popup_key]

    if percentage > 90:
        accent_color = "#059669"
        badge_label = "👑 โหมดตัวท็อปขั้นสุด"
    elif percentage >= 50:
        accent_color = "#2563eb"
        badge_label = "🎉 ดีใจแบบสุด"
    else:
        accent_color = "#dc2626"
        badge_label = "😭 โหมดเศร้าจัดเต็ม"

    _show_score_dialog(title, badge_label, name,
                       message, accent_color, state_key)

import hashlib
import os
from pathlib import Path
import random
import streamlit as st
from utils.question_loader import load_questions

BASE_DIR = Path(__file__).resolve().parent.parent


class ExamUnderDevelopmentError(Exception):
    """Raised when the requested exam set or test file is not ready yet."""

    def __init__(self, level: str, test_type: str, exam_set, path: Path):
        self.level = level
        self.test_type = test_type
        self.exam_set = exam_set
        self.path = path
        super().__init__(f"Exam under development: {path}")


class ExamService:
    TYPE_MAP = {
        "Pre-test": "pretest",
        "Post-test": "posttest",
        "prelearn": "prelearn",
    }

    @staticmethod
    def get_path(level: str, test_type: str, exam_set) -> Path:
        prefix = ExamService.TYPE_MAP.get(test_type)
        if not prefix:
            raise ValueError(f"Unsupported test_type: {test_type!r}")
        return BASE_DIR / "questions" / level / f"{level}_{prefix}_{exam_set}.json"

    @staticmethod
    def render_under_development(level: str, test_type: str, exam_set):
        st.markdown(
            f"""
            <div style="
                background: linear-gradient(135deg, #f8fafc 0%, #eff6ff 100%);
                border: 1px solid #bfdbfe;
                border-left: 6px solid #2563eb;
                border-radius: 14px;
                padding: 24px 28px;
                margin: 16px 0;
                box-shadow: 0 4px 14px rgba(15, 23, 42, 0.05);
            ">
                <div style="
                    display: inline-block;
                    background: #dbeafe;
                    color: #1d4ed8;
                    font-weight: 700;
                    font-size: 0.85rem;
                    padding: 4px 12px;
                    border-radius: 999px;
                    margin-bottom: 10px;
                ">
                    🚧 UNDER DEVELOPMENT • กำลังพัฒนาชุดข้อสอบ
                </div>
                <h3 style="margin: 0 0 8px 0; color: #0f172a;">
                    ชุดข้อสอบนี้กำลังอยู่ในระหว่างการจัดทำ
                </h3>
                <p style="margin: 0 0 14px 0; color: #475569; line-height: 1.6;">
                    ทีมงานกำลังเตรียมและตรวจสอบความถูกต้องของข้อสอบสำหรับ
                    <strong>ระดับ {level.upper()}</strong> •
                    <strong>{test_type}</strong> •
                    <strong>ชุดที่ {exam_set}</strong>
                    กรุณาเลือกชุดข้อสอบอื่นหรือกลับมาลองใหม่อีกครั้งภายหลัง
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    @staticmethod
    def load(level: str, test_type: str, exam_set, student_name: str):
        requested_path = ExamService.get_path(level, test_type, exam_set)
        fallback_path = ExamService.get_path(level, test_type, 1)

        if requested_path.exists():
            resolved_path = requested_path
        elif fallback_path.exists():
            resolved_path = fallback_path
        else:
            raise ExamUnderDevelopmentError(
                level, test_type, exam_set, requested_path)

        questions = list(load_questions(str(resolved_path)))
        if not questions:
            raise ExamUnderDevelopmentError(
                level, test_type, exam_set, resolved_path)

        seed = int(hashlib.sha256(
            str(student_name).encode("utf-8")).hexdigest(), 16)
        random.Random(seed).shuffle(questions)

        return questions, str(resolved_path)

    @staticmethod
    def score(user_answers):
        score = 0
        detail = []

        for q, ans in user_answers:
            correct = str(q["answer"]).strip()
            user = str(ans).strip() if ans else ""

            is_correct = user == correct
            if is_correct:
                score += 1

            detail.append({
                "no": q["no"],
                "user_answer": user,
                "correct_answer": correct,
                "topic": q.get("topic", "N/A"),
                "result": "ถูก" if is_correct else "ผิด",
            })

        return score, detail

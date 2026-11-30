import hashlib
import os
from pathlib import Path
import random

from utils.question_loader import load_questions

BASE_DIR = Path(__file__).resolve().parent.parent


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
    def load(level: str, test_type: str, exam_set, student_name: str):
        requested_path = ExamService.get_path(level, test_type, exam_set)
        fallback_path = ExamService.get_path(level, test_type, 1)

        if requested_path.exists():
            resolved_path = requested_path
        elif fallback_path.exists():
            resolved_path = fallback_path
        else:
            raise FileNotFoundError(
                f"Neither exam file exists: {requested_path} or {fallback_path}"
            )
        questions = list(load_questions(str(resolved_path)))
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

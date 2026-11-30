from collections import defaultdict
from contextlib import contextmanager
from datetime import datetime, timedelta
from email import encoders
from reportlab.lib.utils import ImageReader
from email.mime.base import MIMEBase
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import json
import os
import random
import re
import smtplib
import tempfile
from zoneinfo import ZoneInfo

from dotenv import load_dotenv
import matplotlib.font_manager as fm
import matplotlib.pyplot as plt
import numpy as np
from reportlab.lib import colors
from reportlab.lib.colors import Color
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import BaseDocTemplate, Frame, Image, PageTemplate, Paragraph, Spacer, Table, TableStyle
import streamlit as st

BANGKOK_TZ = ZoneInfo("Asia/Bangkok")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV_PATH = os.path.join(BASE_DIR, "secret", ".env")
LOGO_PATH = os.path.join(BASE_DIR, "assets", "logo.png")
SUBMIT_LOG_FILE = os.path.join(BASE_DIR, "submit_log.json")
SUBMIT_LOCK_FILE = f"{SUBMIT_LOG_FILE}.lock"

load_dotenv(ENV_PATH)

_FONTS_REGISTERED = False


def ensure_pdf_fonts_registered():
    global _FONTS_REGISTERED
    if _FONTS_REGISTERED:
        return

    font_files = {
        "ThaiFont": os.path.join(BASE_DIR, "fonts", "NotoSansThai_Condensed-Medium.ttf"),
        "ThaiRegular": os.path.join(BASE_DIR, "fonts", "NotoSansThai_Condensed-Regular.ttf"),
        "ThaiThin": os.path.join(BASE_DIR, "fonts", "NotoSansThai_Condensed-Thin.ttf"),
        "THSarabunNew": os.path.join(BASE_DIR, "fonts", "THSarabunNew.ttf"),
    }
    for name, path in font_files.items():
        if os.path.exists(path) and name not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(TTFont(name, path))

    _FONTS_REGISTERED = True


def safe_percent(correct: int, total: int) -> int:
    if total <= 0:
        return 0
    return round((correct / total) * 100)


class RandomSuggestion:
    GOOD_SUGGESTIONS = [
        "ทำได้ดี ควรรักษาระดับและลองทำโจทย์ที่ยากขึ้น",
        "มีความเข้าใจดี ลองฝึกโจทย์ประยุกต์เพิ่มเติม",
        "พื้นฐานแข็งแรง ควรลองโจทย์ที่ท้าทายขึ้น",
        "ทำได้ดีมาก ควรฝึกโจทย์หลากหลายรูปแบบ",
        "มีความเข้าใจดี ลองทำข้อสอบแข่งขันหรือโจทย์ยากขึ้น",
    ]

    MID_SUGGESTIONS = [
        "ควรฝึกทำโจทย์เพิ่มเติมเพื่อเพิ่มความแม่นยำ",
        "ควรทบทวนแนวคิดหลักและฝึกโจทย์ประยุกต์",
        "ยังสามารถพัฒนาได้ ลองฝึกโจทย์หลากหลายรูปแบบ",
        "ควรฝึกทำแบบฝึกหัดเพิ่มเติมเพื่อให้เข้าใจมากขึ้น",
        "ลองทบทวนบทเรียนและทำโจทย์เพิ่มเพื่อเพิ่มความมั่นใจ",
    ]

    LOW_SUGGESTIONS = [
        "ควรทบทวนพื้นฐานของหัวข้อนี้ก่อน",
        "ควรกลับไปฝึกโจทย์พื้นฐานเพิ่มเติม",
        "แนะนำให้ทบทวนแนวคิดหลักของบทเรียน",
        "ควรเริ่มจากแบบฝึกหัดระดับง่ายก่อน",
        "ควรฝึกทำโจทย์พื้นฐานเพื่อสร้างความเข้าใจ",
    ]

    @classmethod
    def generate_suggestion(cls, topic_stats: dict) -> list[str]:
        suggestions = []
        for topic, data in topic_stats.items():
            pct = data.get("percent", 0)
            if pct >= 80:
                pool = cls.GOOD_SUGGESTIONS
            elif pct >= 50:
                pool = cls.MID_SUGGESTIONS
            else:
                pool = cls.LOW_SUGGESTIONS

            suggestions.append(f"หัวข้อ {topic} {random.choice(pool)}")
        return suggestions


def add_watermark(canvas_obj, doc):
    canvas_obj.saveState()
    width, height = A4
    canvas_obj.setFillColor(Color(0.9, 0.9, 0.9))
    canvas_obj.setFont("Helvetica-Bold", 10)

    xs = [width * 0.02, width * 0.5, width * 0.98]
    ys = [height * 0.15, height * 0.5]

    for x in xs:
        for y in ys:
            canvas_obj.saveState()
            canvas_obj.translate(x, y)
            canvas_obj.rotate(30)
            canvas_obj.drawCentredString(0, 0, "ZeeUTUTOR")
            canvas_obj.restoreState()

    canvas_obj.setFont("Helvetica-Bold", 18)
    canvas_obj.drawCentredString(width / 2, 50, "ZeeUTUTOR")
    canvas_obj.setFont("Helvetica", 12)
    canvas_obj.drawCentredString(width / 2, 35, "Math Diagnostic Report")
    canvas_obj.restoreState()

    if doc.page == 1 and os.path.exists(LOGO_PATH):
        logo_size = 4.4 * cm
        canvas_obj.drawImage(
            LOGO_PATH,
            x=1.0 * cm,
            y=A4[1] - logo_size - 0.8 * cm,
            width=logo_size,
            height=logo_size,
            preserveAspectRatio=True,
            mask="auto",
        )


def create_topic_chart(topic_stats: dict, output_path: str) -> str:
    font_path = os.path.join(
        BASE_DIR, "fonts", "NotoSansThai_Condensed-Black.ttf")
    font_prop = fm.FontProperties(
        fname=font_path) if os.path.exists(font_path) else None

    topics = list(topic_stats.keys())
    percents = [
        safe_percent(topic_stats[t]["correct"], topic_stats[t]["total"])
        for t in topics
    ]

    if len(topics) >= 3:
        angles = np.linspace(0, 2 * np.pi, len(topics),
                             endpoint=False).tolist()
        closed_percents = percents + percents[:1]
        closed_angles = angles + angles[:1]

        fig, ax = plt.subplots(subplot_kw=dict(polar=True))
        ax.plot(closed_angles, closed_percents, linewidth=2)
        ax.fill(closed_angles, closed_percents, alpha=0.25)
        ax.set_ylim(0, 100)
        ax.set_xticks(angles)
        ax.set_xticklabels(topics, fontproperties=font_prop)
    else:
        fig, ax = plt.subplots(figsize=(6, 3.5))
        y_pos = np.arange(len(topics))
        ax.barh(y_pos, percents)
        ax.set_xlim(0, 100)
        ax.set_yticks(y_pos)
        ax.set_yticklabels(topics, fontproperties=font_prop)
        ax.set_xlabel("Percent (%)")

    plt.savefig(output_path, bbox_inches="tight")
    plt.close(fig)
    return output_path


def summarize_by_topic(result_detail: list[dict]) -> dict:
    topic_stats = defaultdict(lambda: {"correct": 0, "total": 0, "percent": 0})

    for item in result_detail:
        topic = item["topic"]
        topic_stats[topic]["total"] += 1
        if item.get("result") == "ถูก":
            topic_stats[topic]["correct"] += 1

    for topic, stat in topic_stats.items():
        stat["percent"] = safe_percent(stat["correct"], stat["total"])

    return dict(topic_stats)


def generate_exam_pdf(
    student_name: str,
    level: str,
    test_type: str,
    score: int,
    total: int,
    result_detail: list[dict],
    output_dir: str = ".",
) -> str:
    ensure_pdf_fonts_registered()

    safe_test_type = test_type.replace("_", "-")
    file_path = os.path.join(
        output_dir, f"Exam-Result-{str(hash(student_name))[:5]}-{safe_test_type}.pdf")

    label_style = ParagraphStyle("Label", fontName="ThaiRegular", fontSize=12)
    value_style = ParagraphStyle("Value", fontName="ThaiThin", fontSize=12)
    title_style = ParagraphStyle(
        "Title", fontName="ThaiFont", fontSize=24, alignment=1)
    sub_title_style = ParagraphStyle(
        "SubTitle", fontName="ThaiFont", fontSize=18, alignment=1)

    overall_pct = safe_percent(score, total)
    data_info = [
        [Paragraph("ชื่อผู้สอบ", label_style),
         Paragraph(student_name, value_style)],
        [Paragraph("ระดับ", label_style), Paragraph(
            level.upper(), value_style)],
        [Paragraph("ประเภทการสอบ", label_style),
         Paragraph(test_type, value_style)],
        [Paragraph("คะแนน", label_style), Paragraph(
            f"{score} / {total}", value_style)],
        [Paragraph("เปอร์เซ็นต์", label_style), Paragraph(
            f"{overall_pct}%", value_style)],
    ]
    info_table = Table(data_info, colWidths=[100, 300])

    topic_stats = summarize_by_topic(result_detail)
    table_rows = [["หัวข้อ", "ทำถูก", "จำนวนข้อ", "เปอร์เซ็นต์"]]
    for topic, stat in topic_stats.items():
        table_rows.append([
            topic,
            stat["correct"],
            stat["total"],
            f"{stat['percent']}%",
        ])

    topic_table = Table(table_rows, colWidths=[5 * cm, 3 * cm, 3 * cm, 3 * cm])
    topic_table.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), "ThaiFont"),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F4E79")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 1, colors.grey),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("BACKGROUND", (0, 1), (-1, -1), colors.whitesmoke),
    ]))

    chart_file = os.path.join(output_dir, "topic_chart.png")
    create_topic_chart(topic_stats, chart_file)
    chart_img = Image(chart_file, width=360, height=225)

    suggestions = RandomSuggestion.generate_suggestion(topic_stats)
    suggest_paragraphs = [Paragraph(f"• {s}", value_style)
                          for s in suggestions]

    space = Spacer(1, 20)
    elements = [
        space,
        Paragraph("รายงานผลการสอบ", title_style),
        space,
        space,
        info_table,
        space,
        topic_table,
        space,
        Paragraph("วิเคราะห์คะแนนแต่ละหัวข้อ", sub_title_style),
        space,
        space,
        chart_img,
        space,
        Paragraph("คำแนะนำ", sub_title_style),
        space,
        *suggest_paragraphs,
    ]

    frame = Frame(40, 40, A4[0] - 80, A4[1] - 80, id="normal")
    pdf = BaseDocTemplate(file_path, pagesize=A4)
    template = PageTemplate(id="test", frames=frame, onPage=add_watermark)
    pdf.addPageTemplates([template])
    pdf.build(elements)

    return file_path


def generate_question_pdf(question_path: str, student_name: str, output_dir: str = ".") -> str:
    ensure_pdf_fonts_registered()

    resolved_path = question_path if os.path.isabs(
        question_path) else os.path.join(BASE_DIR, question_path)
    with open(resolved_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    pdf_file = os.path.join(
        output_dir, f"Questions_Answer_{str(hash(student_name))[:5]}.pdf")
    c = canvas.Canvas(pdf_file, pagesize=A4)
    width, height = A4

    left_margin = 50
    right_margin = 50
    top_margin = 50
    bottom_margin = 50
    max_width = width - left_margin - right_margin
    y = height - top_margin

    superscript_map = str.maketrans({
        "⁰": "0", "¹": "1", "²": "2", "³": "3", "⁴": "4",
        "⁵": "5", "⁶": "6", "⁷": "7", "⁸": "8", "⁹": "9",
        "⁺": "+", "⁻": "-", "⁽": "(", "⁾": ")",
    })

    replace_map = {
        "π": "pi",
        "×": " × ",
        "÷": " ÷ ",
        "−": "-",
        "□": "A",
        "≠": "!=",
        "≤": "<=",
        "≥": ">=",
        "√": "√",
        "∛": " รากที่สามของ ",
        "∜": " รากที่สี่ของ ",
        "⁵√": " รากที่ห้าของ ",
        "⁶√": " รากที่หกของ ",
        "⁷√": " รากที่เจ็ดของ ",
        "⁸√": " รากที่แปดของ ",
        "⁹√": " รากที่เก้าของ ",
        "±": " +/- ",
        "∓": " -/+ ",
        "•": " * ",
        "·": " * ",
        "≈": " ≈ ",
        "≡": " ≡ ",
        "∝": " แปรผันตรงกับ ",
        "∈": " เป็นสมาชิกของ ",
        "∉": " ไม่เป็นสมาชิกของ ",
        "⊂": " เป็นสับเซตของ ",
        "⊄": " ไม่เป็นสับเซตของ ",
        "∪": " ยูเนียน ",
        "∩": " อินเตอร์เซกชัน ",
        "∅": "เซตว่าง",
        "∀": " สำหรับทุกตัว ",
        "∃": " มีบางตัว ",
        "∴": " ดังนั้น ",
        "∵": " เพราะว่า ",
        "∞": "อินฟินิตี้",
        "∑": "ผลรวม",
        "∏": "ผลคูณ",
        "∂": "ดิฟเฟอเรนเชียลย่อย",
        "∆": "เดลตา",
        "α": "alpha",
        "β": "beta",
        "γ": "gamma",
        "θ": "theta",
        "λ": "lambda",
        "μ": "mu",
        "σ": "sigma",
        "ω": "omega",
        "Δ": "Delta",
        "°": " องศา ",
        "∠": " มุม ",
        "⊥": " ตั้งฉากกับ ",
        "∥": " ขนานกับ ",
        "…": "...",
    }

    power_pattern = re.compile(r"\\?\^(-?\d+|\(\-?\d+\))")
    unicode_sup_pattern = re.compile(r"[⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁽⁾]+")

    def normalize_text(text: str) -> str:
        if not text:
            return ""
        text = unicode_sup_pattern.sub(
            lambda m: f"<sup>{m.group(0).translate(superscript_map)}</sup>",
            text,
        )
        for k, v in replace_map.items():
            text = text.replace(k, v)
        text = power_pattern.sub(
            lambda m: f"<sup>{m.group(1).replace('(', '').replace(')', '')}</sup>",
            text,
        )
        return re.sub(r"\s+", " ", text).strip()

    def check_page_space(required_height: float):
        nonlocal y
        if y - required_height < bottom_margin:
            c.showPage()
            y = height - top_margin

    def draw_multiline_text(text: str, font_size: int = 16):
        nonlocal y
        style = ParagraphStyle(
            name="ThaiParagraphStyle",
            fontName="THSarabunNew",
            fontSize=font_size,
            leading=22,
            textColor="black",
        )
        p = Paragraph(str(text), style)
        _, p_height = p.wrap(max_width, y)
        check_page_space(p_height)
        y -= p_height
        p.drawOn(c, left_margin, y)
        y -= 15

    def draw_solution_lines(num_lines: int = 9):
        nonlocal y
        for _ in range(num_lines):
            check_page_space(20)
            c.line(left_margin, y, width - right_margin, y)
            y -= 20

    def estimate_text_height(text: str, chars_per_line: int = 90) -> int:
        # Rough estimation for page-break pre-check
        plain = re.sub(r"<[^>]+>", "", str(text))
        lines = max(1, len(plain) // chars_per_line + 1)
        return lines * 20

    for item in data:
        no = item["no"]
        question = normalize_text(item.get("question", ""))
        answer = normalize_text(item.get("answer", ""))

        raw_choices = item.get("choices", "")
        if isinstance(raw_choices, list):
            choices_raw_str = " , ".join(str(ch) for ch in raw_choices)
        else:
            choices_raw_str = str(raw_choices)
        choices = normalize_text(choices_raw_str)

        q_text = f"{no}. {question}"
        c_text = f"ตัวเลือก: {choices}"
        a_text = f"คำตอบ: {answer}"

        img = None
        img_w = img_h = 0.0
        if item.get("image"):
            img_path = os.path.join(BASE_DIR,  item["image"])
            if os.path.exists(img_path):
                try:
                    reader = ImageReader(img_path)
                    orig_w, orig_h = reader.getSize()
                    scale = min(max_width / orig_w, 0.4)
                    img = reader
                    img_w = orig_w * scale
                    img_h = orig_h * scale
                except Exception:
                    img = None

        solution_height = 9 * 20 + 20
        total_needed = (
            estimate_text_height(q_text)
            + estimate_text_height(c_text)
            + estimate_text_height(a_text)
            + (img_h + 10 if img else 0)
            + solution_height
            + 40
        )

        if y - total_needed < bottom_margin:
            c.showPage()
            y = height - top_margin

        draw_multiline_text(q_text)
        y -= 5

        if img is not None:
            check_page_space(img_h + 10)
            c.drawImage(img, left_margin, y - img_h, width=img_w, height=img_h)
            y -= img_h + 10

        draw_multiline_text(c_text, font_size=14)
        draw_multiline_text("วิธีทำ:", font_size=16)
        draw_solution_lines(9)
        draw_multiline_text(a_text, font_size=16)
        y -= 20

    c.save()
    return pdf_file


def get_secret(key: str, default=None):
    try:
        if key in st.secrets:
            return st.secrets[key]
    except Exception:
        pass
    return os.getenv(key, default)


class EmailServiceUtil:
    SMTP_SERVER = "smtp.gmail.com"
    SMTP_TLS_PORT = 587
    SMTP_SSL_PORT = 465

    @classmethod
    def _get_credentials(cls):
        return (
            get_secret("EMAIL_USER"),
            get_secret("EMAIL_PASS"),
            get_secret("EMAIL_RECEIVER"),
        )

    @staticmethod
    def _normalize_receivers(receivers):
        if isinstance(receivers, list):
            return receivers
        return [receivers] if receivers else []

    @staticmethod
    def _attach_file(msg: MIMEMultipart, file_path: str):
        if not file_path or not os.path.exists(file_path):
            return

        with open(file_path, "rb") as f:
            part = MIMEBase("application", "pdf")
            part.set_payload(f.read())

        encoders.encode_base64(part)
        part.add_header(
            "Content-Disposition",
            f'attachment; filename="{os.path.basename(file_path)}"',
        )
        msg.attach(part)

    @classmethod
    def _send_smtp(cls, sender, password, receivers, msg, use_ssl=False) -> bool:
        if not sender or not password or not receivers:
            st.error(
                "❌ Missing email configuration (EMAIL_USER, EMAIL_PASS, EMAIL_RECEIVER).")
            return False

        try:
            if use_ssl:
                with smtplib.SMTP_SSL(cls.SMTP_SERVER, cls.SMTP_SSL_PORT, timeout=10) as server:
                    server.login(sender, password)
                    server.send_message(msg)
            else:
                with smtplib.SMTP(cls.SMTP_SERVER, cls.SMTP_TLS_PORT, timeout=10) as server:
                    server.starttls()
                    server.login(sender, password)
                    server.send_message(msg)
            return True

        except smtplib.SMTPAuthenticationError:
            st.error("❌ Email login failed. ตรวจสอบ App Password")
        except smtplib.SMTPException as e:
            st.error(f"❌ SMTP Error: {e}")
        except Exception as e:
            st.error(f"❌ Unexpected Error: {e}")

        return False

    @classmethod
    def send_exam_result_email(
        cls,
        question_path: str,
        student_name: str,
        level: str,
        test_type: str,
        score: int,
        total: int,
        result_detail: list[dict],
    ) -> bool:
        sender, password, receivers = cls._get_credentials()
        receivers = cls._normalize_receivers(receivers)
        date_str = datetime.now(BANGKOK_TZ).strftime("%Y-%m-%d")
        pct = safe_percent(score, total)

        subject = f"ผลสอบ {student_name} ระดับ {level.upper()} ({test_type}) - {date_str}"
        body = (
            f"\nรายงานผลการสอบ\n\n"
            f"ชื่อผู้สอบ: {student_name}\n"
            f"ระดับ: {level.upper()}\n"
            f"ประเภทการสอบ: {test_type}\n"
            f"คะแนน: {score} / {total}\n"
            f"เปอร์เซ็นต์: {pct}%\n\n"
            f"ไฟล์รายละเอียดผลสอบแนบมาใน PDF\n"
        )

        msg = MIMEMultipart()
        msg["From"] = sender or ""
        msg["To"] = ", ".join(receivers)
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain", "utf-8"))

        with tempfile.TemporaryDirectory() as tmp_dir:
            result_pdf = generate_exam_pdf(
                student_name, level, test_type, score, total, result_detail, output_dir=tmp_dir
            )
            question_pdf = generate_question_pdf(
                question_path, student_name, output_dir=tmp_dir)

            cls._attach_file(msg, result_pdf)
            cls._attach_file(msg, question_pdf)

            return cls._send_smtp(sender, password, receivers, msg)

    @classmethod
    def send_email(cls, name: str, grade: str, phone: str) -> bool:
        sender, password, receivers = cls._get_credentials()
        receivers = cls._normalize_receivers(receivers)

        subject = "มีผู้สมัครเรียนใหม่ - ZeeU TUTOR"
        body = f"""
========================================
📌 แจ้งเตือนผู้สมัครเรียนใหม่
========================================

👤 ชื่อ-นามสกุล : {name}
🎓 ระดับชั้น     : {grade}
📞 เบอร์โทรศัพท์ : {phone}

----------------------------------------
กรุณาติดต่อกลับโดยเร็วที่สุด
========================================
"""
        msg = MIMEText(body, "plain", "utf-8")
        msg["Subject"] = subject
        msg["From"] = sender or ""
        msg["To"] = ", ".join(receivers)

        return cls._send_smtp(sender, password, receivers, msg, use_ssl=True)


class Validator:
    @staticmethod
    def is_valid_phone(phone: str) -> bool:
        if not phone:
            return False
        digits_only = "".join(c for c in phone if c.isdigit())
        return len(digits_only) in (9, 10)


def clean_student_name(name: str) -> str:
    if not name:
        return ""
    cleaned = name.strip()
    cleaned = re.sub(r"\s+", " ", cleaned)
    cleaned = re.sub(r"[^a-zA-Zก-๙\s]", "", cleaned)
    return cleaned.lower()


@contextmanager
def _file_lock(lock_path: str):
    os.makedirs(os.path.dirname(lock_path), exist_ok=True)
    fd = os.open(lock_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    try:
        yield
    finally:
        os.close(fd)
        if os.path.exists(lock_path):
            os.remove(lock_path)


class LogSubmission:
    @staticmethod
    def _make_key(student_name: str, level: str, test_type: str) -> str:
        return f"{student_name}_{level}_{test_type}"

    @staticmethod
    def _load_log() -> dict:
        if not os.path.exists(SUBMIT_LOG_FILE):
            return {}
        with open(SUBMIT_LOG_FILE, "r", encoding="utf-8") as f:
            return json.load(f)

    @classmethod
    def can_submit(cls, student_name: str, level: str, test_type: str) -> bool:
        key = cls._make_key(student_name, level, test_type)
        data = cls._load_log()
        if key not in data:
            return True

        last_submit_time = datetime.fromisoformat(data[key])
        now = datetime.now(BANGKOK_TZ)
        if last_submit_time.tzinfo is None:
            last_submit_time = last_submit_time.replace(tzinfo=BANGKOK_TZ)

        return (now - last_submit_time) >= timedelta(hours=1)

    @classmethod
    def save_submit_time(cls, student_name: str, level: str, test_type: str):
        key = cls._make_key(student_name, level, test_type)
        now_iso = datetime.now(BANGKOK_TZ).isoformat()

        with _file_lock(SUBMIT_LOCK_FILE):
            data = cls._load_log()
            data[key] = now_iso
            tmp_log = f"{SUBMIT_LOG_FILE}.tmp"
            with open(tmp_log, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            os.replace(tmp_log, SUBMIT_LOG_FILE)


class PasswordGenerator:
    @staticmethod
    def _bangkok_ymd() -> tuple[int, int, int]:
        today = datetime.now(BANGKOK_TZ)
        return today.year % 100, today.month, today.day

    @classmethod
    def generate_exam_password(cls) -> str:
        yy, mm, dd = cls._bangkok_ymd()
        total = yy + mm + dd
        return str(total).zfill(4)[::-1] + str(dd).zfill(2)

    @classmethod
    def generate_pretest_password(cls) -> str:
        yy, mm, dd = cls._bangkok_ymd()
        return f"{str(dd).zfill(2)}{str(mm).zfill(2)}{str(yy).zfill(2)}"

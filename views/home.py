import streamlit as st
from pathlib import Path
import os
from streamlit_autorefresh import st_autorefresh
from utils.image_utils import get_base64

BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR.parent / "assets"

TEACHERS = [
    {
        "file": "teacher1.jpg",
        "name": "Kru Nok",
        "education": "B.Sc. in Mathematics",
        "experience": "20 years",
        "specialty": "Mathematics",
    },
    {
        "file": "teacher2.jpg",
        "name": "P'Cos",
        "education": "B.Sc. (First-Class Honors), Chulalongkorn University",
        "experience": "4 years",
        "specialty": "Math Olympiad, TPAT1, O-NET",
    },
    {
        "file": "teacher3.jpg",
        "name": "P'Kim",
        "education": "B.Ed. (First-Class Honors), Chulalongkorn University",
        "experience": "2 years",
        "specialty": "Strong Foundations, Clear Explanations",
    },
]


def _inject_theme_css():
    st.markdown(
        """
        <style>
        .home-hero {
            background: linear-gradient(135deg, #f8fafc 0%, #eff6ff 100%);
            border: 1px solid #bfdbfe;
            border-left: 6px solid #2563eb;
            border-radius: 14px;
            padding: 22px 26px;
            margin-bottom: 24px;
            box-shadow: 0 4px 14px rgba(15, 23, 42, 0.05);
        }
        .home-hero-badge {
            display: inline-block;
            background: #dbeafe;
            color: #1d4ed8;
            font-weight: 700;
            font-size: 0.8rem;
            padding: 3px 10px;
            border-radius: 999px;
            margin-bottom: 8px;
        }
        .home-hero-title {
            margin: 0 0 4px 0;
            color: #0f172a;
            font-size: 1.75rem;
            font-weight: 800;
            letter-spacing: -0.02em;
        }
        .home-hero-sub {
            margin: 0;
            color: #475569;
            font-size: 0.98rem;
        }
        .home-section-header {
            margin: 24px 0 14px 0;
            padding-bottom: 8px;
            border-bottom: 1px solid #e2e8f0;
            color: #0f172a;
            font-size: 1.15rem;
            font-weight: 700;
        }
        .home-section-sub {
            color: #64748b;
            font-size: 0.85rem;
            font-weight: 400;
            margin-left: 8px;
        }
        .course-frame {
            background: #ffffff;
            border: 1px solid #bfdbfe;
            border-radius: 14px;
            padding: 12px;
            margin-bottom: 24px;
            box-shadow: 0 4px 14px rgba(15, 23, 42, 0.05);
        }
        .course-frame img {
            width: 100%;
            height: auto;
            border-radius: 10px;
            display: block;
        }
        .teacher-card {
            background: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 14px;
            padding: 16px;
            box-shadow: 0 4px 14px rgba(15, 23, 42, 0.04);
            transition: all 0.18s ease;
            height: 100%;
        }
        .teacher-card:hover {
            border-color: #2563eb;
            box-shadow: 0 8px 20px rgba(37, 99, 235, 0.08);
            transform: translateY(-2px);
        }
        .teacher-img {
            width: 100%;
            aspect-ratio: 4 / 3;
            object-fit: cover;
            border-radius: 10px;
            margin-bottom: 12px;
            display: block;
        }
        .teacher-name {
            font-size: 1.05rem;
            font-weight: 700;
            color: #0f172a;
            margin-bottom: 8px;
        }
        .teacher-meta {
            font-size: 0.88rem;
            color: #475569;
            line-height: 1.55;
        }
        .teacher-meta span.label {
            color: #1d4ed8;
            font-weight: 600;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_home():
    _inject_theme_css()

    st.markdown(
        """
        <div class="home-hero">
            <div class="home-hero-badge">ZEEU TUTOR</div>
            <div class="home-hero-title">ZeeU Tutor</div>
            <p class="home-hero-sub">
                ติวเตรียมสอบและเสริมพื้นฐานวิชาหลัก สำหรับนักเรียนชั้น ป.6 – ม.6
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    render_courses()


def render_courses():
    st.markdown(
        """
        <div class="home-section-header">
            Courses
        </div>
        """,
        unsafe_allow_html=True,
    )

    course_images = sorted(
        f for f in os.listdir(ASSETS_DIR)
        if f.startswith("course_") and f.endswith(".png")
    )

    if not course_images:
        st.info("No course banners found in assets.")
        return

    count = st_autorefresh(interval=5000, key="course_slider")
    image_path = ASSETS_DIR / course_images[count % len(course_images)]
    img_base64 = get_base64(image_path)

    st.markdown(
        f"""
        <div class="course-frame">
            <img src="data:image/png;base64,{img_base64}" alt="Course banner">
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_teachers():
    _inject_theme_css()

    st.markdown(
        """
        <div class="home-section-header">
            Instructors
            <span class="home-section-sub">• Experienced subject specialists</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    cols = st.columns(len(TEACHERS))

    for col, teacher in zip(cols, TEACHERS):
        with col:
            img_b64 = get_base64(ASSETS_DIR / teacher["file"])
            st.markdown(
                f"""
                <div class="teacher-card">
                    <img src="data:image/jpeg;base64,{img_b64}" class="teacher-img" alt="{teacher['name']}">
                    <div class="teacher-name">{teacher["name"]}</div>
                    <div class="teacher-meta">
                        <div><span class="label">Education:</span> {teacher["education"]}</div>
                        <div><span class="label">Experience:</span> {teacher["experience"]}</div>
                        <div><span class="label">Focus:</span> {teacher["specialty"]}</div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

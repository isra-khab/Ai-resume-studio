# app.py — AI Resume Studio
# Professional Royal Blue & White UI

import streamlit as st
import os
import time
from dotenv import load_dotenv

load_dotenv()

# ── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Resume Studio",
    page_icon="👑",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Load CSS ──────────────────────────────────────────────────────────────────
def load_css():
    css_path = os.path.join(os.path.dirname(__file__), "assets", "styles.css")
    if os.path.exists(css_path):
        with open(css_path, encoding="utf-8") as f:       # ✅ utf-8 added
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    else:
        st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@600;700&family=DM+Sans:wght@400;500;600&display=swap');
        .stApp { background: #F7F8FC !important; font-family: 'DM Sans', sans-serif !important; }
        [data-testid="stSidebar"] { background: linear-gradient(180deg,#0F2460,#1B3A8C,#2952C4) !important; }
        h1 { font-family: 'Playfair Display', serif !important; color: #0F1C3F !important; }
        h2 { font-family: 'Playfair Display', serif !important; color: #0F1C3F !important; }
        .stButton > button { background: linear-gradient(135deg,#1B3A8C,#2952C4) !important; color: #fff !important; border: none !important; border-radius: 8px !important; font-weight: 600 !important; }
        .stDownloadButton > button { background: linear-gradient(135deg,#C9A84C,#E8C97A) !important; color: #0F1C3F !important; border: none !important; border-radius: 8px !important; font-weight: 700 !important; }
        </style>
        """, unsafe_allow_html=True)

# ── Session State Init ────────────────────────────────────────────────────────
def init_session():
    defaults = {
        "privacy_accepted": False,
        "generated_resume": None,
        "resume_template": "Classic",
        "cover_letter": None,
        "builder_details": {},
        "request_times": [],
        "session_start": time.time(),
        "last_activity": time.time(),
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val

init_session()

# ── Privacy Gate ──────────────────────────────────────────────────────────────
def show_privacy_notice():
    st.markdown("""
    <div style="
        max-width: 560px; margin: 5rem auto; padding: 2.5rem;
        background: #fff; border-radius: 16px;
        border: 1px solid #E2E8F0;
        box-shadow: 0 10px 40px rgba(27,58,140,0.14);
        text-align: center;
        font-family: 'DM Sans', sans-serif;
    ">
        <div style="font-size:3rem; margin-bottom:1rem;">👑</div>
        <h2 style="
            font-family:'Playfair Display',serif;
            color:#0F1C3F; font-size:1.5rem;
            margin-bottom:0.5rem;
        ">Welcome to AI Resume Studio</h2>
        <p style="color:#4A5568; font-size:0.92rem; margin-bottom:1.5rem; line-height:1.6;">
            Before you begin, please review our privacy practices.<br>
            Your resume data is processed in-session only and never stored on our servers.
        </p>
        <div style="
            background:#EFF6FF; border-left:4px solid #1B3A8C;
            border-radius:0 8px 8px 0; padding:1rem 1.25rem;
            text-align:left; margin-bottom:1.5rem; font-size:0.88rem; color:#1e3a6e;
        ">
            ✅ Data is session-only — cleared when you close the browser<br>
            ✅ No account required<br>
            ✅ No data sold or shared<br>
            ✅ You can delete your session data anytime
        </div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([2, 1.5, 2])
    with col2:
        if st.button("✅ I Understand — Continue", type="primary"):
            st.session_state["privacy_accepted"] = True
            st.session_state["session_start"] = time.time()
            st.rerun()

if not st.session_state.get("privacy_accepted"):
    show_privacy_notice()
    st.stop()

# ── Session Timeout (30 min) ──────────────────────────────────────────────────
SESSION_TIMEOUT = 30 * 60

def check_session_timeout():
    now = time.time()
    if now - st.session_state.get("session_start", now) > SESSION_TIMEOUT:
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.warning("⏱️ Session expired for your privacy. Please refresh to start again.")
        st.stop()

check_session_timeout()

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:

    # Brand Header
    st.markdown("""
    <div style="
        padding: 2rem 1.5rem 1.5rem;
        border-bottom: 1px solid rgba(255,255,255,0.12);
        margin-bottom: 0.5rem;
    ">
        <div style="display:flex; align-items:center; gap:12px; margin-bottom:0.5rem;">
            <div style="
                background: rgba(201,168,76,0.2);
                border: 1.5px solid rgba(201,168,76,0.5);
                border-radius: 10px;
                width: 42px; height: 42px;
                display: flex; align-items: center;
                justify-content: center; font-size: 1.3rem;
            ">👑</div>
            <div>
                <div style="
                    font-family:'Playfair Display',serif;
                    color:#FFFFFF; font-size:1.1rem;
                    font-weight:700; line-height:1.2;
                ">Resume Studio</div>
                <div style="
                    color:rgba(201,168,76,0.9);
                    font-size:0.72rem; font-weight:600;
                    letter-spacing:0.1em; text-transform:uppercase;
                ">AI-Powered</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Navigation
    st.markdown("""
    <div style="
        padding: 0.25rem 1.25rem 0.5rem;
        color: rgba(255,255,255,0.5);
        font-size: 0.7rem;
        font-weight: 700;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        font-family: 'DM Sans', sans-serif;
    ">Navigation</div>
    """, unsafe_allow_html=True)

    page = st.radio(
        "Navigation",
        options=[
            "🏠  Home",
            "🔍  Resume Analyzer",
            "📝  Resume Builder",
            "✉️  Cover Letter",
        ],
        label_visibility="collapsed"
    )

    st.markdown("<hr style='border-color:rgba(255,255,255,0.1);margin:1rem 0;'>", unsafe_allow_html=True)

    # Stats
    session_min = int((time.time() - st.session_state.get("session_start", time.time())) / 60)
    remaining   = 30 - session_min

    st.markdown(f"""
    <div style="padding:0 1.25rem; margin-bottom:0.75rem;">
        <div style="
            background:rgba(255,255,255,0.07); border-radius:10px;
            padding:0.85rem 1rem;
        ">
            <div style="color:rgba(255,255,255,0.55);font-size:0.72rem;font-weight:600;
                        letter-spacing:0.08em;text-transform:uppercase;margin-bottom:4px;
                        font-family:'DM Sans',sans-serif;">
                Session Status
            </div>
            <div style="color:#fff;font-size:0.88rem;font-family:'DM Sans',sans-serif;">
                ⏱️ {remaining} min remaining
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Clear data
    if st.button("🗑️  Clear My Data"):
        keys_to_clear = ["generated_resume", "resume_template", "cover_letter", "builder_details"]
        for k in keys_to_clear:
            if k in st.session_state:
                del st.session_state[k]
        st.success("Data cleared.")

    # Footer
    st.markdown("""
    <div style="
        position:absolute; bottom:0; left:0; right:0;
        padding:1rem 1.5rem;
        border-top: 1px solid rgba(255,255,255,0.08);
        text-align:center;
    ">
        <div style="color:rgba(255,255,255,0.35);font-size:0.75rem;font-family:'DM Sans',sans-serif;">
            Built in Lahore 🇵🇰<br>
            <span style="color:rgba(201,168,76,0.6);">AI Resume Studio © 2026</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

# ── Home Page ─────────────────────────────────────────────────────────────────
def show_home_page():
    st.markdown("""
    <div class="page-header">
        <h1>👑 AI Resume Studio</h1>
        <p>Your professional edge — powered by AI. Build, analyze, and perfect your resume in minutes.</p>
    </div>
    """, unsafe_allow_html=True)

    # Feature cards
    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        <div class="resume-card" style="border-top:3px solid #1B3A8C; text-align:center;">
            <div style="font-size:2rem;margin-bottom:0.75rem;">🔍</div>
            <h3 style="color:#1B3A8C;margin-bottom:0.5rem;">Resume Analyzer</h3>
            <p style="font-size:0.88rem;">Upload your resume. Get an ATS score, strengths, weaknesses, and improvement tips instantly.</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="resume-card" style="border-top:3px solid #C9A84C; text-align:center;">
            <div style="font-size:2rem;margin-bottom:0.75rem;">📝</div>
            <h3 style="color:#C9A84C;margin-bottom:0.5rem;">Resume Builder</h3>
            <p style="font-size:0.88rem;">Fill a form. AI writes your full professional resume in 4 templates — download as Word.</p>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class="resume-card" style="border-top:3px solid #059669; text-align:center;">
            <div style="font-size:2rem;margin-bottom:0.75rem;">✉️</div>
            <h3 style="color:#059669;margin-bottom:0.5rem;">Cover Letter</h3>
            <p style="font-size:0.88rem;">Generate a tailored, professional cover letter for any role in seconds.</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # How it works
    st.markdown("## How It Works")
    st.markdown("""
    <div style="display:flex;gap:1rem;flex-wrap:wrap;">
        <div class="resume-card" style="flex:1;min-width:180px;">
            <div style="color:#1B3A8C;font-size:1.5rem;font-weight:700;font-family:'Playfair Display',serif;">01</div>
            <h3>Choose a Tool</h3>
            <p style="font-size:0.87rem;">Pick Analyzer, Builder, or Cover Letter from the sidebar.</p>
        </div>
        <div class="resume-card" style="flex:1;min-width:180px;">
            <div style="color:#1B3A8C;font-size:1.5rem;font-weight:700;font-family:'Playfair Display',serif;">02</div>
            <h3>Enter Your Details</h3>
            <p style="font-size:0.87rem;">Upload your resume or fill in your information.</p>
        </div>
        <div class="resume-card" style="flex:1;min-width:180px;">
            <div style="color:#C9A84C;font-size:1.5rem;font-weight:700;font-family:'Playfair Display',serif;">03</div>
            <h3>AI Does the Work</h3>
            <p style="font-size:0.87rem;">Powered by LLaMA 3.3 — professional results in seconds.</p>
        </div>
        <div class="resume-card" style="flex:1;min-width:180px;">
            <div style="color:#059669;font-size:1.5rem;font-weight:700;font-family:'Playfair Display',serif;">04</div>
            <h3>Download & Apply</h3>
            <p style="font-size:0.87rem;">Export as Word doc. Ready to send to employers.</p>
        </div>
    </div>
    """, unsafe_allow_html=True)


# ── Page Router ───────────────────────────────────────────────────────────────
page_key = page.split("  ", 1)[-1].strip()

if page_key == "Home":
    show_home_page()
elif page_key == "Resume Analyzer":
    from components.analyzer_page import show_analyzer_page
    show_analyzer_page()
elif page_key == "Resume Builder":
    from components.builder_page import show_builder_page
    show_builder_page()
elif page_key == "Cover Letter":
    from components.cover_letter_page import show_cover_letter_page
    show_cover_letter_page()
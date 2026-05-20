# app.py — AI Resume Studio | Luxury Editorial UI

import streamlit as st
import os
import re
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

# ══════════════════════════════════════════════════════════════════════════════
# ✅ THE FIX — strips newlines from HTML before st.markdown()
# Streamlit escapes inner HTML tags when there are newlines between elements.
# This helper collapses multiline HTML to one line → fixes all rendering issues.
# ══════════════════════════════════════════════════════════════════════════════
def H(markup: str):
    """Render HTML safely in Streamlit by collapsing newlines first."""
    collapsed = re.sub(r'\s*\n\s*', ' ', markup.strip())
    st.markdown(collapsed, unsafe_allow_html=True)


# ── API Key — HuggingFace (st.secrets) + local (.env) ────────────────────────
def get_api_key():
    try:
        key = st.secrets.get("GROQ_API_KEY", None)
        if key:
            return key
    except Exception:
        pass
    return os.getenv("GROQ_API_KEY", "")


# ── Load CSS ──────────────────────────────────────────────────────────────────
def load_css():
    css_path = os.path.join(os.path.dirname(__file__), "assets", "styles.css")
    if os.path.exists(css_path):
        with open(css_path, encoding="utf-8") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    else:
        st.markdown("""<style>
        @import url('https://fonts.googleapis.com/css2?family=Cormorant+Garant:wght@500;600;700&family=Outfit:wght@300;400;500;600&display=swap');
        .stApp{background:#FAF7F2!important;font-family:'Outfit',sans-serif!important}
        [data-testid="stSidebar"]{background:#0A1628!important}
        h1,h2{font-family:'Cormorant Garant',serif!important;color:#0A1628!important}
        .stButton>button{background:#0A1628!important;color:#fff!important;border:none!important;border-radius:6px!important;font-weight:500!important}
        .stDownloadButton>button{background:linear-gradient(135deg,#D4AF37,#E8CC6A)!important;color:#0A1628!important;border:none!important;border-radius:6px!important;font-weight:700!important}
        </style>""", unsafe_allow_html=True)

load_css()


# ── Session State Init ────────────────────────────────────────────────────────
def init_session():
    defaults = {
        "privacy_accepted": False,
        "generated_resume": None,
        "resume_template":  "Classic",
        "cover_letter":     None,
        "builder_details":  {},
        "request_times":    [],
        "analysis_result":  None,
        "ats_result":       None,
        "analyzed_role":    "",
        "session_start":    time.time(),
        "last_activity":    time.time(),
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val

init_session()

# ── API Key Check ─────────────────────────────────────────────────────────────
api_key = get_api_key()
if not api_key:
    st.error("GROQ_API_KEY not found. Add it to your .env file (local) or HuggingFace Space secrets.")
    st.info("HuggingFace: Space Settings > Repository Secrets > Add GROQ_API_KEY")
    st.stop()


# ── Privacy Gate ──────────────────────────────────────────────────────────────
def show_privacy_notice():
    H("""
    <div style="max-width:500px;margin:5rem auto;padding:3rem;background:#FFFFFF;
                border-radius:24px;border:1px solid #E8E2D9;
                box-shadow:0 20px 60px rgba(10,22,40,0.16);
                text-align:center;font-family:'Outfit',sans-serif;
                position:relative;overflow:hidden;">

        <div style="position:absolute;top:0;left:0;right:0;height:3px;
                    background:linear-gradient(90deg,#0A1628,#D4AF37,#0A1628);"></div>

        <div style="width:64px;height:64px;background:linear-gradient(135deg,#0A1628,#1E3A5F);
                    border-radius:16px;margin:0 auto 1.5rem;
                    display:flex;align-items:center;justify-content:center;
                    font-size:1.75rem;box-shadow:0 8px 24px rgba(10,22,40,0.2);">👑</div>

        <h2 style="font-family:'Cormorant Garant',Georgia,serif;color:#0A1628;
                   font-size:1.75rem;font-weight:600;margin-bottom:0.5rem;">
            Welcome to Resume Studio
        </h2>

        <p style="color:#64748B;font-size:0.9rem;margin-bottom:1.75rem;
                  line-height:1.65;font-weight:300;">
            Before you begin, please review our privacy practices.
            Your data is processed in-session only — never stored.
        </p>

        <div style="background:#FAF7F2;border:1px solid #E8E2D9;border-radius:12px;
                    padding:1.25rem 1.5rem;text-align:left;margin-bottom:0.5rem;">
            <div style="font-size:0.85rem;color:#2D3748;line-height:2.2;font-weight:400;">
                ✦  Session-only — cleared when you close the tab<br>
                ✦  No account required to use the app<br>
                ✦  No data sold, shared, or stored<br>
                ✦  Delete your data anytime with one click
            </div>
        </div>

    </div>
    """)

    col1, col2, col3 = st.columns([2, 1.4, 2])
    with col2:
        if st.button("Continue →", type="primary"):
            st.session_state["privacy_accepted"] = True
            st.session_state["session_start"]    = time.time()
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
        st.warning("Session expired for your privacy. Please refresh to start again.")
        st.stop()

check_session_timeout()


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:

    H("""
    <div style="padding:2rem 1.75rem 1.25rem;">
        <div style="display:flex;align-items:center;gap:14px;margin-bottom:1.25rem;">
            <div style="width:44px;height:44px;background:rgba(212,175,55,0.12);
                        border:1px solid rgba(212,175,55,0.3);border-radius:12px;
                        display:flex;align-items:center;justify-content:center;
                        font-size:1.3rem;flex-shrink:0;">👑</div>
            <div>
                <div style="font-family:'Cormorant Garant',Georgia,serif;color:#FFFFFF;
                            font-size:1.15rem;font-weight:600;line-height:1.2;">Resume Studio</div>
                <div style="color:rgba(212,175,55,0.8);font-size:0.65rem;font-weight:600;
                            letter-spacing:0.16em;text-transform:uppercase;
                            font-family:'Outfit',sans-serif;">AI-Powered</div>
            </div>
        </div>
        <div style="height:1px;background:linear-gradient(90deg,rgba(212,175,55,0.4),transparent);"></div>
    </div>
    """)

    H("""
    <div style="padding:0.75rem 1.75rem 0.4rem;font-family:'Outfit',sans-serif;
                font-size:0.65rem;font-weight:700;letter-spacing:0.16em;
                text-transform:uppercase;color:rgba(136,146,164,0.65);">Navigation</div>
    """)

    page = st.radio(
        "nav",
        options=[
            "🏠  Home",
            "🔍  Resume Analyzer",
            "📝  Resume Builder",
            "✉️  Cover Letter",
        ],
        label_visibility="collapsed"
    )

    H('<div style="padding:0 1.5rem;"><div style="height:1px;background:rgba(255,255,255,0.07);margin:12px 0;"></div></div>')

    # Session progress bar
    session_min = int((time.time() - st.session_state.get("session_start", time.time())) / 60)
    remaining   = max(0, 30 - session_min)
    pct         = int((remaining / 30) * 100)
    bar_color   = "#D4AF37" if remaining > 10 else "#C0392B"

    H(f"""
    <div style="padding:0 1.5rem;margin-bottom:1rem;">
        <div style="background:rgba(255,255,255,0.04);border:1px solid rgba(255,255,255,0.07);
                    border-radius:12px;padding:1rem 1.1rem;">
            <div style="font-family:'Outfit',sans-serif;font-size:0.65rem;font-weight:700;
                        letter-spacing:0.12em;text-transform:uppercase;
                        color:rgba(136,146,164,0.65);margin-bottom:8px;">Session</div>
            <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:8px;">
                <span style="color:rgba(255,255,255,0.8);font-size:0.85rem;
                             font-family:'Outfit',sans-serif;">⏱ {remaining} min left</span>
                <span style="color:rgba(136,146,164,0.5);font-size:0.75rem;
                             font-family:'Outfit',sans-serif;">{pct}%</span>
            </div>
            <div style="background:rgba(255,255,255,0.08);border-radius:99px;height:3px;">
                <div style="background:{bar_color};height:3px;border-radius:99px;width:{pct}%;"></div>
            </div>
        </div>
    </div>
    """)

    if st.button("🗑  Clear Session Data"):
        for k in ["generated_resume", "resume_template", "cover_letter",
                  "builder_details", "analysis_result", "ats_result"]:
            st.session_state.pop(k, None)
        st.success("Cleared.")

    H("""
    <div style="position:absolute;bottom:0;left:0;right:0;padding:1rem 1.75rem;
                border-top:1px solid rgba(255,255,255,0.05);">
        <div style="font-family:'Outfit',sans-serif;font-size:0.72rem;
                    color:rgba(136,146,164,0.4);text-align:center;line-height:1.8;">
            Crafted in Lahore 🇵🇰<br>
            <span style="color:rgba(212,175,55,0.35);">AI Resume Studio © 2026</span>
        </div>
    </div>
    """)


# ── Home Page ─────────────────────────────────────────────────────────────────
def show_home_page():

    # Hero
    H("""
    <div class="page-header">
        <div style="display:inline-block;background:rgba(212,175,55,0.15);
                    border:1px solid rgba(212,175,55,0.3);border-radius:99px;
                    padding:4px 14px;margin-bottom:1rem;font-family:'Outfit',sans-serif;
                    font-size:0.72rem;font-weight:600;letter-spacing:0.12em;
                    text-transform:uppercase;color:rgba(212,175,55,0.9);">
            AI-Powered Career Tools
        </div>
        <h1 style="font-size:2.25rem;margin-bottom:0.5rem;color:#FFFFFF;">
            Your Professional Edge
        </h1>
        <p style="color:rgba(255,255,255,0.6);font-size:0.92rem;font-weight:300;margin:0;">
            Build, analyze, and perfect your resume in minutes.
            Designed for ambitious professionals.
        </p>
    </div>
    """)

    # Feature cards — one H() call per card to avoid nesting issues
    col1, col2, col3 = st.columns(3, gap="medium")

    with col1:
        H("""
        <div class="feature-card">
            <div style="width:48px;height:48px;background:linear-gradient(135deg,#0A1628,#1E3A5F);
                        border-radius:12px;margin:0 auto 1rem;display:flex;
                        align-items:center;justify-content:center;font-size:1.4rem;">🔍</div>
            <h3 style="font-family:'Cormorant Garant',serif;font-size:1.2rem;color:#0A1628;
                       font-weight:600;margin-bottom:0.5rem;text-align:center;">Resume Analyzer</h3>
            <p style="font-size:0.85rem;color:#64748B;font-weight:300;line-height:1.6;
                      margin:0;text-align:center;">
                Upload your resume. Receive an ATS score, strengths,
                weaknesses, and actionable improvements instantly.
            </p>
        </div>
        """)

    with col2:
        H("""
        <div class="feature-card">
            <div style="width:48px;height:48px;background:linear-gradient(135deg,#B8860B,#D4AF37);
                        border-radius:12px;margin:0 auto 1rem;display:flex;
                        align-items:center;justify-content:center;font-size:1.4rem;">📝</div>
            <h3 style="font-family:'Cormorant Garant',serif;font-size:1.2rem;color:#0A1628;
                       font-weight:600;margin-bottom:0.5rem;text-align:center;">Resume Builder</h3>
            <p style="font-size:0.85rem;color:#64748B;font-weight:300;line-height:1.6;
                      margin:0;text-align:center;">
                Fill a form. AI writes your complete resume in
                4 professional templates — download as Word doc.
            </p>
        </div>
        """)

    with col3:
        H("""
        <div class="feature-card">
            <div style="width:48px;height:48px;background:linear-gradient(135deg,#065F46,#059669);
                        border-radius:12px;margin:0 auto 1rem;display:flex;
                        align-items:center;justify-content:center;font-size:1.4rem;">✉️</div>
            <h3 style="font-family:'Cormorant Garant',serif;font-size:1.2rem;color:#0A1628;
                       font-weight:600;margin-bottom:0.5rem;text-align:center;">Cover Letter</h3>
            <p style="font-size:0.85rem;color:#64748B;font-weight:300;line-height:1.6;
                      margin:0;text-align:center;">
                Generate a tailored, professional cover letter
                for any role in seconds. Auto-filled from Builder.
            </p>
        </div>
        """)

    # Gold divider
    H('<div style="height:1px;margin:2.5rem 0;background:linear-gradient(90deg,transparent,#D4AF37,transparent);"></div>')

    # How it works heading
    H("""
    <div style="text-align:center;margin-bottom:1.5rem;">
        <div style="font-family:'Outfit',sans-serif;font-size:0.72rem;font-weight:700;
                    letter-spacing:0.14em;text-transform:uppercase;color:#8892A4;margin-bottom:0.5rem;">
            Process
        </div>
        <h2 style="font-family:'Cormorant Garant',serif;font-size:1.75rem;color:#0A1628;
                   font-weight:600;margin:0;">How It Works</h2>
    </div>
    """)

    # Step cards — each in its own column + H() call
    steps = [
        ("01", "Choose a Tool",      "Pick Analyzer, Builder, or Cover Letter from the sidebar."),
        ("02", "Enter Your Details", "Upload your resume or fill in your information."),
        ("03", "AI Does the Work",   "Powered by LLaMA 3.3 — professional results in seconds."),
        ("04", "Download & Apply",   "Export as Word document. Ready to send to employers."),
    ]

    cols = st.columns(4, gap="small")
    for col, (num, title, desc) in zip(cols, steps):
        with col:
            H(f"""
            <div class="step-card">
                <div class="step-number">{num}</div>
                <div style="font-family:'Outfit',sans-serif;font-weight:600;color:#0A1628;
                            font-size:0.9rem;margin-bottom:0.4rem;">{title}</div>
                <div style="font-family:'Outfit',sans-serif;font-weight:300;color:#64748B;
                            font-size:0.82rem;line-height:1.55;">{desc}</div>
            </div>
            """)

    st.markdown("<br>", unsafe_allow_html=True)

    # Stats strip — use st.columns instead of flex div to avoid nesting issues
    H("""
    <div style="background:#0A1628;border-radius:18px;padding:2rem 2.5rem;
                box-shadow:0 20px 60px rgba(10,22,40,0.18);position:relative;overflow:hidden;">
        <div style="position:absolute;top:0;left:0;right:0;height:2px;
                    background:linear-gradient(90deg,transparent,#D4AF37,transparent);"></div>
        <div style="display:flex;gap:0;flex-wrap:wrap;justify-content:center;align-items:center;">

            <div style="text-align:center;flex:1;min-width:110px;padding:0.5rem;">
                <div style="font-family:'Cormorant Garant',serif;font-size:2.5rem;
                            font-weight:600;color:#D4AF37;line-height:1;">4</div>
                <div style="font-family:'Outfit',sans-serif;font-size:0.75rem;
                            color:rgba(255,255,255,0.45);letter-spacing:0.06em;
                            text-transform:uppercase;margin-top:4px;">Templates</div>
            </div>

            <div style="width:1px;height:36px;background:rgba(255,255,255,0.1);"></div>

            <div style="text-align:center;flex:1;min-width:110px;padding:0.5rem;">
                <div style="font-family:'Cormorant Garant',serif;font-size:2.5rem;
                            font-weight:600;color:#D4AF37;line-height:1;">3</div>
                <div style="font-family:'Outfit',sans-serif;font-size:0.75rem;
                            color:rgba(255,255,255,0.45);letter-spacing:0.06em;
                            text-transform:uppercase;margin-top:4px;">AI Tools</div>
            </div>

            <div style="width:1px;height:36px;background:rgba(255,255,255,0.1);"></div>

            <div style="text-align:center;flex:1;min-width:110px;padding:0.5rem;">
                <div style="font-family:'Cormorant Garant',serif;font-size:2.5rem;
                            font-weight:600;color:#D4AF37;line-height:1;">100%</div>
                <div style="font-family:'Outfit',sans-serif;font-size:0.75rem;
                            color:rgba(255,255,255,0.45);letter-spacing:0.06em;
                            text-transform:uppercase;margin-top:4px;">Free</div>
            </div>

            <div style="width:1px;height:36px;background:rgba(255,255,255,0.1);"></div>

            <div style="text-align:center;flex:1;min-width:110px;padding:0.5rem;">
                <div style="font-family:'Cormorant Garant',serif;font-size:2.5rem;
                            font-weight:600;color:#D4AF37;line-height:1;">0</div>
                <div style="font-family:'Outfit',sans-serif;font-size:0.75rem;
                            color:rgba(255,255,255,0.45);letter-spacing:0.06em;
                            text-transform:uppercase;margin-top:4px;">Data Stored</div>
            </div>

        </div>
    </div>
    """)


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
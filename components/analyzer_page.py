# components/analyzer_page.py — AI Resume Studio

import streamlit as st
from analyzer import analyze_resume
from resume_reader import read_resume
from ats_checker import check_ats_score
from error_handler import check_rate_limit
import re


def extract_score(text):
    """Pull numeric score from AI response."""
    match = re.search(r'(?:match\s*score|score)[:\s]*(\d{1,3})', text, re.IGNORECASE)
    if match:
        return min(int(match.group(1)), 100)
    match = re.search(r'\b(\d{1,3})\s*(?:\/\s*100|out of 100|%)', text, re.IGNORECASE)
    if match:
        return min(int(match.group(1)), 100)
    return None


def score_color(score):
    if score >= 85: return "#059669", "🟢 Excellent"
    if score >= 70: return "#C9A84C", "🟡 Good"
    if score >= 50: return "#D97706", "🟠 Needs Work"
    return "#DC2626",  "🔴 Needs Urgent Attention"


def normalize_checks(ats_result):
    """
    ✅ FIXED — safely handles whatever ats_checker.py returns.
    Supports: dict {"key": True/False}, list ["item1","item2"], or None.
    Always returns a plain dict for the rest of the page to use safely.
    """
    if not ats_result:
        return {}

    raw = ats_result.get("checks", {}) if isinstance(ats_result, dict) else {}

    if isinstance(raw, dict):
        return raw                                          # already correct format
    elif isinstance(raw, list):
        return {item: True for item in raw}                # list → dict, all marked passed
    else:
        return {}                                          # unknown — safe empty fallback


def show_analyzer_page():

    st.markdown("""
    <div class="page-header">
        <h1>🔍 Resume Analyzer</h1>
        <p>Upload your resume and get a detailed AI-powered analysis with ATS score, strengths, and improvement tips.</p>
    </div>
    """, unsafe_allow_html=True)

    # ── Upload Section ──────────────────────────────────────
    st.markdown('<div class="resume-card">', unsafe_allow_html=True)
    st.markdown("### 📄 Upload Your Resume")

    col1, col2 = st.columns([1.6, 1])
    with col1:
        uploaded_file = st.file_uploader(
            "Supported formats: PDF or Word (.docx)",
            type=["pdf", "docx"],
            help="Your file is processed in-session only and never stored."
        )
    with col2:
        job_title = st.text_input(
            "Target Job Role",
            placeholder="e.g. Senior Python Developer",
            help="The role you're applying for — AI tailors the analysis to this."
        )
    st.markdown("</div>", unsafe_allow_html=True)

    # ── Analyze Button ──────────────────────────────────────
    col_btn, _ = st.columns([1, 3])
    with col_btn:
        analyze_clicked = st.button("🚀 Analyze Resume", type="primary")

    if analyze_clicked:
        if not uploaded_file:
            st.error("❌ Please upload a resume file to continue.")
        elif not job_title.strip():
            st.error("❌ Please enter the target job role.")
        elif not check_rate_limit():
            pass
        else:
            resume_text = read_resume(uploaded_file)

            if not resume_text or len(resume_text.strip()) < 50:
                st.error("❌ Could not read the file. Ensure it contains readable text.")
            else:
                with st.spinner("✨ Analyzing your resume..."):
                    result, error = analyze_resume(resume_text, job_title.strip())
                    ats_result    = check_ats_score(resume_text, job_title.strip())

                if error:
                    st.error(error)
                else:
                    st.session_state["analysis_result"] = result
                    st.session_state["ats_result"]      = ats_result
                    st.session_state["analyzed_role"]   = job_title.strip()
                    st.success("✅ Analysis complete!")

    # ── Results ─────────────────────────────────────────────
    if st.session_state.get("analysis_result"):

        result     = st.session_state["analysis_result"]
        ats_result = st.session_state.get("ats_result", {})
        role       = st.session_state.get("analyzed_role", "")

        st.markdown("---")
        st.markdown(f"## 📊 Analysis Results — *{role}*")

        # ✅ FIXED — normalize checks before any use
        checks = normalize_checks(ats_result)
        passed = sum(1 for v in checks.values() if v)
        total  = len(checks)

        ai_score  = extract_score(result)
        ats_score = ats_result.get("score", 0) if isinstance(ats_result, dict) else 0

        # ── Score Cards ─────────────────────────────────────
        col1, col2, col3 = st.columns(3)

        with col1:
            if ai_score:
                color, label = score_color(ai_score)
                st.markdown(f"""
                <div class="resume-card" style="text-align:center;border-top:3px solid {color};">
                    <div style="color:#94A3B8;font-size:0.75rem;font-weight:700;
                                letter-spacing:0.08em;text-transform:uppercase;
                                font-family:'DM Sans',sans-serif;">AI Match Score</div>
                    <div style="font-family:'Playfair Display',serif;font-size:3rem;
                                font-weight:700;color:{color};line-height:1.1;margin:0.5rem 0;">
                        {ai_score}
                    </div>
                    <div style="font-size:0.85rem;color:{color};font-weight:600;">{label}</div>
                </div>
                """, unsafe_allow_html=True)

        with col2:
            if ats_score:
                color2, label2 = score_color(ats_score)
                st.markdown(f"""
                <div class="resume-card" style="text-align:center;border-top:3px solid {color2};">
                    <div style="color:#94A3B8;font-size:0.75rem;font-weight:700;
                                letter-spacing:0.08em;text-transform:uppercase;
                                font-family:'DM Sans',sans-serif;">ATS Score</div>
                    <div style="font-family:'Playfair Display',serif;font-size:3rem;
                                font-weight:700;color:{color2};line-height:1.1;margin:0.5rem 0;">
                        {ats_score}
                    </div>
                    <div style="font-size:0.85rem;color:{color2};font-weight:600;">{label2}</div>
                </div>
                """, unsafe_allow_html=True)

        with col3:
            st.markdown(f"""
            <div class="resume-card" style="text-align:center;border-top:3px solid #1B3A8C;">
                <div style="color:#94A3B8;font-size:0.75rem;font-weight:700;
                            letter-spacing:0.08em;text-transform:uppercase;
                            font-family:'DM Sans',sans-serif;">Checks Passed</div>
                <div style="font-family:'Playfair Display',serif;font-size:3rem;
                            font-weight:700;color:#1B3A8C;line-height:1.1;margin:0.5rem 0;">
                    {passed}/{total}
                </div>
                <div style="font-size:0.85rem;color:#1B3A8C;font-weight:600;">ATS Checks</div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # ── ATS Checklist ────────────────────────────────────
        if checks:
            st.markdown("### ✅ ATS Checklist")
            st.markdown('<div class="resume-card">', unsafe_allow_html=True)

            check_labels = {
                "resume_length":    "Resume Length (150-1000 words)",
                "email_present":    "Email Address Found",
                "phone_present":    "Phone Number Found",
                "linkedin_present": "LinkedIn URL Found",
                "has_experience":   "Experience Section",
                "has_education":    "Education Section",
                "has_skills":       "Skills Section",
                "has_summary":      "Summary / Objective Section",
                "has_action_verbs": "Strong Action Verbs",
                "has_metrics":      "Measurable Results (numbers / %)",
                "has_keywords":     "Target Job Keywords",
            }

            # ✅ FIXED — uses already-normalized checks dict
            items = list(checks.items())
            half  = (len(items) + 1) // 2
            cols  = st.columns(2)

            for i, col in enumerate(cols):
                with col:
                    chunk = items[:half] if i == 0 else items[half:]
                    for key, value in chunk:
                        # value can be True/False (dict) or always True (from list)
                        is_passed = bool(value)
                        label     = check_labels.get(key, key.replace("_", " ").title())
                        icon      = "✅" if is_passed else "❌"
                        txt_color = "#0F1C3F" if is_passed else "#64748B"
                        st.markdown(f"""
                        <div style="display:flex;align-items:center;gap:8px;
                                    padding:6px 0;border-bottom:1px solid #F1F5F9;
                                    font-family:'DM Sans',sans-serif;font-size:0.88rem;">
                            <span>{icon}</span>
                            <span style="color:{txt_color};">{label}</span>
                        </div>
                        """, unsafe_allow_html=True)

            st.markdown("</div>", unsafe_allow_html=True)

        # ── Full AI Analysis ─────────────────────────────────
        st.markdown("### 🤖 Detailed AI Analysis")
        st.markdown(f"""
        <div class="resume-card" style="line-height:1.7;">
            <div style="font-family:'DM Sans',sans-serif;color:#0F1C3F;
                        white-space:pre-wrap;font-size:0.93rem;">
                {result}
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.info("💡 **Pro tip:** Use the **Resume Builder** in the sidebar to create an improved version based on this feedback.")
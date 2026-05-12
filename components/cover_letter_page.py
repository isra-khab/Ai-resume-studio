# components/cover_letter_page.py — AI Resume Studio

import streamlit as st
from error_handler import check_rate_limit
from prompts import get_cover_letter_prompt
from resume_exporter import export_resume_docx
import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()


def generate_cover_letter(details):
    api_key = os.getenv("GROQ_API_KEY")
    client  = Groq(api_key=api_key)
    prompt  = get_cover_letter_prompt(details)
    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=1200
        )
        return response.choices[0].message.content, None
    except Exception as e:
        return None, f"❌ Error: {str(e)[:150]}"


def show_cover_letter_page():

    # Page Header
    st.markdown("""
    <div class="page-header">
        <h1>✉️ Cover Letter Generator</h1>
        <p>Generate a tailored, professional cover letter for any role. Edit and download as Word.</p>
    </div>
    """, unsafe_allow_html=True)

    # Auto-fill notice
    saved = st.session_state.get("builder_details", {})
    if saved:
        st.markdown("""
        <div style="
            background:#F0FDF4; border:1px solid #BBF7D0;
            border-radius:10px; padding:0.85rem 1.2rem;
            font-family:'DM Sans',sans-serif; font-size:0.88rem;
            color:#166534; margin-bottom:1.25rem;
            display:flex; align-items:center; gap:8px;
        ">
            ✅ <strong>Auto-filled</strong> from your Resume Builder session.
            You can edit any field below.
        </div>
        """, unsafe_allow_html=True)

    # ── Form ───────────────────────────────────────────────
    st.markdown("## 📋 Your Details")
    st.markdown('<div class="resume-card">', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        name     = st.text_input("Full Name *",    value=saved.get("name", ""),     placeholder="Ahmed Hassan")
        job_role = st.text_input("Applying For *", value=saved.get("job_role", ""), placeholder="Python Developer")
        company  = st.text_input("Company Name",                                     placeholder="Google Pakistan (optional)")
    with col2:
        skills  = st.text_input("Key Skills *",       value=saved.get("skills", ""), placeholder="Python, Django, SQL")
        exp     = st.text_area("Experience Summary *", value=saved.get("work_experience", ""),
                               placeholder="Brief summary of your main experience", height=90)

    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    col_btn, col_info = st.columns([1, 3])
    with col_btn:
        generate_clicked = st.button("✉️ Generate Cover Letter", type="primary")
    with col_info:
        st.caption("⏱️ Takes 5–10 seconds · Professional 3-4 paragraph format")

    if generate_clicked:
        required = {"Full Name": name, "Job Role": job_role, "Skills": skills, "Experience": exp}
        missing  = [k for k, v in required.items() if not v.strip()]

        if missing:
            st.error(f"❌ Missing required fields: {', '.join(missing)}")
        elif not check_rate_limit():
            pass
        else:
            details = {
                "name":            name.strip(),
                "job_role":        job_role.strip(),
                "company":         company.strip() or "the company",
                "skills":          skills.strip(),
                "work_experience": exp.strip()
            }

            with st.spinner("✍️ Writing your cover letter..."):
                result, error = generate_cover_letter(details)

            if error:
                st.error(error)
            else:
                st.session_state["cover_letter"] = result
                st.success("✅ Cover letter ready! Review and download below.")

    # ── Result ──────────────────────────────────────────────
    if st.session_state.get("cover_letter"):

        st.markdown("---")
        st.markdown("## ✏️ Review & Download")
        st.markdown('<div class="resume-card">', unsafe_allow_html=True)
        st.markdown('<p style="font-size:0.82rem;color:#64748B;font-family:\'DM Sans\',sans-serif;">'
                    'Edit your cover letter below before downloading.</p>', unsafe_allow_html=True)

        edited_cl = st.text_area(
            "Cover Letter Content",
            value=st.session_state["cover_letter"],
            height=380,
            label_visibility="collapsed"
        )
        st.session_state["cover_letter"] = edited_cl
        st.markdown("</div>", unsafe_allow_html=True)

        col_dl, col_tip = st.columns([1, 2])
        with col_dl:
            # Export as plain docx
            from resume_exporter import export_resume_docx
            cl_buffer = export_resume_docx(edited_cl, template_name="Classic")

            st.download_button(
                label="⬇️ Download Cover Letter (.docx)",
                data=cl_buffer,
                file_name="cover_letter.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            )
        with col_tip:
            st.info("📨 Pair this with your resume from the **Resume Builder** for a complete application package.")
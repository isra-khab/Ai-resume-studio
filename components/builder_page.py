# components/builder_page.py — AI Resume Studio

import streamlit as st
from error_handler import check_rate_limit
from resume_exporter import export_resume_docx
from prompts import get_builder_prompt
from templates import TEMPLATES
import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()


def generate_resume(details, template_name="Classic"):
    api_key = os.getenv("GROQ_API_KEY")
    client  = Groq(api_key=api_key)
    prompt  = get_builder_prompt(details, template_name)
    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=2000
        )
        return response.choices[0].message.content, None
    except Exception as e:
        return None, f"❌ Error: {str(e)[:150]}"


def show_builder_page():

    # Page Header
    st.markdown("""
    <div class="page-header">
        <h1>📝 Resume Builder</h1>
        <p>Fill in your details below. AI will generate a complete, professional resume — downloadable as Word.</p>
    </div>
    """, unsafe_allow_html=True)

    # ── Template Selector ──────────────────────────────────
    st.markdown("## 🎨 Choose Your Template")

    template_meta = {
        "Classic":  {"icon": "🏛️", "desc": "Formal • Times New Roman • Best for Finance, Law, Banking"},
        "Modern":   {"icon": "⚡", "desc": "Clean • Blue accents • Best for Tech, Marketing, Design"},
        "Minimal":  {"icon": "◻️", "desc": "Spacious • Understated • Best for Startups, Creative roles"},
        "ATS-Safe": {"icon": "🤖", "desc": "Plain text only • Best for job portals & big company ATS"},
    }

    cols = st.columns(4)
    selected_template = st.session_state.get("resume_template", "Classic")

    for i, (name, meta) in enumerate(template_meta.items()):
        with cols[i]:
            is_selected = (selected_template == name)
            border_style = "border:2px solid #1B3A8C;" if is_selected else "border:1.5px solid #E2E8F0;"
            bg_style     = "background:#EFF6FF;" if is_selected else "background:#fff;"
            badge        = f'<span style="background:#1B3A8C;color:#fff;font-size:0.7rem;padding:2px 8px;border-radius:99px;font-weight:600;">Selected</span>' if is_selected else ""
            st.markdown(f"""
            <div style="{border_style}{bg_style}border-radius:12px;padding:1rem 0.85rem;
                        text-align:center;cursor:pointer;transition:all 0.2s;
                        box-shadow:{'0 4px 14px rgba(27,58,140,0.15)' if is_selected else '0 1px 3px rgba(0,0,0,0.06)'};">
                <div style="font-size:1.75rem;margin-bottom:4px;">{meta['icon']}</div>
                <div style="font-family:'DM Sans',sans-serif;font-weight:700;
                            color:{'#1B3A8C' if is_selected else '#0F1C3F'};font-size:0.95rem;">
                    {name}
                </div>
                <div style="font-size:0.75rem;color:#64748B;margin-top:4px;line-height:1.4;">
                    {meta['desc']}
                </div>
                <div style="margin-top:6px;">{badge}</div>
            </div>
            """, unsafe_allow_html=True)

    # Radio hidden but functional for selection
    selected_template = st.radio(
        "Select template",
        options=list(template_meta.keys()),
        index=list(template_meta.keys()).index(
            st.session_state.get("resume_template", "Classic")
        ),
        horizontal=True,
        label_visibility="collapsed"
    )
    st.session_state["resume_template"] = selected_template

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Form ───────────────────────────────────────────────
    st.markdown("## 👤 Personal Information")
    st.markdown('<div class="resume-card">', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        name  = st.text_input("Full Name *", placeholder="e.g. Ahmed Hassan")
        email = st.text_input("Email Address *", placeholder="ahmed@email.com")
        phone = st.text_input("Phone Number *", placeholder="+92 300 1234567")
    with col2:
        linkedin  = st.text_input("LinkedIn URL", placeholder="linkedin.com/in/ahmed (optional)")
        job_role  = st.text_input("Target Job Role *", placeholder="e.g. Python Developer")
        exp_years = st.text_input("Years of Experience *", placeholder="e.g. 3")

    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("## 💼 Experience & Background")
    st.markdown('<div class="resume-card">', unsafe_allow_html=True)

    work_experience = st.text_area(
        "Work Experience *",
        placeholder=(
            "Company: XYZ Tech | Role: Backend Developer | 2022–2024\n"
            "- Built REST APIs serving 10K+ daily users\n"
            "- Led team of 3 junior developers\n\n"
            "Company: ABC Corp | Role: Junior Dev | 2020–2022\n"
            "- Developed internal tools using Django"
        ),
        height=160
    )

    col1, col2 = st.columns(2)
    with col1:
        education = st.text_area(
            "Education *",
            placeholder="BSc Computer Science — FAST NUCES Lahore — 2022",
            height=90
        )
    with col2:
        skills = st.text_input(
            "Skills (comma separated) *",
            placeholder="Python, Django, SQL, Git, REST APIs, Docker"
        )
        additional_info = st.text_area(
            "Certifications / Projects (optional)",
            placeholder="AWS Certified Developer 2024\nPersonal project: Job board app with 500+ users",
            height=90
        )

    st.markdown("</div>", unsafe_allow_html=True)

    # ── Generate ────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)

    col_btn, col_info = st.columns([1, 3])
    with col_btn:
        generate_clicked = st.button("🚀 Generate Resume", type="primary")
    with col_info:
        st.caption("⏱️ Takes 10–20 seconds · Powered by LLaMA 3.3")

    if generate_clicked:
        required = {
            "Full Name": name,
            "Email": email,
            "Phone": phone,
            "Job Role": job_role,
            "Years of Experience": exp_years,
            "Work Experience": work_experience,
            "Education": education,
            "Skills": skills
        }
        missing = [k for k, v in required.items() if not v.strip()]

        if missing:
            st.error(f"❌ Missing required fields: {', '.join(missing)}")
        elif not check_rate_limit():
            pass
        else:
            details = {
                "name":             name.strip(),
                "email":            email.strip(),
                "phone":            phone.strip(),
                "linkedin":         linkedin.strip(),
                "job_role":         job_role.strip(),
                "experience_years": exp_years.strip(),
                "work_experience":  work_experience.strip(),
                "education":        education.strip(),
                "skills":           skills.strip(),
                "additional_info":  additional_info.strip()
            }

            # Save for cover letter
            st.session_state["builder_details"] = details

            with st.spinner("✨ AI is crafting your resume..."):
                result, error = generate_resume(details, template_name=selected_template)

            if error:
                st.error(error)
            else:
                st.session_state["generated_resume"] = result
                st.session_state["resume_template"]  = selected_template
                st.success("✅ Resume generated! Review and edit below, then download.")

    # ── Download Section ─────────────────────────────────────
    if st.session_state.get("generated_resume"):

        st.markdown("---")
        st.markdown("## ✏️ Review & Download")
        st.markdown('<div class="resume-card">', unsafe_allow_html=True)

        st.markdown(
            f'<p style="font-size:0.82rem;color:#64748B;margin-bottom:0.5rem;'
            f'font-family:\'DM Sans\',sans-serif;">'
            f'📋 Template: <strong style="color:#1B3A8C;">{st.session_state["resume_template"]}</strong>'
            f' — You can edit the text below before downloading.</p>',
            unsafe_allow_html=True
        )

        edited_resume = st.text_area(
            "Resume Content",
            value=st.session_state["generated_resume"],
            height=420,
            label_visibility="collapsed"
        )
        st.session_state["generated_resume"] = edited_resume

        st.markdown("</div>", unsafe_allow_html=True)

        col_dl, col_tip = st.columns([1, 2])
        with col_dl:
            chosen_template = st.session_state.get("resume_template", "Classic")
            docx_buffer     = export_resume_docx(edited_resume, template_name=chosen_template)

            st.download_button(
                label=f"⬇️ Download {chosen_template} Resume (.docx)",
                data=docx_buffer,
                file_name=f"resume_{chosen_template.lower().replace('-','_')}.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            )
        with col_tip:
            st.info("💡 Done? Head to **Cover Letter** in the sidebar — it auto-fills from your details here.")
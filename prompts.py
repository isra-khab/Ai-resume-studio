# prompts.py

from templates import TEMPLATES


def get_analysis_prompt(resume_text, job_title):
    prompt = f"""
    You are an expert resume analyzer and career coach.
    Analyze the following resume for: {job_title}

    Resume:
    {resume_text}

    Provide analysis with:
    1. MATCH SCORE (out of 100)
    2. STRONG POINTS
    3. WEAK POINTS
    4. MISSING KEYWORDS
    5. IMPROVEMENTS SUGGESTED
    6. OVERALL SUMMARY

    Be honest, helpful, and encouraging.
    """
    return prompt


def get_builder_prompt(details, template_name="Classic"):

    # Pull style description from template config
    style_note = TEMPLATES.get(template_name, TEMPLATES["Classic"])["style_note"]

    prompt = f"""
    You are a professional resume writer with 10+ years of experience.

    Write a {style_note} resume for the role: {details.get('job_role', 'Professional')}

    Candidate Details:
    - Name: {details.get('name', '')}
    - Email: {details.get('email', '')}
    - Phone: {details.get('phone', '')}
    - LinkedIn: {details.get('linkedin', 'Not provided')}
    - Years of Experience: {details.get('experience_years', '')}
    - Work Experience: {details.get('work_experience', '')}
    - Education: {details.get('education', '')}
    - Skills: {details.get('skills', '')}
    - Additional Info: {details.get('additional_info', 'None')}

    Output Format — use these EXACT section headers in ALL CAPS:
    CONTACT INFORMATION
    PROFESSIONAL SUMMARY
    WORK EXPERIENCE
    EDUCATION
    SKILLS

    Rules:
    - Use strong action verbs (managed, built, led, developed)
    - Add measurable results where possible (increased X by 30%)
    - Bullet points using "-" for each job duty
    - Do NOT invent fake data
    - Do NOT add any notes or comments after the resume ends
    - End resume after the SKILLS section, nothing else
    """
    return prompt


def get_cover_letter_prompt(details):
    prompt = f"""
    You are a professional cover letter writer.

    Write a 3-4 paragraph professional cover letter for:
    - Name: {details.get('name', '')}
    - Applying for: {details.get('job_role', '')}
    - Company: {details.get('company', 'the company')}
    - Key Skills: {details.get('skills', '')}
    - Experience: {details.get('work_experience', '')}

    Rules:
    - Professional and confident tone
    - Do NOT add notes or comments at end
    - End with: Sincerely, {details.get('name', 'Applicant')}
    """
    return prompt
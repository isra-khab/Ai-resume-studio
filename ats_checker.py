# ats_checker.py
# Checks resume against real ATS (Applicant Tracking System) rules
# No API needed — works with pure Python logic
# ATS systems used by: Google, Amazon, Microsoft, etc.

import re


# ============================================
# MAIN ATS CHECKER FUNCTION
# ============================================

def check_ats_score(resume_text, job_title=""):
    """
    Analyzes resume text against real ATS rules.
    
    Returns:
        score (int): 0-100 ATS compatibility score
        problems (list): List of issues found
        suggestions (list): List of fixes
        passed (list): List of things done well
    """

    score = 100  # Start perfect, deduct for problems
    problems = []
    suggestions = []
    passed = []

    text_lower = resume_text.lower()
    words = resume_text.split()
    word_count = len(words)


    # ============================================
    # CHECK 1 — RESUME LENGTH
    # ============================================
    if word_count < 150:
        score -= 20
        problems.append("❌ Resume is too short "
                       f"({word_count} words)")
        suggestions.append(
            "💡 Add more details to work experience. "
            "Aim for at least 300 words minimum."
        )
    elif word_count > 1000:
        score -= 10
        problems.append(f"⚠️ Resume might be too long "
                       f"({word_count} words)")
        suggestions.append(
            "💡 Keep resume to 400-700 words ideally. "
            "Remove irrelevant experience."
        )
    else:
        passed.append(f"✅ Good resume length ({word_count} words)")


    # ============================================
    # CHECK 2 — CONTACT INFORMATION
    # ============================================

    # Email check
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    if re.search(email_pattern, resume_text):
        passed.append("✅ Email address found")
    else:
        score -= 15
        problems.append("❌ No email address found")
        suggestions.append(
            "💡 Add your email at the top of resume. "
            "Example: yourname@gmail.com"
        )

    # Phone check
    phone_pattern = r'[\+]?[\d\s\-\(\)]{10,15}'
    if re.search(phone_pattern, resume_text):
        passed.append("✅ Phone number found")
    else:
        score -= 10
        problems.append("❌ No phone number found")
        suggestions.append(
            "💡 Add your phone number. "
            "Example: +92 300 1234567"
        )

    # LinkedIn check
    if "linkedin" in text_lower:
        passed.append("✅ LinkedIn profile mentioned")
    else:
        score -= 5
        problems.append("⚠️ No LinkedIn profile found")
        suggestions.append(
            "💡 Add your LinkedIn URL. "
            "Recruiters always check LinkedIn."
        )


    # ============================================
    # CHECK 3 — REQUIRED SECTIONS
    # ============================================

    sections = {
        "Work Experience": [
            "experience", "work history",
            "employment", "work experience",
            "professional experience"
        ],
        "Education": [
            "education", "degree", "university",
            "college", "bachelor", "master",
            "bs ", "ms ", "phd", "graduate"
        ],
        "Skills": [
            "skills", "technologies", "tools",
            "expertise", "competencies",
            "technical skills", "core skills"
        ],
        "Summary": [
            "summary", "objective", "profile",
            "about me", "professional summary",
            "career objective", "overview"
        ]
    }

    for section_name, keywords in sections.items():
        found = any(kw in text_lower for kw in keywords)
        if found:
            passed.append(f"✅ {section_name} section found")
        else:
            score -= 10
            problems.append(f"❌ Missing '{section_name}' section")
            suggestions.append(
                f"💡 Add a clear {section_name.upper()} "
                f"section with a visible heading."
            )


    # ============================================
    # CHECK 4 — ACTION VERBS
    # Strong action verbs that ATS and recruiters love
    # ============================================

    action_verbs = [
        "managed", "developed", "created", "built",
        "led", "designed", "implemented", "improved",
        "increased", "reduced", "achieved", "launched",
        "delivered", "drove", "executed", "established",
        "coordinated", "analyzed", "generated", "trained",
        "mentored", "supervised", "spearheaded", "optimized",
        "streamlined", "negotiated", "collaborated", "resolved"
    ]

    verbs_found = [v for v in action_verbs if v in text_lower]
    verb_count = len(verbs_found)

    if verb_count >= 5:
        passed.append(f"✅ Strong action verbs found ({verb_count})")
    elif verb_count >= 2:
        score -= 5
        problems.append(
            f"⚠️ Only {verb_count} action verbs found"
        )
        suggestions.append(
            "💡 Use more action verbs like: managed, "
            "developed, built, led, improved, achieved"
        )
    else:
        score -= 15
        problems.append("❌ Very few action verbs found")
        suggestions.append(
            "💡 Start each bullet point with a strong "
            "action verb. Example: 'Developed a Python "
            "app that increased efficiency by 30%'"
        )


    # ============================================
    # CHECK 5 — MEASURABLE RESULTS
    # ATS loves numbers — shows real impact
    # ============================================

    # Look for numbers, percentages, dollar amounts
    metrics_patterns = [
        r'\d+%',           # percentages (30%, 50%)
        r'\$[\d,]+',       # dollar amounts ($5000)
        r'\d+ years',      # years (3 years)
        r'\d+ months',     # months (6 months)
        r'team of \d+',    # team size
        r'\d+ people',     # people managed
        r'\d+ clients',    # clients served
        r'\d+ projects',   # projects completed
        r'increased.*\d+', # increased by number
        r'reduced.*\d+',   # reduced by number
    ]

    metrics_found = sum(
        1 for pattern in metrics_patterns
        if re.search(pattern, text_lower)
    )

    if metrics_found >= 3:
        passed.append(
            f"✅ Good measurable results ({metrics_found} found)"
        )
    elif metrics_found >= 1:
        score -= 5
        problems.append(
            f"⚠️ Only {metrics_found} measurable result found"
        )
        suggestions.append(
            "💡 Add more numbers to show impact. "
            "Example: 'Increased sales by 40%' or "
            "'Managed team of 8 developers'"
        )
    else:
        score -= 15
        problems.append("❌ No measurable results found")
        suggestions.append(
            "💡 Add specific numbers and percentages. "
            "Employers want to see your real impact, "
            "not just job duties."
        )


    # ============================================
    # CHECK 6 — JOB TITLE KEYWORDS
    # If user provided job title, check for keywords
    # ============================================

    if job_title:
        job_words = job_title.lower().split()
        job_words_found = [
            w for w in job_words
            if len(w) > 3 and w in text_lower
        ]

        if len(job_words_found) >= len(job_words) * 0.5:
            passed.append(
                f"✅ Job title keywords found in resume"
            )
        else:
            score -= 10
            problems.append(
                f"❌ Missing keywords for '{job_title}'"
            )
            suggestions.append(
                f"💡 Add the exact job title '{job_title}' "
                f"in your resume summary and experience. "
                f"ATS matches exact keywords!"
            )


    # ============================================
    # CHECK 7 — COMMON ATS FORMATTING ISSUES
    # ============================================

    # Check for special characters that break ATS
    bad_chars = ['|', '►', '●', '◄', '★', '☆', '♦']
    bad_found = [c for c in bad_chars if c in resume_text]

    if bad_found:
        score -= 5
        problems.append(
            f"⚠️ Special characters found: {' '.join(bad_found)}"
        )
        suggestions.append(
            "💡 Remove special characters like symbols "
            "and icons. Use plain bullet points (-) instead."
        )
    else:
        passed.append("✅ No problematic special characters")

    # Check for tables (ATS cannot read tables)
    if resume_text.count('\t') > 5:
        score -= 10
        problems.append("⚠️ Possible table formatting detected")
        suggestions.append(
            "💡 Avoid tables in your resume. "
            "ATS systems cannot read table content properly."
        )


    # ============================================
    # CHECK 8 — RESUME COMPLETENESS
    # ============================================

    completeness_score = 0
    completeness_items = []

    checks = {
        "Name at top": len(resume_text.split('\n')[0]) > 3,
        "Email present": bool(
            re.search(email_pattern, resume_text)
        ),
        "Work experience": any(
            kw in text_lower
            for kw in ["experience", "employment"]
        ),
        "Education": any(
            kw in text_lower
            for kw in ["education", "university", "degree"]
        ),
        "Skills listed": "skills" in text_lower,
        "Multiple jobs": text_lower.count("company") >= 1
                         or text_lower.count(" at ") >= 1
    }

    for item, result in checks.items():
        if result:
            completeness_score += 1
        else:
            completeness_items.append(item)

    if completeness_score >= 5:
        passed.append("✅ Resume appears complete")
    else:
        score -= 5
        if completeness_items:
            suggestions.append(
                f"💡 Consider adding: "
                f"{', '.join(completeness_items)}"
            )

    # Make sure score stays between 0 and 100
    score = max(0, min(100, score))

    return score, problems, suggestions, passed


# ============================================
# SCORE LABEL HELPER
# ============================================

def get_score_label(score):
    """Returns color and label based on score"""

    if score >= 85:
        return "🟢", "Excellent", "#38ef7d"
    elif score >= 70:
        return "🟡", "Good", "#f7971e"
    elif score >= 50:
        return "🟠", "Needs Work", "#f5576c"
    else:
        return "🔴", "Poor — Fix Urgently", "#e94560"
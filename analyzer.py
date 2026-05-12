# analyzer.py
# Connects to Groq AI and analyzes the resume
# Now with full error handling

import os
from groq import Groq
from dotenv import load_dotenv
from prompts import get_analysis_prompt
from error_handler import safe_groq_call  # ← Our new handler

load_dotenv()

def analyze_resume(resume_text, job_title):
    """
    Sends resume to Groq AI for analysis.
    
    Returns:
        (result, error) tuple
        - result: AI analysis text if successful
        - error: Error message if failed
    """

    # Get API key
    api_key = os.getenv("GROQ_API_KEY")

    # Connect to Groq
    client = Groq(api_key=api_key)

    # Get the analysis prompt
    prompt = get_analysis_prompt(resume_text, job_title)

    # ✅ Use safe call instead of direct call
    result, error = safe_groq_call(client, prompt)

    return result, error  # Return both — let app.py handle error
# error_handler.py
# Handles ALL errors from Groq API professionally
# Used by all files that call the AI

import streamlit as st
import time

# ============================================
# SAFE API CALL FUNCTION
# ============================================

def safe_groq_call(client, prompt, max_tokens=2000):
    """
    Safely calls Groq API with full error handling.
    
    Returns:
        (result, error) — one will always be None
        
    Example:
        result, error = safe_groq_call(client, prompt)
        if error:
            st.error(error)
        else:
            st.write(result)
    """

    try:
        # Make the API call
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=max_tokens
        )

        # Return the result text
        result = response.choices[0].message.content
        return result, None  # result=text, error=None

    except Exception as e:
        error_msg = str(e).lower()

        # ---- Rate Limit Error ----
        if "rate_limit" in error_msg or "429" in error_msg:
            return None, """
            ⏱️ **Too Many Requests!**
            
            You've hit the free API limit.
            
            **What to do:**
            - Wait 1 minute and try again
            - Or wait till midnight for daily limit reset
            
            *This is a free service limit — not a bug.*
            """

        # ---- Invalid API Key ----
        elif "api_key" in error_msg or "401" in error_msg \
             or "authentication" in error_msg:
            return None, """
            🔑 **API Key Problem!**
            
            Your Groq API key is missing or invalid.
            
            **How to fix:**
            1. Go to console.groq.com
            2. Create a new API key
            3. Open your `.env` file
            4. Replace the old key with new one
            5. Restart the app
            """

        # ---- Model Not Found ----
        elif "model" in error_msg and \
             ("not found" in error_msg or "decommissioned" in error_msg):
            return None, """
            🤖 **AI Model Unavailable!**
            
            The AI model has been updated by Groq.
            
            **How to fix:**
            1. Go to console.groq.com/docs/models
            2. Find the latest available model
            3. Update model name in analyzer.py 
               and builder_page.py
            """

        # ---- No Internet / Connection Error ----
        elif "connection" in error_msg or \
             "network" in error_msg or \
             "timeout" in error_msg:
            return None, """
            🌐 **Connection Problem!**
            
            Cannot reach the AI server.
            
            **What to do:**
            - Check your internet connection
            - Try again in a few seconds
            - If problem continues, Groq might be 
              temporarily down
            """

        # ---- Context Too Long ----
        elif "context" in error_msg or \
             "token" in error_msg and "limit" in error_msg:
            return None, """
            📄 **Resume Too Long!**
            
            Your resume has too much text for AI to process.
            
            **What to do:**
            - Shorten your work experience descriptions
            - Keep resume under 2 pages worth of text
            - Remove unnecessary details
            """

        # ---- Server Error from Groq ----
        elif "500" in error_msg or "502" in error_msg \
             or "503" in error_msg:
            return None, """
            🔧 **Groq Server Problem!**
            
            The AI service is temporarily down.
            
            **What to do:**
            - Wait 2-3 minutes
            - Check status.groq.com for updates
            - Try again shortly
            """

        # ---- Unknown Error ----
        else:
            return None, f"""
            ❌ **Something Went Wrong!**
            
            An unexpected error occurred.
            
            **What to do:**
            - Try again in a moment
            - If it keeps happening, restart the app
            
            *Technical details: {str(e)[:150]}*
            """


# ============================================
# RATE LIMITER FUNCTION
# ============================================

def check_rate_limit(max_requests=5, window_seconds=60):
    """
    Prevents users from spamming the AI API.
    
    Allows max 5 requests per 60 seconds per session.
    
    Returns:
        True  = request allowed
        False = too many requests, slow down
    """

    current_time = time.time()

    # Create tracking list if first request
    if 'request_times' not in st.session_state:
        st.session_state['request_times'] = []

    # Remove old requests outside the time window
    st.session_state['request_times'] = [
        t for t in st.session_state['request_times']
        if current_time - t < window_seconds
    ]

    # Check if limit is reached
    if len(st.session_state['request_times']) >= max_requests:
        # Calculate wait time
        oldest = st.session_state['request_times'][0]
        wait_seconds = int(window_seconds - (current_time - oldest))
        
        st.error(f"""
        ⏱️ **Slow Down!**
        
        You've made {max_requests} requests in 
        the last minute.
        
        Please wait **{wait_seconds} seconds** 
        before trying again.
        
        *This protects the free AI service for everyone.*
        """)
        return False

    # Record this request
    st.session_state['request_times'].append(current_time)
    return True  # Allow request


# ============================================
# CONNECTION CHECKER
# ============================================

def check_api_key_exists():
    """
    Checks if API key is set in .env file.
    Shows friendly warning if missing.
    
    Returns:
        True  = API key exists
        False = API key missing
    """
    import os
    from dotenv import load_dotenv
    load_dotenv()

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        st.error("""
        🔑 **API Key Missing!**
        
        Your Groq API key is not set.
        
        **How to fix:**
        1. Create a file called `.env` in your 
           project folder
        2. Add this line inside it:
           `GROQ_API_KEY=your_key_here`
        3. Get your free key from: console.groq.com
        4. Restart the app
        """)
        return False

    if not api_key.startswith("gsk_"):
        st.warning("""
        ⚠️ **API Key Looks Wrong!**
        
        Groq API keys should start with 'gsk_'
        
        **How to fix:**
        1. Go to console.groq.com
        2. Copy your API key again carefully
        3. Update your `.env` file
        """)
        return False

    return True  # Key exists and looks correct
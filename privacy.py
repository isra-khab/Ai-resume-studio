# privacy.py
# Handles all privacy-related features
# Data notice, session cleanup, safe storage

import streamlit as st
import time


# ============================================
# PRIVACY NOTICE BANNER
# ============================================

def show_privacy_notice():
    """
    Shows a clean privacy notice to users.
    Only shows once per session — not every page.
    """

    # Only show once per session
    if 'privacy_accepted' not in st.session_state:

        st.markdown("""
            <div style="
                background: linear-gradient(135deg, #1a1a2e, #16213e);
                border: 1px solid #6c63ff;
                border-radius: 15px;
                padding: 20px;
                margin-bottom: 20px;
            ">
                <h4 style="color: #6c63ff; margin:0 0 10px 0;">
                    🔒 Your Privacy Is Protected
                </h4>
                <p style="color: #e0e0ff; margin: 5px 0;">
                    ✅ Your resume data is <b>NOT stored</b> 
                    on any server
                </p>
                <p style="color: #e0e0ff; margin: 5px 0;">
                    ✅ All data exists only in your 
                    <b>browser session</b>
                </p>
                <p style="color: #e0e0ff; margin: 5px 0;">
                    ✅ Data is <b>automatically deleted</b> 
                    when you close the browser
                </p>
                <p style="color: #e0e0ff; margin: 5px 0;">
                    ✅ We <b>never share</b> your information 
                    with third parties
                </p>
                <p style="color: #a0a0c0; margin: 10px 0 0 0;
                          font-size: 0.85em;">
                    ⚡ Your data is sent to Groq AI only 
                    to generate your resume — nothing else.
                    <a href="https://groq.com/privacy-policy" 
                       style="color: #6c63ff;">
                       Groq Privacy Policy
                    </a>
                </p>
            </div>
        """, unsafe_allow_html=True)

        # Accept button
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("✅ I Understand — Continue"):
                st.session_state['privacy_accepted'] = True
                st.rerun()

        # Stop page from loading until accepted
        st.stop()


# ============================================
# SESSION DATA MANAGER
# ============================================

def save_to_session(key, value):
    """
    Safely saves data to session state.
    Never saves to disk — memory only.
    
    Example:
        save_to_session('resume', resume_text)
    """
    st.session_state[key] = value
    # Add timestamp for tracking
    st.session_state[f'{key}_saved_at'] = time.time()


def get_from_session(key):
    """
    Gets data from session state safely.
    Returns None if not found.
    
    Example:
        resume = get_from_session('resume')
    """
    return st.session_state.get(key, None)


def clear_session_data():
    """
    Clears all sensitive data from session.
    User can click a button to manually clear.
    """
    # Keys that contain sensitive data
    sensitive_keys = [
        'resume_text',
        'edited_resume',
        'user_details',
        'cover_letter',
        'request_times',
        'privacy_accepted'
    ]

    # Remove each sensitive key
    for key in sensitive_keys:
        if key in st.session_state:
            del st.session_state[key]


def show_clear_data_button():
    """
    Shows a button for users to manually 
    clear all their data from session.
    """
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 🔒 Privacy")

    if st.sidebar.button("🗑️ Clear My Data"):
        clear_session_data()
        st.sidebar.success("✅ All your data has been cleared!")
        st.rerun()

    # Show when data was last saved
    if 'resume_text_saved_at' in st.session_state:
        saved_time = st.session_state['resume_text_saved_at']
        minutes_ago = int((time.time() - saved_time) / 60)

        if minutes_ago < 1:
            st.sidebar.caption("💾 Resume in memory: just now")
        else:
            st.sidebar.caption(
                f"💾 Resume in memory: {minutes_ago} min ago"
            )


# ============================================
# DATA EXPIRY — AUTO CLEAR OLD DATA
# ============================================

def check_data_expiry(max_minutes=30):
    """
    Automatically clears session data after 
    30 minutes of inactivity.
    
    Protects user privacy automatically.
    """

    if 'session_start' not in st.session_state:
        # First visit — record start time
        st.session_state['session_start'] = time.time()
        return

    # Check how long session has been active
    elapsed = time.time() - st.session_state['session_start']
    elapsed_minutes = elapsed / 60

    if elapsed_minutes > max_minutes:
        # Session expired — clear sensitive data
        clear_session_data()
        st.session_state['session_start'] = time.time()

        st.info("""
        🔒 **Session Refreshed**
        
        For your privacy, your resume data has been 
        cleared after 30 minutes of activity.
        
        Please rebuild or re-upload your resume.
        """)
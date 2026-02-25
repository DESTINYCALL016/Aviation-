import streamlit as st

# --- SIMPLE CREDENTIALS ---
# Username: Admin
# Password: 123
USER_CREDENTIALS = {
    "Admin": "123"
}

def check_password(username, password):
    """Simple string comparison for dev phase"""
    if username in USER_CREDENTIALS:
        return password == USER_CREDENTIALS[username]
    return False

def login_ui():
    st.markdown(f"<h1 style='text-align: center; color: #001F3F;'>✈️ Airline Operations Intelligence</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center;'>Secure Stakeholder Login</p>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submit = st.form_submit_button("Authenticate", use_container_width=True)
            
            if submit:
                if check_password(username, password):
                    st.session_state['authenticated'] = True
                    st.session_state['username'] = username
                    st.rerun()
                else:
                    st.error("Invalid username or password. Please try again.")

def require_auth():
    if 'authenticated' not in st.session_state:
        st.session_state['authenticated'] = False
        
    if not st.session_state['authenticated']:
        login_ui()
        st.stop() 

def logout():
    st.session_state.clear() # Clears all session data to log out cleanly
    st.rerun()
import streamlit as st

# Χρησιμοποιείται για να απενεργοποιηθούν τα login/signup buttons.
def disable_button(tab: str):
    st.session_state.disable_button = True
    st.session_state.pending = True
    st.session_state.pending_tab = tab
    reset_message()

# Χρησιμοποιείται για να ενεργοποιηθούν τα login/signup buttons.
def enable_button():
    st.session_state.disable_button = False
    st.session_state.pending = False
    st.session_state.pending_tab = None
    
   
# Εμφανίζει το αποθηκευμένο μήνυμα από το session_state, 
# ανάλογα με τον τύπο του.
def display_message_login():
    if st.session_state.message_login:
        if st.session_state.message_type == "err":
            st.error(icon=":material/lock:", body=st.session_state.message_login)
        elif st.session_state.message_type == "info":
            st.info(icon=":material/info:", body=st.session_state.message_login)
        elif st.session_state.message_type == "suc":
            st.success(icon=":material/check_circle:", body=st.session_state.message_login)

def display_message_signup():
    if st.session_state.message_signup:
        if st.session_state.message_type == "err":
            st.error(icon=":material/lock:", body=st.session_state.message_signup)
        elif st.session_state.message_type == "info":
            st.info(icon=":material/info:", body=st.session_state.message_signup)
        elif st.session_state.message_type == "suc":
            st.success(icon=":material/check_circle:", body=st.session_state.message_signup)
    



def reset_message():
    st.session_state.message_login = None
    st.session_state.message_signup = None
    st.session_state.message_type = None

# Εμφανίζεται όταν ο χρήστης πατάει τα login/signup buttons
def button_spinner():
    st.html("""
    
        <style>
            [data-testid="stMain"] button[kind="secondaryFormSubmit"]:disabled,
            [data-testid="stMain"] button[kind="secondary"]:disabled {
                position: relative;
            }

            [data-testid="stMain"] button[kind="secondaryFormSubmit"] span::after,
            [data-testid="stMain"] button[kind="secondary"] span::after {
                content: "";
                display: inline-block;
                border: 3px solid rgba(59, 130, 246, 0.15);
                border-top: 3px solid #3b82f6;
                border-radius: 50%;
                width: 22px;
                height: 22px;
                animation: spin 1.2s linear infinite;
                
                position:absolute;
            }
            @keyframes spin {
                0% { transform: rotate(0deg);}
                100% { transform: rotate(360deg);}
            }
            [data-testid="stMain"] button[kind="secondaryFormSubmit"] p,
            [data-testid="stMain"] button[kind="secondary"] p {
                opacity: 0;
            }
        </style>
    """)
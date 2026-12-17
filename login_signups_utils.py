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
    

# Handler για τα μηνύματα
def show_message(message, type, category, stop:bool):
    st.session_state.message_type = type
    
    if category == "signup":
        st.session_state.message_signup = message
        display_message_signup()
    else:
        st.session_state.message_login = message
        display_message_login()
    if stop:
        st.stop()

def reset_message():
    st.session_state.message_login = None
    st.session_state.message_signup = None
    st.session_state.message_type = None
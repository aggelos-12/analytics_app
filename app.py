import streamlit as st
from token_storage import load_token, delete_token
from api_client import api_call, validate_token
import requests

# Αντιπρωσοπεύει το login/signup page
def login_signup_page():
    return st.Page("login_signup.py")

# Αντιπρωσοπεύει το dashboard page
def dashboard_page():
    return st.Page("streamlit_app.py")

# Κάνει render την σελίδα
def run_page(page: st.Page):
    page = st.navigation([page])
    page.run()

# Xρησιμοποιείτε για να ελέγχεται αν ο χρήστης ειναι authenticated,
# εαν ναί :  κάνει render το Dashboard
# εαν όχι :  κάνει render το login/signup
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

# Xρησιμοποιείτε για να μην τρέχει κάθε φορά η load_token
# ελαχιστοποιεί τα άσκοπα calls
if "first_run" not in st.session_state:
    st.session_state.first_run = True


if st.session_state.authenticated == False:
    if st.session_state.first_run == True:
        token = load_token()
        st.session_state.first_run = False
    else:
        token = None
    # Eλέγχω αν υπάρχει ήδη κάποιο token απο προηγούμενο login session
    if token is not None:
        
        # Eλέγχω το token
        request, ex = validate_token(token)
        
        # Connection ή Τimeout περίπτωση ή οποιαδήποτε άλλο exception
        if isinstance(ex, requests.exceptions.RequestException):
            run_page(login_signup_page())
        # User not found, Forbidden User, Invalid authentication credentials περιπτώσεις
        elif request.status_code in (401, 403, 404):
            delete_token()
            run_page(login_signup_page())
        elif request.status_code == 200:
            # To token είναι valid, redirect στο dashboard
            st.session_state.authenticated = True
            # Αποθηκεύω το username και το email  το χρήστη
            st.session_state.username = (request.json().get("username", ""))
            st.session_state.email = (request.json().get("email", ""))
            #st.write(st.session_state.username)
            #st.stop()
            run_page(dashboard_page())
        else:
            run_page(login_signup_page())
    else:
        run_page(login_signup_page())
else:
    st.session_state.first_run = False
    
    run_page(dashboard_page())
        
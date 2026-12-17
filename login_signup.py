import streamlit as st
import requests
import time
import re
from api_client import api_call, validate_token
import token_storage
from pathlib import Path
import login_signups_utils
import login_signups_utils as ls_utils

# Χρησιμοπιείτε για να μήν είναι clickable το κουμπί
# όσο τρέχει ένα request
if "disable_button" not in st.session_state:
    st.session_state.disable_button = False

if "pending" not in st.session_state:
    st.session_state.pending = False

# Διαφοροποιεί ποιό case θα τρέχει σε κάθε rerun
if "pending_tab" not in st.session_state:
    st.session_state.pending_tab = None

# Αποθηκεύουν το μήνυμα που εμφανίζεται σε
# οποιαδήποτε περίπτωηση στο Login/signup form
if "message_login" not in st.session_state:
    st.session_state.message_login = None

if "message_signup" not in st.session_state:
    st.session_state.message_signup = None

# Αποθηκεύει το τύπο μηνύματος που εμφανίζεται σε
# οποιαδήποτε περίπτωηση στο Login/signup form
if "message_type" not in st.session_state:
    st.session_state.message_type = None 


# Liquid glass εξατομίκευση για τα text inputs
st.markdown("""
    <style>
        div[data-testid="stTextInputRootElement"] {
            background-color: rgba(15, 18, 25, 0.6) !important;
            border: none !important;
            border-radius: 12px !important;
            box-shadow:
                inset 0 0 0 1px rgba(255, 255, 255, 0.1),
                inset 1px 1px 0 rgba(255, 255, 255, 0.1),
                inset 0 0 5px rgba(255, 255, 255, 0.2),
                0 4px 16px rgba(0, 0, 0, 0.3) !important;
        }
    </style>
""",unsafe_allow_html=True)

# Login/signup button animations και font edit
st.markdown("""
    <style>
        [data-testid="stMain"] button[kind="secondary"], [data-testid="stMain"] button[kind="secondaryFormSubmit"]{
            background-color: rgba(15, 18, 25, 0.6) !important;
            border: none !important;
            border-radius: 12px !important;
            box-shadow:
                inset 0 0 0 1px rgba(255, 255, 255, 0.1),
                inset 1px 1px 0 rgba(255, 255, 255, 0.1),
                inset 0 0 5px rgba(255, 255, 255, 0.2),
                0 4px 16px rgba(0, 0, 0, 0.3) !important;
       
        }
        [data-testid="stMain"] button[kind="secondary"]:hover, [data-testid="stMain"] button[kind="secondaryFormSubmit"]:hover {
            
            box-shadow: 0 0 30px #14202E;
            background-color: transparent !important;
        }

        [data-testid="stMain"] button[kind="secondary"]:active, [data-testid="stMain"] button[kind="secondaryFormSubmit"]:active {
            transform: translateY(1.8px);
            background-color: red !important;
            box-shadow: 0 0 30px #14202E;
            background-color: transparent !important;
            
        }

        [data-testid="stTextInput"] p{
            font-size: 0.88rem !important;
            font-family: 'Plus Jakarta Sans', sans-serif;
            
        }

        

    </style>
""",unsafe_allow_html=True)

#st.markdown("""
#    <style>
#
#        [data-testid="stMain"] button[kind="secondary"] p::after,
#        [data-testid="stMain"] button[kind="secondaryFormSubmit"] p::after {
#            content: "";
#            display: inline-block;
#            border: 3px solid rgba(59, 130, 246, 0.15);
#            border-top: 3px solid #3b82f6;
#            border-radius: 50%;
#            width: 16px;
#            height: 16px;
#            animation: spin 1.2s linear infinite;
#            box-shadow:  0 0 2.5px white;
#        }
#
#        @keyframes spin {
#            0% { transform: rotate(0deg);}
#            100% { transform: rotate(360deg);}
#        }
#    </style>
#""",unsafe_allow_html=True)

# Grid layout
st.markdown("""

    <style>
    
        [data-testid="stMain"] {
            
            background-size: 100% 100%, 100px 100px, 100px 100px;
            background-image: 
                radial-gradient(ellipse at center, #020203 15%, transparent 85%),
                linear-gradient(to right, rgba(38, 71, 110, 0.5) 1px, transparent 3px),
                linear-gradient(to top, rgba(38, 71, 110, 0.5) 1px, transparent 3px);
            background-position: left right, 0 0, 0 0;
            background-repeat: no-repeat, repeat, repeat;
        }
    </style>
""",unsafe_allow_html=True)


# Κάνω hide to eye icon toy edge browser
st.markdown(
    """
    <style>
    input::-ms-reveal,
    input::-ms-clear {
        display: none;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# Εξατομίκεση μέγεθους main container
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');
    div.block-container {
        max-width: 600px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# login/signups diagnostics μηνύματα
st.markdown("""
    <style>
        /* error μήνυμα εξατομίκευση */
        div[data-testid="stAlertContainer"]:has(div[data-testid="stAlertContentError"]) {
            border: 1.5px solid  #30333D !important;
            background-color: #181C24 !important;
            
        }
        /* εξατομίκευση fonts */
        [data-testid="stAlert"] p {
            color: white !important;
            font-size: 14px;
            font-weight: 400;
            font-family: 'Plus Jakarta Sans', sans-serif;
        }

        /* success μήνυμα εξατομίκευση */
        div[data-testid="stAlertContainer"]:has(div[data-testid="stAlertContentSuccess"]) {
            font-color: #2DA666 !important;
            border: 1.5px solid  #30333D !important;
            background-color: #181C24 !important;
        }

        /* info μήνυμα εξατομίκευση */
        div[data-testid="stAlertContainer"]:has(div[data-testid="stAlertContentInfo"]) {
            font-color: #2DA666 !important;
            border: 1.5px solid  #30333D !important;
            background-color: #181C24 !important;
        }
    </style>
    """, unsafe_allow_html=True)

# liquid glass εξατομίκευση για τo βασικό container      
st.markdown("""
    
    <style>
        
        .st-key-login-signup-container { 
            border: 1px solid rgba(255, 255, 255, 0.15) !important;
            background: rgba(255, 255, 255, 0.025) !important;
            backdrop-filter: blur(3px) url(#lg-filter) blur(6px) saturate(1.5) brightness(1.1);
            -webkit-backdrop-filter: blur(24px) saturate(1.8) brightness(1.15) contrast(1.05);
            box-shadow:
                inset 0 1px 2px rgba(255, 255, 255, 0.12),
                inset 0 -1px 2px rgba(255, 255, 255, 0.04),
                0 4px 12px rgba(0, 0, 0, 0.2);
        }
    </style>
""", unsafe_allow_html=True)

    

with st.container(border=True, key="login-signup-container", width=500):
    # Logo
    with st.container(border=False):
        st.markdown("""
                <div class="app-brand" style="display: flex; flex-direction: column; align-items: center; justify-content: center;gap: 10px;">
                    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 40" width="64" height="64" fill="none">
                        <defs>
                        <linearGradient id="bgGrad" x1="0" y1="0" x2="40" y2="40" gradientUnits="userSpaceOnUse">
                            <stop offset="0%" stop-color="#1A212B" />
                            <stop offset="100%" stop-color="#0E1117" />
                        </linearGradient>
                        <linearGradient id="barGrad" x1="0" y1="30" x2="0" y2="10" gradientUnits="userSpaceOnUse">
                            <stop offset="0%" stop-color="#1E5288" />
                            <stop offset="100%" stop-color="#4A90E2" />
                        </linearGradient>
                        </defs>
                        <!-- Rounded Badge Container -->
                        <rect x="1" y="1" width="38" height="38" rx="9" fill="url(#bgGrad)" stroke="#2A3342" stroke-width="1.5" />
                        <!-- Centered Ascending Analytics Bars -->
                        <rect x="10.5" y="21" width="4.5" height="9" rx="1.5" fill="url(#barGrad)" opacity="0.55" />
                        <rect x="17.75" y="15.5" width="4.5" height="14.5" rx="1.5" fill="url(#barGrad)" opacity="0.8" />
                        <rect x="25" y="10" width="4.5" height="20" rx="1.5" fill="url(#barGrad)" />
                    </svg>
                    <div style="color: #FFFFFF; font-family: 'Plus Jakarta Sans', sans-serif; font-weight: 700; font-size: 20px; height: 2.3rem;">Analytics App</div>
                    <span class="description-text">Access your personal dashboard</span>
                </div>
                
                <style>
                    .logo-container {
                        display:flex;
                        height: 45px;
                        width: 100%;
                        gap: 20px;
                        overflow: hidden;
                        margin-bottom: 1.2rem;   
                    }
                    
                    .logo-icon-box { 
                        display:flex;
                        justify-content: center;
                        align-items: center;
                        height: 100%;
                        width: 20%;
                        border-radius: 22px;
                    }
        
                    .logo-icon {
                        width: 20px;
                        height: 20px;
                    }

                    .description-text{
                        background-image: linear-gradient(to left, #4082CD 20%, #C0C0C0  50%, #4082CD 80%);
                        color:transparent;
                        background-clip:text;
                        background-size:200%;
                        font-family: Plus Jakarta Sans, sans-serif; 
                        font-size: 16px;
                        animation: glow 3s linear infinite;
                        text-shadow: 0 0 10px rgba(64, 130, 205, 0.55);
                        
                    }

                    @Keyframes glow {
                        from{background-position:200%;}
                        to{background-position:0%;}
                    }
                    
                </style>
        
        """,unsafe_allow_html=True)


    
    tab1, tab2 = st.tabs(["Login", "Sign up"])

    # Animation για το login tab οταν γίνεται refreshed η σελίδα
    st.markdown("""
        <style>
            [data-testid="stTabs"]{ 
                animation: slidein 0.8s ease-out; 
            }
            @Keyframes slidein { 
                from {
                    opacity:0;
                    transform: translateY(20px);
                }
                to {
                    opacity: 1;
                    transform: translateY(0);
                }
            }
        </style>
    """,unsafe_allow_html=True)

    # Με τoν decorator st.fragment κάνει rerun μονο αυτή η function
    # oταν αλληλεπιδρά με τα στοιχεία της ο χρήστης, με αυτόν τον τρόπο
    # αλλάζει δυναμικά το χρώμα της λίστας με τα passwords requirements
    @st.fragment
    def user_input():
        # Κάνω hide τα instructions των text input
        st.markdown(
        """
            <style>
            /* Hides "Press Enter to apply" from text input elements */
            div[data-testid="InputInstructions"] {
                display: none !important;
                visibility: hidden !important;
            }
            </style>
        """,unsafe_allow_html=True)


        username = st.text_input("Username", help="Username can only contain lowercase letters and numbers", max_chars=25)
        email = st.text_input("Email", type="email", max_chars=254)
        pw1 = st.text_input("Password",type="password", max_chars=75)

        # password rules
        has_length = len(pw1) >= 8
        has_upper = any(char.isupper() for char in pw1)
        has_lower = any(char.islower() for char in pw1)
        has_number = any(char.isdigit() for char in pw1)
        has_special_char = any(not char.isalnum() for char in pw1)

        
        st.markdown(f"""
        - :{"green" if has_length else "grey"}[At least 8 characters]
        - :{"green" if has_upper else "grey"}[At least one uppercase letter]
        - :{"green" if has_lower else "grey"}[At least one lowercase letter]
        - :{"green" if has_number else "grey"}[At least one number]
        - :{"green" if has_special_char else "grey"}[At least one special character]""")


        password_rules = [has_length, has_upper, has_lower, has_number, has_special_char]


        pw2 = st.text_input("Confirm Password",type="password", max_chars=75)
        st.markdown("")
        sign_up_button = st.button("Sign up", width="stretch", type="secondary", on_click=ls_utils.disable_button, args=["signup"], disabled=st.session_state.disable_button)
        ls_utils.display_message_signup()
        if st.session_state.pending and st.session_state.pending_tab == "signup":
            
            # Username checks
            if not username.strip():
                st.session_state.message_signup = "Please enter a username to continue."
                st.session_state.message_type = "err"
                
            elif len(username) < 4:
                st.session_state.message_signup = "Username must be at least 4 characters long."
                st.session_state.message_type = "info"
                
            elif all(char.isdigit() for char in username):
                st.session_state.message_signup = "Username must contain letters and numbers."
                st.session_state.message_type = "info"
                
            elif not username.isalnum() or not username.islower():
                st.session_state.message_signup = "Username cannot contain special characters or spaces—use only lowercase letters (a–z) and numbers (0–9)."
                st.session_state.message_type = "info"
                
            elif not re.fullmatch(r"[a-z0-9]{4,25}", username):
                st.session_state.message_signup = "Please use only English letters (a–z)."
                st.session_state.message_type = "info"

            

            # Email check
            if email.strip() == "":
                st.session_state.message_signup = "Please enter an email to continue."
                st.session_state.message_type = "info"                
                ls_utils.enable_button()
                st.rerun()
                
            if all(password_rules):
                # Passwords match
                if pw2 == pw1:
                    r = api_call("POST", "https://fast-api-auth-fluw.onrender.com/register", json={"username": username, "email": email, "password": pw2})
                    st.markdown("""
                        <style>
                            [data-testid="stMain"] button[kind="secondary"]::after{
                                content: "";
                                display: inline-block;
                                border: 3px solid rgba(59, 130, 246, 0.15);
                                border-top: 3px solid #3b82f6;
                                border-radius: 50%;
                                width: 20px;
                                height: 20px;
                                animation: spin 1.2s linear infinite;
                                position: absolute;
                            }
                            @keyframes spin {
                                0% { transform: rotate(0deg);}
                                100% { transform: rotate(360deg);}
                            }
                            [data-testid="stMain"] button[kind="secondary"] p{
                                opacity: 0;
                            }
                        </style>
                    """,unsafe_allow_html=True)


                    if r == None:
                        st.error(icon=":material/lock:", body="Unexpected error.")
                        st.stop()
                    if r.status_code == 200:
                        # Αποθηκεύω το username και το email  το χρήστη
                        st.session_state.username = username
                        st.session_state.email = email
                        
                        st.session_state.message_signup = "Account created! Switch to the Login tab to sign in."
                        st.session_state.message_type = "suc"

                    elif r.status_code == 400:
                        st.session_state.message_signup = "Username/Email already registered."
                        st.session_state.message_type = "info"      
                        
                    else:
                        st.session_state.message_signup = "There was an error. Please contact admin."
                        st.session_state.message_type = "info"                           
                else:
                    st.session_state.message_signup = "Passwords do not match. Please try again."
                    st.session_state.message_type = "info"   
            else:
                st.session_state.message_signup = "Please make sure your password meets all requirements."
                st.session_state.message_type = "err"   
            ls_utils.enable_button()
            st.rerun()

        
            
        

    # ===============     LOGIN     ===============
    with tab1:
        
        with st.form("Login", border=False, enter_to_submit=False):
            user = st.text_input("Username/Email")
            pw = st.text_input("Password",type="password")
            st.markdown("")
            submit = st.form_submit_button("Login", width="stretch", type="secondary", on_click=ls_utils.disable_button, args=["login"],disabled=st.session_state.disable_button)
            ls_utils.display_message_login()
            
            if st.session_state.pending and st.session_state.pending_tab == "login":
                if user.strip() == "" or pw.strip() == "":
                    
                    st.session_state.message_login = "Please fill in your username and password"
                    st.session_state.message_type = "info"
                    ls_utils.enable_button()
                    st.rerun()
                    
                else:
                    d = {"username": user, "password": pw}
                    
                    r = api_call("POST","https://fast-api-auth-fluw.onrender.com/token", data=d)
                   

                    if r == None:
                        login_signups_utils.enable_button()
                        st.rerun()

                    if r.status_code == 200:
                        
                        access_token = r.json().get("access_token")
                        jwt_json = r.json()  
                        r = api_call("GET", "https://fast-api-auth-fluw.onrender.com/users/me", headers={"Authorization": f"Bearer {access_token}"})
                        
                        if r == None:
                            login_signups_utils.enable_button()
                            st.rerun()
                        if r.status_code == 200:
                            
                            # Αποθήκευσε το token τοπικά
                            token_storage.save_token(jwt_json)
                            # Αποθηκεύω το username και το email  το χρήστη
                            st.session_state.username = (r.json().get("username", ""))
                            st.session_state.email = (r.json().get("email", ""))

                            st.session_state.message_login = "Successfully logged in."
                            st.session_state.message_type = "suc"

                            login_signups_utils.display_message_login()
                            time.sleep(2)
                            st.session_state.authenticated = True

                            login_signups_utils.enable_button()
                            login_signups_utils.reset_message()
                            st.rerun()
                            
                            
                        else:
                            login_signups_utils.enable_button()
                            st.rerun()
                    else:
                        try:
                            error_msg = r.json().get("detail")
                        except ValueError:
                            error_msg = r.text or f"Login failed"
                           
                        st.session_state.message_login = error_msg
                        st.session_state.message_type = "err"
                        
                        login_signups_utils.enable_button()
                        st.rerun()
                        
                        
                       

        
            

    # ===============     SIGN UP     ===============
    with tab2:
        with st.container(border=False):
            user_input()
    
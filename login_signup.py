import streamlit as st
import requests
import re
from api_client import api_call


# Κάνω hide to eye icon toy edgr browser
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

st.markdown("""
    <style>
        /* error μήνυμα εξατομίκευση*/
        div[data-testid="stAlertContainer"]:has(div[data-testid="stAlertContentError"]) {
            border: 1.5px solid  #F36C63 !important;
        }

        /* success μήνυμα εξατομίκευση*/
        div[data-testid="stAlertContainer"]:has(div[data-testid="stAlertContentSuccess"]) {
            font-color: #2DA666 !important;
            border: 1.5px solid  #2DA666 !important;
        }
    </style>
    """, unsafe_allow_html=True)

        
    

with st.container(border=True):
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

    st.markdown("""
        <style>
            [data-testid="stTabs"]{ 
                animation: slidein 0.6s ease-out; 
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

        
        st.markdown(f"* :{"green" if has_length else "grey"}[At least 8 characters]")
        st.markdown(f"* :{"green" if has_upper else "grey"}[At least one uppercase letter]")
        st.markdown(f"* :{"green" if has_lower else "grey"}[At least one lowercase letter]")
        st.markdown(f"* :{"green" if has_number else "grey"}[At least one number]")
        st.markdown(f"* :{"green" if has_special_char else "grey"}[At least one special character]")


        password_rules = [has_length, has_upper, has_lower, has_number, has_special_char]


        pw2 = st.text_input("Confirm Password",type="password", max_chars=75)
        
        sign_up_button = st.button("Sign up", width="stretch")
        if sign_up_button:
            # Username checks
            if not username.strip():
                #display_message("error", "#3E2428", "Please enter a username to continue.", ":material/error:")
                st.error(icon=":material/error:", body="Please enter a username to continue.")
                st.stop()
                
            elif len(username) < 4:
                st.info(icon=":material/info:", body="Username must be at least 4 characters long.")
                st.stop()
                
            elif all(char.isdigit() for char in username):
                st.info(icon=":material/info:", body="Username must contain letters and numbers.")
                st.stop()
            
            elif not username.isalnum() or not username.islower():
                st.info(icon=":material/info:", body="Username cannot contain special characters or spaces—use only lowercase letters (a–z) and numbers (0–9).")
                st.stop()

            elif not re.fullmatch(r"[a-z0-9]{4,25}", username):
                st.error(icon=":material/error:", body="Please use only English letters (a–z)")
                st.stop()
                
            
            # Email check
            if email.strip() == "":
                st.error(icon=":material/error:", body="Please enter an email to continue.")
                st.stop()
                
            
            
            if all(password_rules):
                # Passwords match
                if pw2 == pw1:
                    r = api_call("POST", "http://127.0.0.1:8000/register", json={"username": username, "email": email, "password": pw2})

                    if r == None:
                        st.stop()
                    
                    if r.status_code == 200:
                        st.success(icon=":material/check_circle:", body="Account created! Switch to the Login tab to sign in.")
                    elif r.status_code == 400:
                        st.info(icon=":material/info:", body="Username/Email already registered.")
                        st.stop()
                    else:
                        st.info(icon=":material/support:", body="There was an error. Please contact admin.")
                        st.stop()
                else:
                    st.info(icon=":material/info:", body="Passwords do not match. Please try again.")
                    st.stop()
            else: 
                st.error(icon=":material/error:", body="Please make sure your password meets all requirements.")
                st.stop()

        
            
        

    # ===============     LOGIN     ===============
    with tab1:
        with st.form("Login", border=False, enter_to_submit=False):
            user = st.text_input("Username/Email")
            pw = st.text_input("Password",type="password")
            submit = st.form_submit_button("Login", width="stretch")
            if submit:
                if user.strip() == "" or pw.strip() == "":
                    st.info(icon=":material/info:", body="Please fill in your username and password.")
                else:
                    d = {"username": user, "password": pw}
                    
                    r = api_call("POST","http://127.0.0.1:8000/token", data=d)
                    if r == None:
                        st.stop()

                    if r.status_code == 200:
                        
                        access_token = r.json().get("access_token")    
                        r = api_call("GET", "http://127.0.0.1:8000/users/me", headers={"Authorization": f"Bearer {access_token}"})
                        
                        if r == None:
                            st.stop()
                        if r.status_code == 200:
                            st.success(icon=":material/check_circle:", body="Successfully logged in.")
                        else:
                        
                            st.write(r.text)
                    else:
                        st.error(icon=":material/error:", body=r.json().get("detail"))

        
            

    # ===============     SIGN UP     ===============
    with tab2:
        with st.container(border=False):
            user_input()
    
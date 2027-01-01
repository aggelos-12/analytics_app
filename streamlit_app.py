import streamlit as st
from datetime import datetime
import database
import utils
import plotly.express as px
import calendar
import pandas as pd
import time
import plotly.graph_objects as go
from datetime import timedelta
import loader
import os
from token_storage import delete_token

if not os.path.exists("database.db"):
    database.initialize_database()



st.set_page_config(page_title="My app", layout="wide")

# Με την μεταβλητή page δημιουργώ μια multipage εφαρμογή
# ανάλογα με την τιμή της τρέχω το αντίστοιχο function
# το οποίο αντιπρωσεύει ένα page

# το st.session_state κρατάει τα δεδομένα απο προηγούμενα interaction του
# χρήστη έτσι όταν γίνεται rerun ο κώδικας δεν μηδενίζονται τα δεδομένα
# ανταυτού κρατάνε το προηγούμενο state τους
if "page" not in st.session_state:
    st.session_state.page = "Dashboard"

if "cost_loss_view" not in st.session_state:
    st.session_state.cost_loss_view = "Costs"

# Χρησιμοποιώ το παρακάτω έτσι ώστε να μηδενίζω
# το Upload Button, στην περίπτωση όπου ο
# χρήστης θέλει να σβήσει τα δεδομένα ενός
# πίνακα ενω παράλληλα έχει κάνει upload ορισμένα
# αρχεία, υπάρχει ένας ατέρμονος βρόχος
# στον οποίο σβήνονται τα δεδομένα και αμέσως μετά
# ξαναπροστίθονται
if "upload_version" not in st.session_state:
    st.session_state.upload_version = 0

# Αποθηκεύω τα κατεβασμένα αρχεία σε ένα set
# έτσι ώστε να μην κατεβαίνουν παραπάνω απο μία
# φορά, λειτοργεί μόνο όταν ο χρήστης δεν κάνει
# refresh
if "processed_files" not in st.session_state:
    st.session_state.processed_files = set()


# Η παρακάτω μεταβλητή χρησιμοποιείτε ώστε να εμφανίζεται
# είτε ο πίνακας costs είτε ο πίνακας losses
# όταν είνα Τrue εμφανίζεται ο costs αντίθετα ο losses
if "show_costs" not in st.session_state:
    st.session_state.show_costs = True

if "upload_version_main_upload_container" not in st.session_state:
    st.session_state.upload_version_main_upload_container = 0

if "error_msg_for_conversions" not in st.session_state:
    st.session_state.error_msg_for_conversions = None

# Τώρινος χρόνος
current_year = datetime.now().year



# Αφαιρώ τα anchors από τους τίτλους και αφαρώ το default κενό
# που προσθέτει το streamlit στην κορυφή της σελίδας
st.markdown("""
    <style>
        
        .block-container, [data-testid="stMainBlockContainer"] {
            padding-top: 0 !important;
            padding-bottom: 0 !important;
        }
        
        
        [data-testid="stHeaderActionElements"] {
            display: none !important;
        }
        a.header-anchor {
            display: none !important;
        }


    </style>
""", unsafe_allow_html=True)


# Τροποποίηση των τίτλων
st.markdown("""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');
        h1 {
            font-family: Plus Jakarta Sans, sans-serif !important;
            font-weight: lighter !important;
        }

        h3 {
            font-family: Plus Jakarta Sans, sans-serif !important;
            letter-spacing: 0.01rem !important;
            font-weight: lighter !important;
            
        }

        
    </style>
""",unsafe_allow_html=True)


# Customize τα κουμπιά του UI (GLOBAL)
st.markdown(
    """
        <style>
            /* εμφάνιση κουμπιών */
            [data-testid="stMain"] button[kind="secondary"] {
                background: #151E2A !important;
                display: flex;
                justify-content: center;
                align-items: center;
                border-radius: 12px;
                padding: 10px 23px;
                border: 2px solid #434A54 !important;
                transition: all 1s;
                height: 1rem;
                white-space: pre;
            }

           

            /* hover effect */
            [data-testid="stMain"] button[kind="secondary"]:hover {
                border-color: transparent !important;
                background: 
                    linear-gradient(#0e1117, #0e1117) padding-box,
                    linear-gradient(135deg, #00d2ff 0%, #3a7bd5 40%, #a855f7 70%, #ec4899 100%) border-box !important;
                box-shadow: 0 0 5px rgba(168, 85, 247, 0.35); 
                color: #ffffff !important;
            
            }
    
        </style>
    """
,unsafe_allow_html=True)

# Customize pop up μηνύματα του UI (GLOBAL)
st.markdown(
"""
    
    <style>
        /* εμφάνιση pop up μηνύματος */ 
        [data-testid="stToast"]{
            background-color: #222222;
            border-radius: 25px;
            animation-name: fadeout;
            animation-duration: 8s;
            animation-fill-mode: forwards;
            font-weight: 100 !important;
           
            
        }
        [data-testid="stToast"] p {
            font-weight: 500 !important;
            
        }
        
       @keyframes fadeout { 
            from {opacity:100%}
            to {opacity:0%; visibility:hidden;}
       }

       
    </style>        
"""
,unsafe_allow_html=True)


# Customize upload button global
st.markdown(f"""
    <style>

        .st-key-upload-button-global-{st.session_state.upload_version} label{{
            display:none !important;
        }}

        /* εξατομίκεση button (section) */
        .st-key-upload-button-global-{st.session_state.upload_version} section{{
            background-color: transparent !important;
            display: flex !important;
            flex-direction: column !important;
            justify-content: flex-end !important;
            text-align:center;
           
        }}

        /* αφαίρεση instruction (200 MB etc) */
        [data-testid="stFileUploaderDropzoneInstructions"] {{
            display: none !important;
        }}

        /* εξατομίκεση κουμπιού */
        div.st-key-upload-button-global-{st.session_state.upload_version} [data-testid="stFileUploaderDropzone"] button {{ 
            background-color: #151E2A !important;
            box-shadow: none !important;             
        }}

        /* μέγεθος του upload icon */
        div.st-key-upload-button-global-{st.session_state.upload_version} [data-testid="stFileUploaderDropzone"] button *{{ 
            font-size: 20px;        
        }}
        
        /* εξατομίκεση κουμπιού σε state hover */
        div.st-key-upload-button-global-{st.session_state.upload_version} [data-testid="stFileUploaderDropzone"] button:hover {{
            color: white;
            background-color: #151E2A !important;    
        }}

        /* κάνων match το χρώμα του background με το background χρώμα της σελίδας */
        div[data-testid="stFileUploader"] section {{ 
            background:transparent !important;
        }}

        div[data-testid="stFileUploader"] {{ 
            display:flex !important;
            text-align:center !important;
            justify-content: center !important;
        }}

        
    </style>
""",unsafe_allow_html=True)

# Customize download button global
st.markdown("""
    <style>

          
        /* εξατομίκεση κουμπιού */
        div.stDownloadButton button[kind="secondary"] { 
            background-color: #151E2A !important;
            box-shadow: none !important;
            width: 3.1rem !important;
            height: 2.5rem !important;
            padding: 0 !important;  
        }

        /* μέγεθος του upload icon */
        div.stDownloadButton button[kind="secondary"] *{ 
            font-size: 20px;
                    
        }
        
       
        /* εξατομίκεση κουμπιού σε state hover */
        div.stDownloadButton button[kind="secondary"]:hover {
            color: white !important;
            background-color: #151E2A !important;    
        }


        /* εξατομίκεση κειμένου μέσα στο κουμπί σε state hover */
        div.stDownloadButton button[kind="secondary"]:hover div  {
            animation: textScaleDownload 0.2s forwards;
        }

        @Keyframes textScaleDownload { 
            from { 
                transform: scale(1)
            }
            to { 
                transform: scale(1.2)
            }
        }
        
    </style>
""",unsafe_allow_html=True)




# Customize download button τα οποία βρίσκονται στο sidebar
st.markdown("""
    <style>
        /* εμφάνιση κουμπιών */
        div.stDownloadButton button[kind="primary"] {
            background: #0E1117 !important;
            display: flex;
            justify-content: center;
            align-items: center;
            border-radius: 12px;
            padding: 10px 23px;
            border: 2px solid #434A54 !important;
            transition: all 1s;
            height: 1rem;
        }
        /* hover effect */
        div.stDownloadButton button[kind="primary"]:hover {
            border-color: transparent !important;
            background: 
                linear-gradient(#0e1117, #0e1117) padding-box,
                linear-gradient(135deg, #00d2ff 0%, #3a7bd5 40%, #a855f7 70%, #ec4899 100%) border-box !important;
            box-shadow: 0 0 5px rgba(168, 85, 247, 0.35); 
            color: #ffffff !important;
        
        }

       

        
        
    </style>
""",unsafe_allow_html=True)


# ================================================================



#                           SIDEBAR



# ================================================================




with st.sidebar:
    # Κάνω disable το resizing του sidebar
    st.markdown(
    """
    <style>
        /* 1. Lock the sidebar width so dragging cannot resize it */
        [data-testid="stSidebar"] {
            min-width: 250px !important;
            max-width: 250px !important;
            width: 250px !important;
        }


    </style>
    """,
    unsafe_allow_html=True,)
    
    
    st.markdown(
        """
            <style>
                /* εξατομίκευση sidebar */
                [data-testid="stSidebar"] {
                    background-color: #0E1117 !important;
                    border-right: 1px solid rgba(255, 255, 255, 0.08) !important;
                }
                /* hide collapse sidebar button */
                [data-testid="stSidebarCollapseButton"] {
                    display: none;
                }
                
                

                /* εξατομίκευση buttons */
                [data-testid="stSidebar"] div.stButton > button {
                    background-color: transparent !important;
                    color: #8E95A5 !important;
                    border: 1px solid transparent !important;
                    border-radius: 8px !important;
                    padding: 8px 12px !important;
                    font-weight: 500 !important;
                    font-size: 14px !important;
                    white-space: pre;
                
                }

                /*  wrapper για τα buttons ώστε να έχουν alignment στα αριστερά */
                [data-testid="stSidebar"] div.stButton > button > div {
                    display: flex !important;
                    justify-content: flex-start !important;
                }


                /* εξατομίκευση hover */
                [data-testid="stSidebar"] div.stButton > button[kind="secondary"]:hover {
                    background-color: rgba(255, 255, 255, 0.04) !important;
                    color: #E2E8F0 !important;
                    border-color: rgba(255, 255, 255, 0.05) !important;
                    transition: all 0.4s linear;
                }

                /* εξατομίκευση επιλεγμένου button  */
                [data-testid="stSidebar"] div.stButton > button[kind="primary"] {
                    background: linear-gradient(90deg, rgba(56, 189, 248, 0.08) 0%, rgba(30, 41, 59, 0.5) 100%) !important;
                    color: #FFFFFF !important;
                    border: 1px solid rgba(56, 189, 248, 0.15) !important;
                    border-left: 3.5px solid #0284C7 !important; /* Vivid Blue Accent */
                    font-weight: 600 !important;
                }

                
                .sidebar-nav-title {
                    font-size: 11px;
                    font-family: Plus Jakarta Sans, sans-serif;
                    font-weight: 700;
                    letter-spacing: 0.1em;
                    text-transform: uppercase;
                    color: #4B5563;
                    padding: 16px 10px 4px 10px;
                    margin: 0;
                    white-space: pre;
                }
            </style>
    """,unsafe_allow_html=True,)

  # Logo
    st.markdown("""
        <div class="app-brand" style="display: inline-flex; align-items: center; gap: 10px;">
            <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 40" width="32" height="32" fill="none">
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
            <span style="color: #FFFFFF; font-family: Plus Jakarta Sans, sans-serif; font-weight: 700; font-size: 16px;">Analytics App</span>
        </div>
        <hr>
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
            
        </style>

    """,unsafe_allow_html=True)

  
    def set_page(target):
        st.session_state.page = target

    def nav_item(label, icon_name, page_target):
        is_active = st.session_state.page == page_target
        st.button(
            label,
            icon=icon_name,
            use_container_width=True,
            type="primary" if is_active else "secondary",
            on_click=set_page,
            args=(page_target,)
        )
            

    # Dashboard , Costs & Losses navigation
    nav_item("Dashboard", ":material/dashboard:", "Dashboard")
    nav_item("Costs & Losses", ":material/trending_down:", "Costs&Losses")

    # FINANCIALS 
    st.markdown('<p class="sidebar-nav-title">FINANCIALS</p>', unsafe_allow_html=True)
    
    nav_item("Earnings", ":material/trending_up:", "Earnings")
    nav_item("Investments", ":material/finance:", "Investments")

    # Τemplates CSV list
    st.markdown('<p class="sidebar-nav-title">Templates</p>', unsafe_allow_html=True)
    st.markdown("""
        <style>
            /* customize τα donwload buttons για τα templates */
            .st-key-upload-container div[data-testid="stDownloadButton"] button {                       
                background-color: #1E2230 !important;          
                color: #E2E8F0 !important;                     
                border: 1px solid #23262B !important;
                border-radius: 8px !important;                 
            }
        </style>
        
    """, unsafe_allow_html=True)

    # selectbox στο οποίο ο χρήστης επιλέγει ποιό template θέλει να κατεβάσει
    template = st.selectbox(
        "Select template",
        options=["Earnings", "Pending Earnings", "Investments", "Costs", "Losses"],
        accept_new_options=False,
        key="template-selectbox",
        placeholder="Select template",
        index=None
        
    )


    # Ανάλογα με την επιλογή το selectbox, εμφανίζεται το αντίστοιχο κουμπί
    # ώστε να κατεβάσει ο χρήστης το αντίστοιχο CSV
    with st.container(key="download-button-container"):
        if template == "Earnings":
            st.download_button(
                label="Earnings",
                data=utils.download_csv("earnings").to_csv(index=False).encode("utf-8"),
                file_name="earnings.csv",
                mime="text/csv",
                icon=":material/download:",
                type="primary"
            )
            
        elif template == "Pending Earnings":
            st.download_button(
                label="Pending Earnings",
                data=utils.download_csv("pearnings").to_csv(index=False).encode("utf-8"),
                file_name="pending_earnings.csv",
                mime="text/csv",
                icon=":material/download:",
                type="primary" 
            )
        elif template == "Investments":
            st.download_button(
                label="Investments",
                data=utils.download_csv("investments").to_csv(index=False).encode("utf-8"),
                file_name="investments.csv",
                mime="text/csv",
                icon=":material/download:",
                type="primary" 
            )
        elif template == "Costs":
           
            st.download_button(
                label="Costs",
                data=utils.download_csv("costs").to_csv(index=False).encode("utf-8"),
                file_name="costs.csv",
                mime="text/csv",
                icon=":material/download:",
                type="primary" 
            )
        elif template == "Losses":
            st.download_button(
                label="Losses",
                data=utils.download_csv("losses").to_csv(index=False).encode("utf-8"),
                file_name="losses.csv",
                mime="text/csv",
                icon=":material/download:",
                type="primary" 
            )
    
    # Eξατομίκεση για το selectbox και τα download buttons
    st.markdown("""
        <style>
            .st-key-template-selectbox div[data-rac][role="group"] {
                border: 0.5px solid #23262B;
                background-color: #171A20;
            }
            .st-key-template-selectbox label { 
                display: none !important;
            }

            .st-key-download-button-container button { 
                background-color: #171A20;
                border: 0.5px solid #23262B;
            }


        </style>
    """, unsafe_allow_html=True)

   

    # Εξατομίκευση του logout button 
    st.markdown("""
        <style>
            .st-key-logout-button  { 
                border: 1.8px solid #34373C !important;
                border-radius: 10px !important;
                width:100%;
               
            
            }
            .st-key-logout-button div > button > div {
                padding-left: 55px;
                color: white !important;
            }
            .st-key-logout-button:hover { 
                box-shadow: none !important;
            }
            .st-key-logout-button:active { 
                transform: translateY(1.8px);
            }
        </style>
    """,unsafe_allow_html=True)

    # Εξατομίευση του user container 
    st.markdown("""
        <style>
            .st-key-footer-tab  { 
                position:absolute;
                bottom:15px;
                max-width: 90%;
                
                
            }
            /* Αλλάζω δναμικά την θέση του container ανάλογα με το ύψος της οθόνης
                το position: absolute περνάει πάνω από τα υπόλοιπα elements του sidebar.
                Οπότε με το media rule του αλλάζω τιμή ανάλογα με το ύψος οπότε δεν γίνονται
                clustered τα  elements.
            */
            @media (max-height: 800px){ 
                .st-key-footer-tab {
                    position:static;
                    
                }
            } 
        </style>
    """,unsafe_allow_html=True)
    
    with st.container(border=False,key="footer-tab"):
        
        
        # Εξατομίκευση bottom user credentials container
        st.markdown("""
            <style>
                .st-key-user-profile-contaniner { 
                    display: flex;
                    flex-direction: column;
                    overflow:hidden;     
                }
            </style>
        """, unsafe_allow_html=True)
        
        with st.container(border=False, height=50, key="user-profile-contaniner"):
            st.session_state.email = "test@email.com"
            email = st.session_state.email
            st.session_state.username = "test"
            username = st.session_state.username
            first_2_chars = username[:2].upper()
            
            st.markdown(f"""
                
                <div class="user-profile">
                    <div class="userprof-div">
                        <svg class="user-avatar" viewBox="0 0 40 40" width="40" height="40" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
                        <defs>
                            <!-- Darker smoked-glass body -->
                            <linearGradient id="liquid-glass-fill" x1="15%" y1="0%" x2="85%" y2="100%">
                            <stop offset="0%" stop-color="#1E293B" stop-opacity="0.65" />
                            <stop offset="45%" stop-color="#0F172A" stop-opacity="0.78" />
                            <stop offset="100%" stop-color="#060A12" stop-opacity="0.88" />
                            </linearGradient>
                            <!-- Specular rim light (slightly subtler so the circle feels darker) -->
                            <linearGradient id="liquid-glass-rim" x1="10%" y1="5%" x2="90%" y2="95%">
                            <stop offset="0%" stop-color="#ffffff" stop-opacity="0.55" />
                            <stop offset="35%" stop-color="#ffffff" stop-opacity="0.10" />
                            <stop offset="75%" stop-color="#4183CF" stop-opacity="0.08" />
                            <stop offset="100%" stop-color="#ffffff" stop-opacity="0.28" />
                            </linearGradient>
                            <!-- Toned-down top-edge glossy reflection -->
                            <radialGradient id="liquid-sheen" cx="35%" cy="18%" r="55%">
                            <stop offset="0%" stop-color="#ffffff" stop-opacity="0.25" />
                            <stop offset="100%" stop-color="#ffffff" stop-opacity="0" />
                            </radialGradient>
                            <!-- Soft glow on the user icon strokes -->
                            <filter id="glyph-glow" x="-20%" y="-20%" width="140%" height="140%">
                            <feDropShadow dx="0" dy="1" stdDeviation="1.2" flood-color="#4183CF" flood-opacity="0.55" />
                            </filter>
                        </defs>
                        <!-- Base glass circle with 1.25px specular border -->
                        <circle class="avatar-bg" cx="20" cy="20" r="19.25"
                                fill="url(#liquid-glass-fill)"
                                stroke="url(#liquid-glass-rim)"
                                stroke-width="1.25" />
                        <!-- Subtle inner curved gloss -->
                        <ellipse cx="18" cy="11" rx="11" ry="6.5" fill="url(#liquid-sheen)" />
                        <!-- User glyph -->
                        <g class="avatar-glyph" filter="url(#glyph-glow)">
                            <text x="20"
                                    y="20.5"
                                    text-anchor="middle"
                                    dominant-baseline="central"
                                    fill="#E8F3FF"
                                    font-family="system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif"
                                    font-size="14"
                                    font-weight="600"
                                    letter-spacing="0.5">
                                {first_2_chars}
                            </text>
                        </svg>
                    </div>
                    <div class="user-creds-container">
                        <span  style="font-weight:700;">{username}</span>
                        <span style="color:#8E95A5;">{email}</span>
                    </div>
                </div>
                <style>
                    /* εξατομίκευση div το οποίο περιέχει τα elements με τα credentials το χρήστη και το user icon */
                    .user-profile{{
                        display:flex;
                        align-items: center;
                        width:100%;
                        gap: 15px;
                        flex-direction: row;
                        font-size: 1rem;
                    }}
                    
                    .user-creds-container {{
                        display: flex;
                        flex-direction: column;
                        min-width: 0;
                    }}

                    .user-creds-container span{{
                        font-family: Plus Jakarta Sans, sans-serif;
                        font-size:1rem;
                        text-overflow: ellipsis;
                        overflow: hidden;
                        white-space: nowrap;
                    }}

                    /* εξατομίκευση user profile svg  */
                    .user-avatar {{
                        border-radius: 50%;
                        backdrop-filter: blur(14px) saturate(180%);
                        -webkit-backdrop-filter: blur(14px) saturate(180%);
                        box-shadow:
                          0 8px 20px rgba(10, 18, 30, 0.35),
                          inset 0 1px 1px rgba(255, 255, 255, 0.35);
                        transition: transform 0.25s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.25s ease;
                    }}

                    
                   
                </style>
            """, unsafe_allow_html=True)
            
        
     
        logout_button = st.button(icon=":material/logout:", label="Logout", key="logout-button", on_click=delete_token)
        
        if logout_button:
            st.session_state.authenticated = False
            st.rerun()

# upload button 
def upload_button():
    return st.file_uploader("", type="csv",  key=f"upload-button-global-{st.session_state.upload_version}", accept_multiple_files=True)

# Ανανέωνει την τιμή του upload button
# με αύτον τον τρόπο γίνεται reset.
# Έτσι διαγράφονται από το κουμπί
# τα αρχεία που έχουν ανεβεί
def increment_upload_button_key():
    st.session_state.upload_version += 1

# upload file container  
def upload_file_container(required_text):
# Customize το upload file div
    st.markdown("""
        <style>

            div[data-testid="stVerticalBlockBorderWrapper"] {
                background-color: #151D29;
                border: 1px solid rgba(41, 181, 232, 0.25);
                border-radius: 16px;
                padding: 24px;
                box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
            }
                
            .upload_icon {
                display: flex;
                justify-content: center;
                align-items: center;
                margin-bottom: 20px;
            }

            .card-title {
                color: #FFFFFF;
                font-size: 26px;
                font-weight: 700;
                text-align: center;
                margin-bottom: 10px;
                line-height: 1.3;
            }

            .card-subtitle {
                color: #9499B3;
                font-size: 14px;
                text-align: center;
                margin-bottom: 25px;
                line-height: 1.5;
            }

                
            
        </style>
    """,unsafe_allow_html=True,)


    _, center_col, _ = st.columns([1, 2, 1])

    with center_col:
        # μπλέ container
        with st.container(border=True, key="upload-container"):
                
            st.markdown(f"""
                <!-- μπλέ container το οποίο πειλαμβάνει όλα τα υπόλοιπα elements -->
                <div class="upload_icon">
                    <!-- upload file icon -->
                    <svg width="68" height="68" viewBox="0 0 24 24" fill="none" stroke="#A855F7" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="filter: drop-shadow(0px 0px 18px rgba(120, 119, 240, 0.5));">
                        <path d="M14 2H6C4.89543 2 4 2.89543 4 4V20C4 21.1046 4.89543 22 6 22H18C19.1046 22 20 21.1046 20 20V8L14 2Z" />
                        <polyline points="14 2 14 8 20 8" />
                        <path d="M12 18V12" />
                        <path d="M9 15L12 12L15 15" />
                    </svg>
                </div>
                <!-- Title div -->
                <div class="card-title">Welcome to Your Analytics Dashboard</div>
                <!-- Subheader div -->
                <div class="card-subtitle">
                    <span>To get started, please upload your data file (CSV) below.</span>
                    <p>({required_text})</p>
                    <p>Download a template to get started, fill in your figures, and upload the file.</p>
                </div>
            """,unsafe_allow_html=True,)
            st.markdown(f"""
                <style>

                /* εξατομίκευση μπλέ container */
                .st-key-upload-container {{
                    background-color: #151D29 !important;
                    display: flex;
                    border: 1px solid rgba(41, 181, 232, 0.3) !important;
                    border-radius: 16px !important;
                    padding: 24px !important;
                    justify-content: center;
                }}
                /* εξατόμικευση upload button */
                .st-key-upload_button_{st.session_state.upload_version} {{
                    justify-content: center !important;
                    align-items: center !important;
                             
                }}
                        
                .st-key-upload_button_{st.session_state.upload_version} label{{
                    display:none !important;
                }}

                .st-key-upload_button_{st.session_state.upload_version} section {{
                    background-color: #151D29 !important;           
                }}

                /* εξατόμικευση div στο οποίο περικλείετε το upload button */
                div.st-key-upload_button_{st.session_state.upload_version} {{ 
                    display:flex;
                    text-align:center;
                    justify-content: center;
                }}
                </style>
                    
            """,unsafe_allow_html=True,)

            # upload button
            uploaded_file = st.file_uploader("", type=["csv"], key=f"upload_button_{st.session_state.upload_version}", accept_multiple_files=True, on_change=st.rerun)
                
            for file in uploaded_file:
                dataframe = pd.read_csv(file)
                    
                # Για κάθε CSV το κάνω format με το module loader
                # ανάλογα με το text το οποίο επιστραφεί εμφανίζεται το αντίστοιχο μήνυμα
                result = loader.add_to_database(dataframe)
                # Περίπτωση όπου τα δεδομένα δεν είναι σωστά
                if result != "data has been added":
                    st.error(body=result)            
                else:
                    
                    st.success(f"{file.name} has been added successfully")

# Χρησιμοποιείτε για να κανει ο χρήστης upload αρχεία
def upload_container_for_individual_page():
    st.markdown("""
        <div class="main-data-import-info">
            <svg width="68" height="68" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
                <path d="M14 2H6C4.89543 2 4 2.89543 4 4V20C4 21.1046 4.89543 22 6 22H18C19.1046 22 20 21.1046 20 20V8L14 2Z" />
                <polyline points="14 2 14 8 20 8" />
                <path d="M12 18V12" />
                <path d="M9 15L12 12L15 15" />
            </svg>
            <!-- Title div -->
            <div class="card-title-data-import">Data Import</div>
            <!-- Subheader div -->
            <div class="card-subtitle-data-import">Upload files and log your entries instantly.</div>      
        </div>       
    """,unsafe_allow_html=True,)
            
    st.markdown("""
        <style>
       
            /* κάνω center το κείμενο και το icon */
            .main-data-import-info { 
                display:flex;
                flex-direction:column;
                align-items: center;
                justify-content: center;
                gap:1.20rem;
            }
            
            .card-title-data-import { 
                font-size: 26px;
                font-weight: bold;
                letter-spacing: 0.5px;
            }

            .card-subtitle-data-import{ 
                color: #909294;   
            }
        </style>
                    
    """,unsafe_allow_html=True,)
        
    # upload button
    uploaded_files = upload_button()
    for file in uploaded_files:
        file_identifier = (file.name, file.size, st.session_state.upload_version)
        if file_identifier not in st.session_state.processed_files:
            dataframe = pd.read_csv(file)
                
            # Για κάθε CSV το κάνω format με το module loader
            # ανάλογα με το text το οποίο επιστραφεί εμφανίζεται το αντίστοιχο μήνυμα
            result = loader.add_to_database(dataframe)
            # Περίπτωση όπου τα δεδομένα δεν είναι σωστά
            
            if result != "data has been added":
                st.error(body=result)            
            else:    
                st.session_state.processed_files.add(file_identifier)
                st.success(f"{file.name} added successfully")
                
        else:
            st.info("File has already been uploaded!")

    


# ================================================================



#                       DASHBOARD PAGE



# ================================================================



    
def render_dashboard():

    # Περίπτωση όπου οι πίνακες earnings και costs είναι κενοί
    if utils.get_earnings().empty or utils.get_losses_or_costs("costs").empty:
        upload_file_container("required Earnings and Costs CSVs")
                   
        # σταματάει το πρόγραμμα εδώ εφόσον δεν έχει τα απαρραίτητα δεδομένα
        # έτσι ώστε να εκτυπώσει τα charts και να υπολογίσει τα στατιστικά            
        st.stop()  
    
    
    st.title("Dashboard", anchor=None)
    
    today = datetime.today()
     
    # Δημιουργεί 5 στήλες (σαν containers) στα οποία χωρίζεται η οθόνη
    c1, c2, c3, c4 = st.columns(4)
    # Customize τα metrics τα οποία εμφανίζονται στο dashboard
    # !important βάζει σε προτεραίοτητα την συγκεκριμένη εντολή έναντι οποιαδήποτε άλλης
    # η οποία εφαρμόζεται σε αυτό το στοιχείο

    st.markdown("""
        <style>
            [data-testid="stMetricLabel"] p {
                font-size:15px !important;
                text-transform: capitalize;
                
            }
        </style>
        """
        , unsafe_allow_html=True)

    #st.markdown("""
    #    <style>
    #        
    #        [data-testid="stLayoutWrapper"] > [data-testid="stVerticalBlock"] {
    #            background-image: linear-gradient(to right, rgba(14, 17, 23, 0.7), rgba(42, 48, 60, 0.5)) !important;
    #            border: 1px solid #0E1117;
    #        }
    #    </style>
    #""",unsafe_allow_html=True)

    # METRICS
    with c1:
        with st.container(border=True, key="test"):
            st.metric(label = f"Gross profit {current_year}", value = f"{database.get_total_gross_profit_year(current_year):,.2f}€", delta=utils.calculate_percentage_difference_year_to_year(database.get_total_gross_profit_year), format="percent", delta_description="vs. last year")
    with c2:
        with st.container(border=True):
            st.metric(label = f"Net profit {current_year}", value = f"{database.get_total_net_profit_of_a_year(current_year):,.2f}€", delta=utils.calculate_percentage_difference_year_to_year(database.get_total_net_profit_of_a_year), delta_description="vs. last year", format="percent")
    with c3:
        with st.container(border=True):
            st.metric(label = f"Total Cost {current_year}", value = f"{database.get_total_costs_year(current_year):,.2f}€", format="percent", delta=utils.calculate_percentage_difference_year_to_year(database.get_total_costs_year), delta_description="vs. last year", delta_color="inverse")
    with c4:
        with st.container(border=True):
            st.metric(label = f"Total losses {current_year}", value = f"{database.get_total_losses_year(current_year):,.2f}€", format="percent", delta=utils.calculate_percentage_difference_year_to_year(database.get_total_losses_year), delta_description="vs. last year", delta_color="inverse")
        

    st.divider()     

        
                

    col1, col2 = st.columns(2)

    # Tα δεδομένα της παρακάτω εντολής είναι σε μορφή : [('.', '.'), ('.', '.'), ('.', '.')]
    gross_profit_for_each_month = database.get_gross_profits_each_month_of_a_year(current_year)
        
    # GROSS PROFIT IS 0 
    if not gross_profit_for_each_month:
        st.toast(body=" Gross profit for the current year is 0", icon="⚠️", duration="infinite")
        
        
        
    # Για να μετατρέψω την παραπάνω λίστα σε 2 μοναδικές λίστες αρκεί
    # να πάρω το πρώτο και δεύτερο στοιχείο από το κάθε tuple και να το προσθέσω σε 
    # κάθε λίστα αντίστοιχα
    # Για κάθε element ('.', '.') της λίστας πάρε το πρώτο στοιχείο του tuple
    # και εκχώρησε το στην λίστα months
    months = [calendar.month_abbr[int(element[0])] for element in gross_profit_for_each_month]#calendar.month_abbr μετατρέπει τα 01,02 σε jan, feb etc
    profit = [element[1] for element in gross_profit_for_each_month]
    profit = [f"{element:.2f}" for element in profit]
        

    total_costs_losses_each_month = database.get_cost_losses_each_month_of_a_year(current_year)
    months2 = [calendar.month_abbr[int(element[0])] for element in total_costs_losses_each_month]
    cost_losses = [element[1] for element in total_costs_losses_each_month]
    cost_losses = [f"{element:.2f}" for element in cost_losses]

    
    # COSTS & LOSSES ARE 0
    if not total_costs_losses_each_month:
        st.toast(body=" Costs&Losses for the current year are 0", icon="⚠️", duration="infinite")
        #st.stop()


    recent_transc, donutc = st.columns(2)

   

    df_10_recent_trans = pd.DataFrame(database.get_10_recent_transactions(), columns=["DATE", "DESCRIPTION", "CATEGORY", "AMOUNT"])
    
    with recent_transc:
        with st.container(border=True,  height=488):
            
            # not empty
            if gross_profit_for_each_month or not (df_10_recent_trans.empty):
                st.subheader(":material/wallet: Recent Transactions")
                st.dataframe(
                    df_10_recent_trans,
                    hide_index =True,
                    column_config={
                        "DATE" : st.column_config.DateColumn(format="localized"),
                        "AMOUNT": st.column_config.NumberColumn(format="%f€"),
                        "CATEGORY": st.column_config.MultiselectColumn(
                                        disabled=True,
                                        options=df_10_recent_trans["CATEGORY"].tolist(),
                                        color = ['#2563EB', '#0891B2', '#D93654', '#4F46E5', '#7C3AED', '#CF357E', '#3E4A5B'],
                                        
                                    ),
                    },

                )
            # empty
            else:
                st.markdown("""
            <div class="no-rec-trans-main">
                <div class="no-rec-trans-icon">
                    <svg
                        xmlns="http://www.w3.org/2000/svg"
                        viewBox="0 0 100 100"
                        width="64"
                        height="64"
                        fill="none"
                    >
                        <g
                            stroke="#38BDF8"
                            stroke-width="6"
                            stroke-linecap="round"
                            stroke-linejoin="round"
                        >
                            <rect x="21" y="12" width="58" height="76" rx="9" />
                            <line x1="35" y1="30" x2="65" y2="30" />
                            <line x1="35" y1="45" x2="58" y2="45" />
                            <line x1="35" y1="60" x2="50" y2="60" />
                        </g>
                    </svg>
                </div>
                <br>
                <h3 style="font-size: 22px;">No transaction data available</h3>
            </div>
        """, unsafe_allow_html=True)
                        

    

    # Pandas dataframe με μόνο τα κόστη του τωρινού μήνα summed ανα κατηγορία
    costs_for_current_month_df = utils.format_donut_chart_data(utils.get_costs_for_donut_chart())

    # Κατηγορίες
    labels = [element for element in costs_for_current_month_df['CATEGORY']]
    # Ποσά
    values = [element for element in costs_for_current_month_df['AMOUNT']]

    #  ----------    DONUT CHART EXPENSE BREAKDOWN    ----------
    with donutc:
        with st.container(border=True, height=488):
            if costs_for_current_month_df.empty:
                st.markdown(f"""
                    <div class="no-rec-trans-main">
                        <div class="no-rec-trans-icon">
                            <svg 
                                xmlns="http://www.w3.org/2000/svg" 
                                viewBox="0 0 100 100" 
                                width="64" 
                                height="64" 
                                fill="none"
                                style="overflow: visible;"
                            >
                                <!-- Card Outline & Details -->
                                <g stroke="#38BDF8" stroke-width="6.5" stroke-linecap="round" stroke-linejoin="round">
                                    <rect x="7" y="11" width="76" height="66" rx="13" />
                                    <line x1="7" y1="28" x2="83" y2="28" />
                                    <line x1="7" y1="41" x2="83" y2="41" />
                                    <line x1="17" y1="53" x2="31" y2="53" />
                                    <line x1="17" y1="63" x2="22" y2="63" />
                                </g>
                                <!-- Circular Badge Overlay -->
                                <circle cx="73" cy="74" r="23" fill="#2C3E50" />
                                <!-- Inner "X" Close Mark -->
                                <g stroke="#FFFFFF" stroke-width="6.5" stroke-linecap="round" stroke-linejoin="round">
                                    <line x1="64" y1="65" x2="82" y2="83" />
                                    <line x1="82" y1="65" x2="64" y2="83" />
                                </g>
                            </svg>
                        </div>
                        <br>
                        <h3 style="font-size: 22px;">There are no expenses in {today.strftime("%B")} {today.strftime("%Y")}</h3>
                    </div>
                """,unsafe_allow_html=True)
                st.markdown("""
                    <style>
                        .no-rec-trans-main { 
                            display:flex;
                            flex-direction:column;
                            justify-content: center;
                            align-items: center;
                            height: 100%;
                            min-height: 380px;
                            
                        }

                        .no-rec-trans-icon {
                            display:flex;
                            justify-content: center;
                            align-items: center; 
                            border-radius: 9999px;
                            background: rgba(41, 181, 232, 0.1);
                            border: 2px solid rgba(41, 181, 232, 0.25);
                            min-width: 90px;
                            max-width: 90px;
                            width: 90px;
                            aspect-ratio: 1/1;   
                        }

                        
                    </style>

                """,unsafe_allow_html=True)
            else:
                      
                fig = go.Figure(data=[go.Pie(labels=labels, values=values, hole=.7, name="Total costs for current month")])
                fig.update_layout(height=394)

                colors = ['#2563EB', '#0891B2', '#D93654', '#4F46E5', '#7C3AED', '#CF357E', '#3E4A5B']

                fig.update_traces(
                    marker=dict(colors=colors, line=dict(color='#141C28', width=4)), rotation=90, textfont_size=15,
                    hovertemplate="<b>%{label}</b><br>Amount: %{value:,.2f}€<extra></extra>")

                fig.update_layout(legend=dict(
                    bgcolor='#141C28',
                    bordercolor='#2E3B4E',
                    borderwidth=2,

                            
                    font_size=15,
                    itemwidth=40,
                    itemsizing="constant",
                        
                    title="Category Breakdown <br>",
                    title_font_size=19,
                    title_side="top center",
                    y=0.5),
                    hoverlabel=dict(
                        bgcolor="#292A33",
                        bordercolor="white",
                        font_size=16,
                        font_family='Inter, -apple-system, BlinkMacSystemFont, Segoe UI, Roboto, sans-serif',
                        
                            
                    ),
                    margin=dict(t=20),
                    autosize=True,
                )
                st.subheader("Expense Breakdown")
                    

                    
                
                fig.update_layout(

                    # Add annotations in the center of the donut pies.
                    annotations=[
                        # Annotation 1: Header label
                        dict(
                            text=f"""<span style="font-size:1.4rem; color:#94A3B8;">{today.strftime("%b")} {today.strftime("%Y")}</span>""",
                            x=0.5,
                            y=0.55,
                            font=dict(size=15, color="#94A3B8"),
                            showarrow=False,
                            xanchor="center"
                        ),
                        # Annotation 2: Amount in euros
                        dict(
                            text=f"""<span style="font-size:1.5rem; color:white; font-family:Arial;">{costs_for_current_month_df['AMOUNT'].sum()}€</span>""",
                            x=0.5,
                            y=0.47,
                            
                            showarrow=False,
                            xanchor="center"
                        )
                    ]
                )
                st.plotly_chart(fig)    

    
    

    #  ----------    BAR CHART GROSS PROFITS ΚΑΙ COSTS & LOSESS    ----------
    
    with st.container(border=True):

        if profit:
            fig = go.Figure()
            
            fig.add_trace(go.Bar(
                y=profit,
                x=months,
                name='Gross Profit',
                marker=dict(
                    color='#0E1F1F',
                    line=dict(color="#10B981", width=1.5)
                    
                ),
                
                hovertemplate="<b>Gross Profits</b><br>Month: %{x}<br>Amount: %{y}<extra></extra>"
        
            ))
            
            fig.add_trace(go.Bar(
                y=cost_losses,
                x=months2,
                name='Costs & Losses',
                
                marker=dict(
                    color='#212628',
                    line=dict(color="#FB7185", width=1.5)
                    
                ),
                hovertemplate="<b>Costs & Losses</b><br>Month: %{x}<br>Amount: %{y}<extra></extra>"
            ))
            
            # gross profit κείμενο κάτω από το bar chart
            fig.add_annotation(
                x=0.2,
                y=-0.38,
                text="""<span style="color:#10B981; font-size:1.2rem;">●</span>  <span style="font-size:1.35rem;">Total Gross Profit: </span>""",
                showarrow=False,
                xanchor="left", yanchor="bottom",
                xref="paper", yref="paper",
                font=dict(
                    color="#A3ABBC"),
                
            )
        
            fig.add_annotation(
                x=0.35,
                y=-0.38,
                text=f"""<span style="font-size:1.35rem;">{database.get_total_gross_profit_year(current_year)}€</span>""",
                showarrow=False,
                xanchor="left", yanchor="bottom",
                xref="paper", yref="paper",
                font=dict(
                    color="white"),
            
            )
        
            # costs & losses κείμενο κάτω από το bar chart
            fig.add_annotation(
                x=0.7,
                y=-0.38,
                text="""<span style="color:#FB7185; font-size:1.2rem;">●</span>  <span style="font-size:1.35rem;">Total Costs & Losses: </span>""",
                showarrow=False,
                xanchor="right", yanchor="bottom",
                xref="paper", yref="paper",
                font=dict(
                    color="#A3ABBC"),
                
            )
        
            fig.add_annotation(
                x=0.76,
                y=-0.38,
                text=f"""<span style="font-size:1.35rem;">€{database.get_cost_losses_year(current_year)}</span>""",
                showarrow=False,
                xanchor="right", yanchor="bottom",
                xref="paper", yref="paper",
                font=dict(
                    color="white"),
                
            )
            
        
            fig.add_shape(
                type="line",
                line=dict(
                    color="#3D4044",
                    width=1
                ),
                xref="paper", yref="paper",
                x0=-1,       # Left margin offset
                x1=3,       # Right margin offset
                y0=-0.22,      # Vertical position (adjust to sit between 'Month' and the totals)
                y1=-0.22,
            )
            fig.update_layout(
                height=550, 
                barcornerradius=8,  
                margin=dict(b=150,t=40),
                hoverlabel=dict(
                    bgcolor="#292A33",
                    bordercolor="white",
                    font_size=16,
                    font_family='Inter, -apple-system, BlinkMacSystemFont, Segoe UI, Roboto, sans-serif',
                    font_shadow="1px 1px 10px white",
                        
                ),  
            )

            fig.update_traces(
                
            )          
            
            fig.update_yaxes(title_font=dict(size=22), tickfont=dict(size=18, color="#94A3B8"), tickprefix="€")
            fig.update_xaxes(title_font=dict(size=22), tickfont=dict(size=18, color="#94A3B8"), type="category")
            
            st.subheader("Performance")
            st.caption("Gross Profit vs Costs & Losses")
            st.plotly_chart(fig)
        else:
            st.markdown("""
                <div class="no-rec-trans-main" style="padding: 64px 20px;">
                    <div class="no-rec-trans-icon">
                       <svg
                            xmlns="http://www.w3.org/2000/svg"
                            viewBox="0 0 100 100"
                            width="48"
                            height="48"
                            fill="none"
                        >
                            <g
                                stroke="#38BDF8"
                                stroke-width="7"
                                stroke-linecap="round"
                                stroke-linejoin="round"
                            >
                                <!-- Three ascending rounded bars -->
                                <rect x="16" y="70" width="15" height="18" rx="3.5" />
                                <rect x="42.5" y="57" width="15" height="31" rx="3.5" />
                                <rect x="69" y="44" width="15" height="44" rx="3.5" />
                                <!-- Curved upward trend arrow -->
                                <path d="M 18 49 Q 45 43 72 15" />
                                <path d="M 56 14 L 73 14 L 72 28" />
                            </g>
                        </svg>
                    </div>
                    <h3>No performance data yet</h4>
                    <p style="color: #9ca3af; font-size: 17px;">Add earnings or expenses to compare Gross Profit vs. Costs &amp; Losses</p>
                </div>
            """, unsafe_allow_html=True)




# =================== search function ===================


@st.dialog("Search Results", width="large")
def render_search_query(search_query):
    # search feature για την costs&losses σελίδα
    if st.session_state.page == "Costs&Losses":
        # Check the unified session state
        if st.session_state.cost_loss_view == "Costs":
            dataframe_costs = utils.get_losses_or_costs("costs")
            results = dataframe_costs[dataframe_costs["DESCRIPTION"].str.contains(search_query, case=False, na=False)
                                      | dataframe_costs["CATEGORY"].str.contains(search_query, case=False, na=False)
            ]
            amount_type = "COST"
        else:
            dataframe_losses = utils.get_losses_or_costs("losses")
            results = dataframe_losses[dataframe_losses["DESCRIPTION"].str.contains(search_query, case=False, na=False)
                                       | dataframe_losses["CATEGORY"].str.contains(search_query, case=False, na=False)
            ]
            amount_type = "LOSS"
        edited_df = st.data_editor(
            results, 
            num_rows="delete",
            column_config={
                            "DATE" : st.column_config.DateColumn(format="DD/MM/YYYY", help="DD/MM/YYYY"),
                            "ID": None
                        }, 
            hide_index=True,column_order=["DATE", "DESCRIPTION", amount_type, "CATEGORY", "NOTES"]
        
        )
    # search feature για την earnings σελίδα
    elif st.session_state.page == "Earnings":
        dataframe_earnings = utils.get_earnings()
        results  = dataframe_earnings[dataframe_earnings["DESCRIPTION"].str.contains(search_query, case=False, na=False)
                                      | dataframe_earnings["CATEGORY"].str.contains(search_query, case=False, na=False)
                                      ]        
        edited_df = st.data_editor(
            results, 
            num_rows="delete",
            column_config={
                            "DATE" : st.column_config.DateColumn(format="DD/MM/YYYY", help="DD/MM/YYYY"),
                            "ID": st.column_config.NumberColumn(default=None, alignment="left"),
                            "ROI": st.column_config.ProgressColumn(min_value=0,max_value=100,format="%.1f%%")
                        }, 
            hide_index=True, column_order=['DATE', 'CATEGORY', 'PROFIT', 'DESCRIPTION', 'ROI', 'NOTES']
        
        )
    elif st.session_state.page == "Investments":
        dataframe_investments = utils.get_investments()
        results = dataframe_investments[
            dataframe_investments["DESCRIPTION"].str.contains(search_query, case=False, na=False, regex=False)
            | dataframe_investments["CATEGORY"].str.contains(search_query, case=False, na=False, regex=False)
            | dataframe_investments["ACCOUNT"].str.contains(search_query, case=False, na=False, regex=False)
            | dataframe_investments["PLATFORM"].str.contains(search_query, case=False, na=False, regex=False)
        ]
        edited_df = st.data_editor(
            results, 
            num_rows="delete",
            column_config={
                "DATE" : st.column_config.DateColumn("DATE",format="DD/MM/YYYY", help="DD/MM/YYYY"),
                "ID" : None,
                "CATEGORY": st.column_config.MultiselectColumn(
                    disabled=True,
                    options=utils.get_categories(database.get_investments_categories),
                    color = ['#3B82F6', '#06B6D4', '#F43F5E', '#6366F1', '#8B5CF6', '#EC4899', '#475569'],                                
                ),
                "ACTIVE": st.column_config.CheckboxColumn()
            },  
            hide_index=True,
        
        )
        # Χρησιμοποιείτε έτσι ώστε να αλλάζει η τιμή της ACTIVE στο database
        df_w_active_value_change = edited_df.loc[dataframe_investments['ACTIVE'] != edited_df['ACTIVE']]
            
        if not df_w_active_value_change.empty:
            for index, row in df_w_active_value_change.iterrows():
               database.update_investment_entry_ACTIVE(row["ID"], row["ACTIVE"])
            



# ================================================================



#                       COSTS & LOSSES PAGE



# ================================================================





# Φόρμα καταχώρησης νέου entry 
# χρησιμοποιώ τον built-in decorator @st.dialog της Streamlit,
# ο οποίος μετατρέπει τη συνάρτηση open_add_cost_entry_form σε pop-up παράθυρο,
# όταν καλείται η συνάρτηση, το περιεχόμενό της (το st.form) 
# απομονώνεται και προβάλλεται μέσα στο pop-up.
@st.dialog("Add cost")
def open_add_cost_entry_form():
    with st.form("add cost"):
        date = st.date_input("Date")
        category = st.selectbox(
            label = "Select Category", options=utils.get_categories(database.get_costs_categories),index=0,
            accept_new_options = True, help="Select/Add Category"
        )  
        cost = st.number_input("Amount (€)", min_value=0.0)
        description = st.text_input("Description")
        notes = st.text_input("Notes")
        
        submit = st.form_submit_button("Add")
        
            
        if submit:
            database.add_cost_entry(date, cost, description, category, notes)
            st.rerun()


          
# Φόρμα καταχώρησης loss entry
@st.dialog("Add loss")
def open_add_loss_entry_form():
    with st.form("add loss"):
        date = st.date_input("Date")
        category = st.selectbox(
            label = "Select Category", options=utils.get_categories(database.get_losses_categories), index=0,
            accept_new_options = True, help="Select/Add Category"
        )         
        loss = st.number_input("Amount (€)", min_value=0.0)
        description = st.text_input("Description")
        notes = st.text_input("Notes")
         
        submit = st.form_submit_button("Add")
            
        if submit:
            database.add_loss_entry(category, loss, description, date, notes)
            st.rerun()




# μειώνω το gap που βρισκεται έξω απο το hr div
# το οποίο ορίζει αυτόματα το streamlit
st.markdown("""
<style>
   
    hr {
        margin-top: 0.2rem !important;
        margin-bottom: 0.8rem !important;
    }   
</style>
""", unsafe_allow_html=True)


# Καλείτε όταν δεν υπάρχουν καταχωρημένα δεδομένα
def no_data_text():

   #with center_col:
        # μαύρο container
        with st.container(border=True, key="upload-info-container"):
            st.markdown("""
                <!-- μαύρο container το οποίο πειλαμβάνει όλα τα υπόλοιπα elements -->
                <div class="error-info">
                    <!-- upload info icon -->
                    <svg width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="#F43F5E" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round">
                        <circle cx="12" cy="12" r="10"></circle>
                        <line x1="12" y1="16" x2="12" y2="12"></line>
                        <line x1="12" y1="8" x2="12.01" y2="8"></line> 
                    </svg>
                    <br>
                    <!-- Title div -->
                    <div class="card-title-nothing-here">Nothing here yet</div>
                    <!-- Subheader div -->
                    <div class="card-subtitle-add-data">Add data to see your analytics.</div>      
                </div>
                
                
                    
            """,unsafe_allow_html=True,)

            st.markdown("""
                <style>

                    /* εξατομίκευση μαύρου container */
                    .st-key-upload-info-container {
                        border-radius: 30px;
                        background-color:#171A20 !important;
                        height: 100%;
                        border: 1px solid #23262B;
                        flex-direction: column;
                        width: 100% !important;
                        
                    }
                    
                    /* κάνω center το κείμενο και το icon */
                    .error-info { 
                        display:flex;
                        flex-direction:column;
                        align-items: center;
                        justify-content: center;
                    }

                    .card-title-nothing-here { 
                        font-size: 20px;
                        font-weight: bold;
                        letter-spacing: 1px;
                    }
                </style>
                    
            """,unsafe_allow_html=True,)

            # upload button
            uploaded_file = st.file_uploader("", type=["csv"], key="upload-button-info-message", accept_multiple_files=True)

            st.markdown("""
                <style>
                    /* εξατόμικευση upload button */
                    .st-key-upload-button-info-message {
                        justify-content: center !important;
                        align-items: center !important;
                    }
                                            
                    .st-key-upload-button-info-message label{
                        display:none !important;
                    }
                    
                    /* κάνω match το χρόμα του section στο οποίο περικλείεται το
                    κουμπί με αυτό του error μηνύματος */
                    .st-key-upload-button-info-message section {
                        background-color: #171A20 !important;           
                    }
                    
                    /* εξατόμικευση div στο οποίο περικλείετε το upload button */
                    div.st-key-upload-button-info-message { 
                        display:flex;
                        text-align:center;
                        justify-content: center;
                    }
                </style>
            """, unsafe_allow_html=True)
                
            for file in uploaded_file:
                dataframe = pd.read_csv(file)
                    
                # Για κάθε CSV το κάνω format με το module loader
                # ανάλογα με το text το οποίο επιστραφεί εμφανίζεται το αντίστοιχο μήνυμα
                result = loader.add_to_database(dataframe)
                # Περίπτωση όπου τα δεδομένα δεν είναι σωστά
                if result != "data has been added":
                    st.error(body=result)            
                else:
                    
                    st.success(f"{file.name} has been added successfully")
                    time.sleep(2)
                    st.rerun()    
    
    
    
        
       


def render_costs_losses():
    
   
    # Περίπτωση όπου οι πίνακες costs και losses είναι κενοί 
    if not(database.get_costs() or database.get_losses()):
        upload_file_container("required Costs or Losses CSV")
        
        st.stop()

    st.title("Costs & Losses")
    
    c1, c2, c3 = st.columns(3)
     
    # METRICS
    with c1:        
        with st.container(border=True):
            st.metric("Total Costs & Losses", f"{database.get_total_losses_year() + database.get_total_costs_year():,.2f}€", delta=utils.calculate_percentage_difference_for_costs_and_losses(), format="percent", delta_description="vs. last years", delta_color="inverse")
    with c2:        
        with st.container(border=True):
            st.metric("Total Costs", f"{database.get_total_costs_year():,.2f}€",  delta=utils.calculate_percentage_difference_for_costs(), format="percent", delta_description="vs. last years", delta_color="inverse")
    with c3:
        with st.container(border=True):
            st.metric("Total Losses", f"{database.get_total_losses_year():,.2f}€",   delta=utils.calculate_percentage_difference_for_losses(), format="percent", delta_description="vs. last years", delta_color="inverse")
        
              
    
    st.divider()

    

    

    c1, c2 = st.columns([6, 1.7], vertical_alignment="top")
    
    with c1:
            
        searchc, _, tablec = st.columns([10,10,3], vertical_alignment="bottom")
        # Search form
        with searchc:
            with st.form("form", border=False):
                # Κάνω hide τα instruction τα οποία δίνει το streamlit στο text input (search query)
                st.markdown(
                    """
                    <style>
                        div[data-testid="stTextInput"] [data-testid="InputInstructions"] {
                            display: none;
                        }
                    </style>
                    """
                    ,unsafe_allow_html=True)
                fc1, fc2 = st.columns(2)
                with fc1:
                    search_query = st.text_input("Search entry", placeholder="Search", label_visibility="collapsed")
                with fc2:
                    submit_button = st.form_submit_button(":material/search:")
            if submit_button and search_query.strip():
                render_search_query(search_query)
        
        # Tables costs & losses
        with tablec:
            def on_view_change():
                st.session_state.cost_loss_view = st.session_state.cost_loss_selector
              
            
            # Άναλογα με την επιλογή του χρήστη εμφανίζεται ο αντίτοιχος πίνακας
            
            view_filter = st.segmented_control(
                "Filter View",
                options=["Costs", "Losses"],
                default=st.session_state.cost_loss_view,   # Remembers past choice!
                key="cost_loss_selector",                   # Distinct widget key
                on_change=on_view_change,
                label_visibility="collapsed",
                required=True
            )

            
            
            if view_filter == "Costs":
                with c1: 
                    
                    # Στην dataframe_costs επιστρέφεται ο πίνακας μέσω της get_losses_or_costs,
                    # όπου ανάλογα την τιμή της παραμέτρου επιλέγει ποιόν πίνακα να επιστρέψει
                    dataframe_costs = utils.get_losses_or_costs("costs")
                    # σε περίπτωση που ο πίνακας είναι κενός 
                    # εμφάνησε το παρακάτω μήνυμα
                    if dataframe_costs.empty:
                        _,col, _ = st.columns(3)
                        with col:
                            st.container(border=False, height=60)
                            no_data_text()
                    else:
                        edited_df = st.data_editor(
                            dataframe_costs, 
                            num_rows="delete",
                            height=428,
                            disabled=list(dataframe_costs.columns.values),
                            column_config={
                                            "DATE" : st.column_config.DateColumn(format="DD/MM/YYYY", help="DD/MM/YYYY"),
                                            "ID" : st.column_config.NumberColumn(default=None, alignment="left")
                                        }, 
                            hide_index=True, column_order=["DATE", "DESCRIPTION", "COST", "CATEGORY", "NOTES"]
                        )
                        # Άφοτου ο χρήστης διαγράψει ένα entry μέσω του UI (data_editor), επιστρέφεται στην 
                        # edited_df το καινούργιο dataframe χωρίς το row το οποίο διαγράφτηκε
                        # Οπότε για να εντοπίσω ποιό row(s) διαγράφτηκε ακολουθώ τα παρακάτω βήματα :
                        # 1) αρκέι να μεταρέψω τα ID του καινούργιου και του παλιού dataframe σε λίστες
                        # 2) μετατρέπω τις λίστες σε sets
                        # 3) Αποθηκεύω τα σβησμένα ids στην deleted_ids μέσω της αφαίρεσης των sets
                        # (η αφαίρεση επιστρέφει όλα τα ids τα οποία υπάρχουν στην dataframe_costs αλλά δεν υπάρχουν στην edited_df)
                        deleted_ids = set(dataframe_costs['ID'].to_list()) - set(edited_df['ID'].to_list())
                        
                        if deleted_ids:
                           
                            for id in deleted_ids:
                                database.delete_cost_entry(id)
                            increment_upload_button_key() # Κάνω reset το key έτισ ώστε να κάνει
                                        # resetη τιμή του uploader και να
                                        # μην καταχωρεί πάλι το αρχείο
                                        # όταν σβήνει entries ο χρήστης
                            st.rerun() 
            else:
                with c1:
                    # Εμφάνησε τον πίνακα losses
                    # σε περίπτωση που ο πίνακας είναι κενός 
                    # εμφάνησε το παρακάτω μήνυμα
                    dataframe_losses = utils.get_losses_or_costs("losses")
                    if dataframe_losses.empty:
                        _,col, _ = st.columns(3)
                        with col:
                            st.container(border=False, height=60)
                            no_data_text()
                    else:
                        edited_df = st.data_editor(
                            dataframe_losses, 
                            num_rows="delete",
                            height=428,
                            disabled=list(dataframe_losses.columns.values),
                            column_config={
                                            "DATE" : st.column_config.DateColumn(format="DD/MM/YYYY", help="DD/MM/YYYY"),
                                            "ID" : st.column_config.NumberColumn(default=None, alignment="left")
                                        }, 
                            hide_index=True, column_order=["DATE", "DESCRIPTION", "LOSS", "CATEGORY", "NOTES"]
                            
                        )
                        deleted_ids = set(dataframe_losses['ID'].to_list()) - set(edited_df['ID'].to_list())
                        if deleted_ids:
                            
                            for id in deleted_ids:
                                database.delete_loss_entry(id)
                            
                            increment_upload_button_key() # Κάνω reset το key έτισ ώστε να κάνει
                                       # resetη τιμή του uploader και να
                                       # μην καταχωρεί πάλι το αρχείο
                                       # όταν σβήνει entries ο χρήστης
                            st.rerun()   
                            
                            
                          
        
           
    with c2:
        
        st.container(border=False, height=1)
        
        
        
        _, c1, c2 = st.columns([2,0.9,2])
        with c1:
            
            if st.session_state.cost_loss_view == "Costs":
                dataframe_costs = utils.get_losses_or_costs("costs")
                # Σε περίπτωση που ο πίνακας με τα costs είναι κενός
                # αν ο χρήστης κατεβάσει τα στοιχεία τότε κατεβάινει
                # το template.
                # Διαφορετικά κατεβαίνει ο πίνακας
                if dataframe_costs.empty:
                    download_table = utils.download_csv("costs").to_csv(index=False).encode("utf-8")
                else:
                    
                    dataframe_costs = dataframe_costs.drop(columns=["ID"])
                    download_table = dataframe_costs.to_csv(index=False)
                
                st.download_button(
                    ":material/Download:",
                    data = download_table,
                    file_name="costs.csv",
                    mime="text/csv",
                    
                )
            else:
                dataframe_losses = utils.get_losses_or_costs("losses")
                # Σε περίπτωση που ο πίνακας με τα losses είναι κενός
                # αν ο χρήστης κατεβάσει τα στοιχεία τότε κατεβάινει
                # το template.
                # Διαφορετικά κατεβαίνει ο πίνακας
                if dataframe_losses.empty:
                    download_table = utils.download_csv("losses").to_csv(index=False).encode("utf-8")
                else:
                    dataframe_losses = dataframe_losses.drop(columns=["ID"])
                    download_table = dataframe_losses.to_csv(index=False)
                
                st.download_button(
                    ":material/Download:",
                    data= download_table,
                    file_name="losses.csv",
                    mime="text/csv",            
            )
        with c2:
            # Πρόσθεσε entries στους πίνακες costs και losses             
            if st.session_state.cost_loss_view == "Costs":
                if st.button(":material/arrow_insert:  Add Cost"):
                    open_add_cost_entry_form()
            else:
                if st.button(":material/arrow_insert:  Add Loss"):
                    open_add_loss_entry_form() 

        # Upload Container
        with st.container(border=True, height=428):
            upload_container_for_individual_page()
                          
                 


    barcol1, donutcol = st.columns(2)
    
    CONTAINER_HEIGHT = 700
    
    #  ----------    BAR CHART ΓΙΑ COSTS & LOSSES PER YEAR    ----------
    with barcol1:
        with st.container(border=True, height=CONTAINER_HEIGHT):
            data = database.get_cost_losses_2_columns()
            data = pd.DataFrame(data, columns=['YEAR', 'COST', 'LOSS'])
            
            fig = go.Figure()
            fig.add_trace(go.Bar(
                y=data["LOSS"],
                x=data["YEAR"],
                name='Losses',
                hovertemplate="<b>Losses</b><br>Year: %{x}<br>Amount: %{y}<extra></extra>",
                marker=dict(
                    color='#0B132B',
                    line=dict(color="#3B82F6", width=1.5)
                   
                )
            ))
            fig.add_trace(go.Bar(
                y=data["COST"],
                x=data["YEAR"],
                name='Costs',
                hovertemplate="<b>Costs</b><br>Year: %{x}<br>Amount: %{y}<extra></extra>",
                marker=dict(
                    color='#0E1726',
                    line=dict(color="#64748B", width=1.5)
                )
            ))
            
            fig.update_layout(height=550, barcornerradius=8)
            fig.update_yaxes(title_font=dict(size=22), tickfont=dict(size=18, color="#94A3B8"), tickprefix="€")
            fig.update_xaxes(title_font=dict(size=22), tickfont=dict(size=18, color="#94A3B8"), type="category")
            fig.update_traces(
                hoverlabel=dict(
                    bgcolor="#292A33",
                    bordercolor="white",
                    font_size=16,
                    font_family='Inter, -apple-system, BlinkMacSystemFont, Segoe UI, Roboto, sans-serif',
                    
                        
                ),
            )
            st.subheader("Costs & Losses Per Year")
            st.plotly_chart(fig)
        



    # Pandas dataframe με τα costs & losses να είναι merged και summed ανα κατηγορία
    merged_cost_losses_df = utils.format_donut_chart_data(utils.merge_cost_and_losses())

    # Kατηγορίες
    labels = [element for element in merged_cost_losses_df['CATEGORY']]
    # Ποσά
    values = [element for element in merged_cost_losses_df['AMOUNT']]
    


    #  ----------    DONUT CHART ΓΙΑ COSTS & LOSSES ΓΙΑ CURRENT YEAR    ----------
    with donutcol:
        with st.container(border=True, height=CONTAINER_HEIGHT):
            
            fig = go.Figure(data=[go.Pie(labels=labels, values=values, hole=.7, name="Total Outflow")])
            fig.update_layout(height=600)

            colors = ['#2563EB', '#0891B2', '#D93654', '#4F46E5', '#7C3AED', '#CF357E', '#3E4A5B']

            fig.update_traces(marker=dict(colors=colors, line=dict(color='#141C28', width=4)), rotation=90, textfont_size=15,
                              hovertemplate="<b>%{label}</b><br>Amount: %{value:,.2f}€<extra></extra>")

            fig.update_layout(legend=dict(
                bgcolor='#141C28',
                bordercolor='#2E3B4E',
                borderwidth=2,

                
                font_size=15,
                itemwidth=40,
                itemsizing="constant",
                

                title="Category Breakdown <br>",
                title_font_size=19,
                title_side="top center",
                

                y=0.5
                ),
                hoverlabel=dict(
                    bgcolor="#292A33",
                    bordercolor="white",
                    font_size=16,
                    font_family='Inter, -apple-system, BlinkMacSystemFont, Segoe UI, Roboto, sans-serif',
                    
                    
                ),
                autosize=True,
                
                )
            st.subheader("Costs & Losses Donut Chart")
            fig.update_layout(

                # Add annotations in the center of the donut pies.
                annotations=[
                    # Annotation 1: Header label
                    dict(
                        text="""<span style="font-size:1.4rem; color:#94A3B8;">TOTAL OUTFLOW</span>""",
                        x=0.5,
                        y=0.55,
                        showarrow=False,
                        xanchor="center"
                    ),
                    # Annotation 2: Amount in euros
                    dict(
                        text=f"""<span style="font-size:1.5rem; color:white; font-family:Arial;">{database.get_total_losses_year() + database.get_total_costs_year():,.2f}€</span>""",
                        x=0.5,
                        y=0.47,
                        showarrow=False,
                        xanchor="center"
                    )
                ]
            )
            st.plotly_chart(fig)
    
                




# ================================================================



#                       EARNINGS PAGE



# ================================================================




# Χρησιμοποιώ την calc_res ώστε να παραμένει στο UI
# το αποτέλεσμα του calculator, χωρίς αυτήν την μεταβλητή
# κάθε φορά που ο χρήστης αλληλεπιδρά με το UI το πρόγραμμα κάνει
# rerun, οπότε όλα τα δεδομένα που αποθηκεύονται στον κώδικα του UI σβήνονται.
if "calc_res" not in st.session_state:
    st.session_state.calc_res = None
# Η παρακάτω if εφαρμόζεται όταν ο χρήστης έχει ήδη χρησιμοποιείσει το calculator,
# όταν αλλάζει σελίδα γίνεται True, οπότε όταν επιστρέψει ξανά στην σελίδα Earnings
# δεν θα εμφανίζεται το αποτέλεσμα της προηγούμενης πράξης.
elif st.session_state.page != "Earnings":
    st.session_state.calc_res = None


# Ίδια λογική με το calculator, αλλά με περισσότερα metrics
if "net_profit" not in st.session_state:
    st.session_state.net_profit = None
    st.session_state.roi = None
    st.session_state.annualized_roi = None
elif st.session_state.page != "Earnings":
    st.session_state.net_profit = None
    st.session_state.roi = None
    st.session_state.annualized_roi = None    

# Χρησιμοποιώ την παρακάτω μεταβλητή ώστε να κάνω reset το id_selection = st.selectbox,
# στην περίπτωση όπου το immediate_transfer = False, παρουσιάζεται ένα form
# το οποίο πρέπει να συμπληρώσει ο χρήστης ώστε να γίνει η μεταφορά των δεδομένων στον
# πίνακα earnings σε περίπτωση όπου ο χρήστης δεν κάνει submit το form η τιμή στο selectbox παραμένει
# με αποτέλεσμα εαν ο χρήστης χρησιμοποιείσει οποιοδήποτε στοιχείο του UI(earnings) το οποίο κάνει generate ένα
# st.dialog να εμφανίζεται error καθώς δεν μπορούν να τρέχουν ταυτόχρονα 2 st.dialog
if "multiselect_version" not in st.session_state:
    st.session_state.multiselect_version = 0

# Η παρακάτω function αλλάζει το key του widget id_selection = st.selectbox,
def increment_key_for_multiselect():
    st.session_state.multiselect_version += 1

# Χρησιμοιποιείτε ώστε να αλλάζει το interface
# του roi calculator ανάλογα με την επιλογή του
# χρήστη ως προς τον τρόπο υπολογισμού του.
if "dates" not in st.session_state:
    st.session_state.dates = True


def dates_or_lenght():
    st.session_state.dates = not st.session_state.dates



# Φόρμα καταχώρησης earning entry
# θέτωντας τις παραμέτρους ως None η function καλείτε
# με αλλά και χωρίς παραμέτρους εφόσον χρησιμοποιώ 2 φορες την συγκερκιμένη φόρμα
# διαφοροποιώ τις περιπτώσεις που χρησιμοποιώ την φορμά ανάλογα με τις παρμέτρους
# που έχουν ή οχι περαστεί στο κάλεσμα της.
@st.dialog("Add earning")
def open_add_earning_entry_form(id_selection=None, profit_p=None, description_p=None, roi_p=None, notes_p=None, date_p=None, original_amount_p=None):
    with st.form("add earning"):
        # Ορίζοντας ως default τιμή των παραμέτρων το None, η function υποστηρίζει διπλή χρήση:
        # 1) Χωρίς παραμέτρους: Τα πεδία παραμένουν κενά/αρχικά για νέα χειροκίνητη καταχώρηση.
        # 2) Με παραμέτρους: Τα πεδία προ-συμπληρώνονται (pre-fill) με δεδομένα (π.χ. από pending entry)
        # επιτρέποντας στον χρήστη να τα ελέγξει ή να τα τροποποιήσει πριν την οριστική αποθήκευση.
        if not date_p:
            date_p = datetime.today()
        if not profit_p:
            profit_p = 0.0
        if not roi_p:
            roi_p = 0.0

        date = st.date_input("Date", value = date_p)
        category = st.selectbox(
            label = "Select Category", options=utils.get_categories(database.get_earnings_categories),index=0,
            accept_new_options = True, help="Select/Add Category"
        )         
        profit = st.number_input(label = "Net Profit (€)", min_value=0.0,  value = profit_p)
        description = st.text_input(label = "Description", value = description_p)
        roi = st.number_input(label = "ROI", value = roi_p)
        
        notes = st.text_input(label = "Notes", value = notes_p)
         
        submit = st.form_submit_button("Add")
            
        if submit:
            database.add_earning_entry(category, profit, description, roi, notes, date, original_amount_p)
            # Στην περίπτωση όπου το form έγινε generated από την μεταφορά entry.
            
            if id_selection!=None:
                database.delete_pending_earning_entry(id_selection)
            st.rerun() 

# Φόρμα καταχώρησης pending earning entry
@st.dialog("Add pending earning")
def open_add_pending_earning_entry_form():
    st.markdown(
                """
                <style>
                    div[data-testid="stTextInput"] [data-testid="InputInstructions"] {
                        display: none;
                    }
                </style>
                """
    ,unsafe_allow_html=True)

    with st.form("add pending earning"):
        date = st.date_input("Date")
        category = st.selectbox(
            label = "Select Category", options=utils.get_categories(database.get_pending_earnings_categories),index=0,
            accept_new_options = True, help="Select/Add Category"
        )         
        profit = st.number_input("Net Profit", min_value=0.0)
        currency = st.selectbox(
            label = "Select Currency", options=["EUR", "USD", "GBP"], 
            index=0, 
            accept_new_options = False,
            help="Currency conversion is currently supported for USD and GBP to EUR only"
        )
        # Μετατρέπω το currency σε κεφαλαία
        currency = currency.upper()

        description = st.text_input("Description")
        roi = st.number_input("ROI")
        immediate_transfer = st.toggle("Immediate Transfer", value=True, key="immediate_transfer_toggle")
        notes = st.text_input("Notes")
         
        submit = st.form_submit_button("Add")
            
        if submit:
            database.add_pending_earning_entry(category, profit, description, roi, notes, date, immediate_transfer, currency)
            st.rerun()


def render_earnings():
    
    # Περίπτωση όπου οι earnings και pending earnings είναι κενοί
    if (not(database.get_earnings())) and (not(database.get_pending_earnings())):
        upload_file_container("required Pending Earnings or Earnings CSV")
        st.stop()
    
    # Κάνω hide τα instruction τα οποία δίνει το streamlit στο text input (search query)
    st.markdown(
    """
    <style>
        div[data-testid="stTextInput"] [data-testid="InputInstructions"] {
            display: none;
        }
    </style>
    """
    ,unsafe_allow_html=True)
    
    st.title("Earnings")
    m1, m2, m3 = st.columns(3)   
    # METRICS
    with m1:
        
        with(st.container(border=True)):
            st.metric("Total Gross Profit", f"{database.get_total_gross_profit_year():,.2f}€", delta=utils.calculate_percentage_difference_for_gross_profit(), format="percent", delta_description="vs. all past years")
    with m2:
        
        with st.container(border=True):
            st.metric("Total Net Profit", f"{database.get_total_net_profit_of_a_year():,.2f}€", delta=utils.calculate_percentage_difference_for_net_profit(), format="percent", delta_description="vs. all past years")  
    st.divider()

    top_left_col, _,top_right_col = st.columns([3.2, 5, 1.5], vertical_alignment="bottom")
    with top_left_col:
        
        
        with st.form("form", border=False):
                
            fc1, fc2 = st.columns(2)
            with fc1:
                search_query = st.text_input("Search entry", placeholder="Search", label_visibility="collapsed")
            with fc2:
                submit_button = st.form_submit_button(":material/search:")
            if submit_button and search_query.strip():
                render_search_query(search_query)

    with top_right_col:
        _, btn_col1, btn_col2 = st.columns([0.2,1,2.6])
        with btn_col1:
            dataframe_earnings = utils.get_earnings()
            if dataframe_earnings.empty:
                download_table = utils.download_csv("earnings").to_csv(index=False).encode("utf-8")
            else:
                
                dataframe_earnings = dataframe_earnings.drop(columns=["ID"])
                download_table = dataframe_earnings.to_csv(index=False)
            
            st.download_button(
                ":material/Download:",
                data = download_table,
                file_name="earnings.csv",
                mime="text/csv",
            )
        
        with btn_col2:     
            if st.button(":material/arrow_insert: Add Earning", type="secondary"):
                open_add_earning_entry_form()
        
    
    if dataframe_earnings.empty:
        _,col, _ = st.columns(3)
        with col:
            st.container(border=False, height=60)
            no_data_text()
            
         
                    
    body_left, body_right = st.columns([6, 1.7], vertical_alignment="top")

    with body_left:
        # Earnings table
        if dataframe_earnings.empty:
            pass
        else:
            dataframe_earnings = utils.get_earnings()
            
            edited_df = st.data_editor(
                dataframe_earnings, 
                num_rows="delete",
                placeholder="",
                height=428,
                disabled=list(dataframe_earnings.columns.values),
                column_config={
                                "DATE" : st.column_config.DateColumn(format="DD/MM/YYYY", help="DD/MM/YYYY"),
                                "PROFIT": st.column_config.NumberColumn(format ="%,f €"),
                                "ID": st.column_config.NumberColumn(default=None, alignment="left"),
                                "ROI": st.column_config.ProgressColumn(min_value=0,max_value=100,format="%.1f%%"),
                                "ORIGINAL_AMOUNT": st.column_config.Column(label="ORIGINAL AMOUNT", alignment="right"),
                            }, 
                hide_index=True, column_order=['DATE', 'CATEGORY', 'PROFIT', 'DESCRIPTION', 'ROI', 'NOTES']
            )


            deleted_ids = set(dataframe_earnings['ID'].to_list()) - set(edited_df['ID'].to_list())
            if deleted_ids:
                for id in deleted_ids:
                    database.delete_earning_entry(id)
                st.rerun()

 
    with body_right:
        if database.get_earnings():
            with st.container(border=True, height=428):
                upload_container_for_individual_page()

    
    
    with st.container(border=True):
        # Πίνακας PENDING_EARNINGS
        table_pending_earnings = database.get_pending_earnings()
        # Customize το "Add pending earning" κουμπί 
        st.markdown("""
                    <style>
                        
                        div[class*="st-key-Add_pending_earning_button"] button {
                            border: none !important;
                        }
                    </style>
                    """, unsafe_allow_html=True)
        # --- Empty State ---
        if  not table_pending_earnings:
            st.markdown("""
                <div style="
                    display: flex;
                    flex-direction: column;
                    align-items: center;
                    justify-content: center;
                    margin: 20px 0;
                    border-radius: 14px;
                    text-align: center;
                ">
                    <div style="
                        width: 64px;
                        height: 64px;
                        display: flex;
                        align-items: center;
                        justify-content: center;
                        border-radius: 50%;
                        background: rgba(41, 181, 232, 0.1);
                        border: 1px solid rgba(41, 181, 232, 0.25);
                        font-size: 28px;
                        margin-bottom: 16px;
                        margin-right:10px;
                    ">
                        <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="#38BDF8" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" >
                            <rect x="3" y="3" width="18" height="18" rx="3" ry="3"></rect>
                            <polyline points="7 15 10 12 13 15 17 9"></polyline>
                            <polyline points="13 9 17 9 17 13"></polyline>
                        </svg>
                    </div>
                    <h3 style="color: #f3f4f6; font-size: 18px; font-weight: 600; margin-left:20px;">No pending earnings found</h3>
                    <p style="color: #9ca3af; font-size: 17px; max-width: 320px; margin:0;">There are currently no records tracked in this table.</p>
                </div>
            """,unsafe_allow_html=True,)
            
            btnc1, btc2 = st.columns([4,5.4],)
            with btc2:
                if st.button(":material/arrow_insert: Add pending earning", key="Add_pending_earning_button"):
                    open_add_pending_earning_entry_form()
        else:
            
            dataframe_pending_entries = utils.get_pending_earnings()     
            total_profit = dataframe_pending_entries["PROFIT"].sum()
            
            st.markdown("""
                                <div style="
                                    display: flex;
                                    align-items: center;
                                    gap: 10px;
                                    margin: 16px 0 10px 0;
                                    border-left: 3px solid #f97316;
                                    padding-left: 10px;">
                                    <h3 id="pending_earnings" style="
                                        margin: 0;
                                        color: #f9fafb;
                                        font-size: 1.15rem;
                                        font-weight: 600;
                                        letter-spacing: -0.01em;">Pending Earnings</h3>
                                    <span style="
                                        font-size: 0.72rem;
                                        font-weight: 500;
                                        padding: 2px 7px;
                                        border-radius: 999px;
                                        background: rgba(249, 115, 22, 0.12);
                                        color: #fb923c;
                                        border: 1px solid rgba(249, 115, 22, 0.25);">Unsettled</span>
                                </div>
                            """,unsafe_allow_html=True,)
            
            st.caption("Entries not yet committed to the database.")
             
            col1, col2, col3, col4 = st.columns([3,4, 1.5, 1.5], vertical_alignment="bottom")
            # METRICS
            with col1:
                st.metric("Pending Profit", f"{total_profit:,.2f}€")
            with col2:
                st.metric("Awaiting Sales", value=dataframe_pending_entries.shape[0])
            with col3:
                if st.button(":material/arrow_insert: Add pending earning", key="Add_pending_earning_button"):
                    open_add_pending_earning_entry_form()
            with col4:
                # Επιλογή μεταφοράς entry από τον πίνακα PENDGING_EARNINGS
                # στον EARNINGS    
                id_selection = st.selectbox(
                    label=":material/file_export: Settle to Earnings",
                    options=dataframe_pending_entries["ID"].to_list(),
                    placeholder="Select entries to settle...",
                    index=None,
                    # παράμετρος με την οποία ρυθμίζεται η εμφάνιση των επιλογών
                    format_func=lambda id_val: f"{id_val} - {dataframe_pending_entries.loc[dataframe_pending_entries['ID'] == id_val, 'DESCRIPTION'].values[0]}",
                    help="Selected pending records will be committed to realized earnings.",
                    key=f"settle_select_{st.session_state.multiselect_version}"
                    )
                
                # Περίπτωση όπου ο χρήστης έχει επιλέξει το entry από το st.selectbox
                # το οποίο θέλει να μεταφέρει στον πίνακα earnings
                if id_selection != None:
                    # Στο row βρίσκεται η επιλογή του χρήστη
                    row = dataframe_pending_entries.loc[dataframe_pending_entries["ID"] == id_selection]
                    
                    # Αν η στήλη IMMEDIATE_TRANSFER == True, δεν χρειάζονται περαιτέρω επεξεργασία τα δεδομένα για την μεταφορά.
                    if row["IMMEDIATE_TRANSFER"].iloc[0] == True:
                        # το row["DATE"] είναι datetime object, η sql περνάει τα
                        # dates ως strings οπότε το μεταρέπω σε string πριν το περάσω στην βάση
                        # με την database.add_earning_entry το date() επιστρέφει μόνο την ημερομηνία
                        # και σβήνει το time
                        date = str(row["DATE"].iloc[0].date())
                        # Currency is in GBP OR USD
                        if row["CURRENCY"].iloc[0] == "GBP" or row["CURRENCY"].iloc[0] == "USD":
                            original_profit, converted_profit = utils.convert_currency_for_profits(row)
                            if converted_profit is None:
                                st.toast(body=original_profit, icon="⚠️", duration="long")
                            else:
                                database.add_earning_entry(
                                    row["CATEGORY"].iloc[0],
                                    converted_profit,
                                    row["DESCRIPTION"].iloc[0],
                                    row["ROI"].iloc[0],
                                    row["NOTES"].iloc[0],
                                    date,
                                    original_profit
                                )
                                                        

                            database.delete_pending_earning_entry(id_selection)
                            st.rerun()
                        else:
                            database.add_earning_entry(
                                    row["CATEGORY"].iloc[0],
                                    row["PROFIT"].iloc[0],
                                    row["DESCRIPTION"].iloc[0],
                                    row["ROI"].iloc[0],
                                    row["NOTES"].iloc[0],
                                    date,
                                    None
                                )
                                                        
                            database.delete_pending_earning_entry(id_selection)
                            st.rerun()    

                    # Το entry χρειάζεται περαιτέρω επεξεργασία οπότε
                    # ανοίγει το form για να συμπληρωθούν τα δεδομένα
                    else:
                        if row["CURRENCY"].iloc[0] == "GBP" or row["CURRENCY"].iloc[0] == "USD":
                            original_profit, converted_profit = utils.convert_currency_for_profits(row)
                            if converted_profit is None:
                                st.toast(body=original_profit, icon="⚠️", duration="infinite")
                                original_profit = None
                            open_add_earning_entry_form(id_selection, converted_profit, row["DESCRIPTION"].iloc[0], row["ROI"].iloc[0], row["NOTES"].iloc[0], row["DATE"].iloc[0], original_profit)
                        else:
                            open_add_earning_entry_form(id_selection, row["PROFIT"].iloc[0], row["DESCRIPTION"].iloc[0], row["ROI"].iloc[0], row["NOTES"].iloc[0], row["DATE"].iloc[0],  None)
                        
                        
                        # Καθέ φορα όπου αλλάζει το key του widget γίνεται εκ νέου
                        # generate το st.selectbox οπότε δεν κρατάει την πάλια του τιμή
                        # άρα ξαναεπιστρέφει στον index = None, οπότε δεν συμπίτπτουν
                        # δύο st.dialog ταυτόχρονα.
                        increment_key_for_multiselect()
            # Πίνακα pendings_earnings
            edited_df = st.data_editor(
                dataframe_pending_entries,
                hide_index=True,
                num_rows="delete",
                placeholder="",
                column_order=["DATE", "CATEGORY", "PROFIT", "CURRENCY", "DESCRIPTION", "ROI",  "NOTES"],
                column_config={
                    "PROFIT": st.column_config.Column("PROFIT EST."),
                    "CURRENCY": st.column_config.Column("CURRENCY", alignment="center"),
                    "ROI": st.column_config.ProgressColumn(min_value=0, max_value=100, format="%.1f%%"),
                    "DATE": st.column_config.DateColumn("DATE OF SALE",format="DD/MM/YYYY",help="DD/MM/YYYY"),
                    "ID": None,
                    "IMEDIATE_TRASNFER": st.column_config.Column("IMEDIATE TRASNFER"),
                }
            )
            deleted_ids = set(dataframe_pending_entries['ID'].to_list()) - set(edited_df['ID'].to_list())
            
            if deleted_ids:
                for id in deleted_ids:
                    database.delete_pending_earning_entry(id)
                st.rerun()
                


    # ROI Calculator και Calculator
    
    roi, calc = st.columns(2)
    with roi:
        with st.container(border=True):
            st.subheader("ROI Calculator")
            # Menu button από το οποίο επιλέγει ο χρήστης με ποιό τρόπο θα υπολογιστεί το annualized ROI
            time_mode = st.menu_button(
                "Investment time",
                options=["Use Dates", "Use Length"],
                icon=":material/timer:", on_click=dates_or_lenght
            )
            # ROI calculator
            with st.form("roi_calculator_form", border=False, enter_to_submit=False):
                amount_invested = st.number_input("Amount Invested (€)", min_value=0.0, width=200)
                total_amount_received = st.number_input("Amount Returned (€)", min_value=0.0, width=200)

                # Aλλάζει δυναμικά με βάση την επιλογή του χρήστη
                if st.session_state.dates:
                    time_length = None
                    datecol1, datecol2 = st.columns([1,2])
                    with datecol1:
                        starting_date = st.date_input("From",width=180, value="2026-01-01")
                    with datecol2:
                        last_date = st.date_input("To",width=180, value="today")
                else:
                    last_date = 2
                    starting_date = 1
                    time_length = st.number_input("Investment Length (years)", value=1.0 ,min_value=0.0, step=0.5, width=200)
                submitted = st.form_submit_button("Calculate")
            # Workflow υπολογισμού ROI ανάλογα με την επιλογή του χρήστη
            if submitted and amount_invested != 0.0 and time_length != 0.0 and (last_date >= starting_date):
                if st.session_state.dates:
                    days = (last_date - starting_date).days
                    time_years = max(days / 365.25, 0.001)
                else:
                    time_years = max(float(time_length), 0.001)
                net_profit = total_amount_received - amount_invested
                roi = (net_profit / amount_invested) * 100
                annualized_roi = (((total_amount_received / amount_invested) ** (1 / time_years)) - 1) * 100
                st.session_state.net_profit = net_profit
                st.session_state.roi = roi
                st.session_state.annualized_roi = annualized_roi
            # Pop up μηνύματα σε περίπτωση όπου ο χρήστης δεν έχει εισχωρήσει σωστά τα δεδομένα 
            elif submitted and amount_invested == 0.0:
                st.toast(body=" Amount Invested must be greater than zero!", icon="⚠️", duration="infinite")
            elif submitted and time_length == 0.0:
                st.toast(body=" Investment Length must be greater or equal to 1.0", icon="⚠️", duration="infinite")
            elif submitted and (last_date < starting_date):
                st.toast(body=" The 'To' date cannot be before the 'From' date!", icon="⚠️", duration="infinite")

            # Αποτέλεσματα
            if st.session_state.net_profit != None: 
                net_profit = 0
                col_res1, col_res2, col_res3 = st.columns(3)
                with col_res1:
                    st.metric("Net Profit", f"{st.session_state.net_profit:,.2f}€", delta=f"{st.session_state.net_profit:,.2f}€", border=True)
                with col_res2:
                    st.metric("ROI (%)", f"{st.session_state.roi:.2f}%", delta=f"{st.session_state.roi:.2f}%", border=True)
                with col_res3:
                    st.metric("Annualized ROI (%)", f"{st.session_state.annualized_roi:.2f}%", delta=f"{st.session_state.annualized_roi:.2f}%", border=True)

    with calc:
        with st.form("calculator", border=True, enter_to_submit=False):
            st.subheader("Calculator")
            st.caption("Availiable functions: additon(+), substraction(-), multiplication(×)")
            first_number = st.number_input("",width=200, key="first_number")
            second_number = st.number_input("",width=200, key="second_number")
            option_map = { 
                "+" : "addition",
                "-": "substraction",
                "×": "multiplication",
                "÷": "division"
            }

            func_choice = st.pills("Select an operation", option_map, selection_mode="single")
            submitted = st.form_submit_button("Calculate")

            if submitted and func_choice != None:
                result = 0
                if option_map[func_choice] == "addition":
                    result = first_number + second_number
                elif option_map[func_choice] == "substraction":
                    result = first_number - second_number
                elif option_map[func_choice] == "multiplication":
                    result = first_number * second_number
                elif option_map[func_choice] == "division":
                    result = first_number / second_number
                st.session_state.calc_res = result
            
            if st.session_state.calc_res != None:
                st.metric(label="Result", value=f"{st.session_state.calc_res:,.2f}", border=True, width=200)
            if submitted and func_choice == None:
                st.toast(body="Select a calculation method...",  icon="⚠️", duration="infinite")
    

            
   

    barcol1, barcol2 = st.columns(2)    
    
    #  ----------    BAR CHART ΓΙΑ GROSS & NET PROFITS PER YEAR    ----------
    
    with barcol1:
        data_gross = database.get_gross_profit_each_year()
        data_net = database.get_total_net_profit_of_each_year()
        if (not data_gross) or (not data_net):
            st.stop()
        
        with st.container(border=True):
            figure = go.Figure()
            df_merged_gross_net = utils.get_gross_net_profit_for_each_year_merged()
            
            st.subheader("Gross & Net Profits Per Year")
            figure.add_trace(go.Bar(
                    x=df_merged_gross_net["YEAR"].to_list(),
                    y=df_merged_gross_net["GROSS"].to_list(),
                    name='Gross Profit',
                    hovertemplate="<b>Gross Profits</b><br>Year: %{x}<br>Amount: %{y}<extra></extra>",
                    marker=dict(
                        color='#0B132B',
                        line=dict(color="#3B82F6", width=1.5)   
                    )
                )
            )

            
            figure.add_trace(go.Bar(
                    x=df_merged_gross_net["YEAR"].to_list(),
                    y=df_merged_gross_net["NET"].to_list(),
                    name="Net Profit",
                    hovertemplate="<b>Net Profits</b><br>Year: %{x}<br>Amount: %{y}<extra></extra>",
                    marker=dict(
                        color='#0E1F1F',
                        line=dict(color="#10B981", width=1.5)  
                    )
                    
                )
            )
            figure.update_yaxes(title_font=dict(size=22), tickfont=dict(size=18, color="#94A3B8"), tickprefix="€")
            figure.update_xaxes(title_font=dict(size=22), tickfont=dict(size=18, color="#94A3B8"), type="category")
            figure.update_traces(textposition="outside", textfont_size=15, marker_cornerradius=10)
            figure.update_layout(
                hoverlabel=dict(
                    bgcolor="#292A33",
                    bordercolor="white",
                    font_size=16,
                    font_family='Inter, -apple-system, BlinkMacSystemFont, Segoe UI, Roboto, sans-serif',
                    font_shadow="1px 1px 10px white"
                ),
                legend=dict(
                    font=dict(size=15)
                )           
            )
            
            st.plotly_chart(figure)   

            

    
    #  ----------    LINE CHART ΓΙΑ EARNINGS VS COSTS & LOSSES PER YEAR    ----------

    with barcol2:
        with st.container(border=True):
                
            st.subheader("Earnings vs. Costs & Losses (Annual Comparison)")
            
            # Συνολικό gross profit για κάθε χρόνο 
            data_gross = database.get_gross_profit_each_year()
            # Συνολικό πόσο για costs & losses για κάθε χρόνο
            data_costs = database.get_cost_losses_each_year()
              

            dataframe_earnigns_cost_losses = pd.DataFrame(data_gross, columns=['YEAR', 'EARNINGS'])
            data_costs_df = pd.DataFrame(data_costs, columns=["YEAR", "COSTS_LOSSES"])
            
            merged_dataframe_earnigns_cost_losses = pd.merge(dataframe_earnigns_cost_losses, data_costs_df, how="outer", on="YEAR").fillna(0.0)
           
            fig = go.Figure()
            # --- EARNINGS LINE ---
            fig.add_trace(
                go.Scatter(
                    x=merged_dataframe_earnigns_cost_losses["YEAR"],
                    y=merged_dataframe_earnigns_cost_losses["EARNINGS"],
                    name="Earnings",
                    mode="lines+markers",
                    line=dict(color="#10B981", width=3.5, shape="spline"),
                    marker=dict(size=8, color="#10B981", symbol="circle"),
                    fill="tozeroy",
                    fillcolor="rgba(16, 185, 129, 0.08)",
                    hovertemplate="<b>Earnings</b><br>Year: %{x}<br>Amount: %{y:,.2f}€<extra></extra>",
                )
            )
            # --- COSTS & LOSSES LINE ---
            fig.add_trace(
                go.Scatter(
                    x=merged_dataframe_earnigns_cost_losses["YEAR"],
                    y=merged_dataframe_earnigns_cost_losses["COSTS_LOSSES"],
                    name="Costs & Losses",
                    mode="lines+markers",
                    line=dict(color="#FB7185", width=3.5, shape="spline"),
                    marker=dict(size=8, color="#FB7185", symbol="circle"),
                    fill="tozeroy",
                    fillcolor="rgba(251, 113, 133, 0.08)",
                    hovertemplate="<b>Costs & Losses</b><br>Year: %{x}<br>Amount: %{y:,.2f}€<extra></extra>",
                )
            )
            # Εξατομικευση chart
            fig.update_layout(
                hovermode="x unified",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(l=20, r=20, t=60, b=20),
                xaxis=dict(
                    type="category",
                    tickfont=dict(size=18, color="#94A3B8"),
                    showgrid=False,
                    showline=True,
                    linecolor="#334155",
                    
                ),
                yaxis=dict(
                    tickfont=dict(size=18, color="#94A3B8"),
                    showgrid=True,
                    gridcolor="#1E293B",
                    zeroline=True,
                    zerolinecolor="#334155",
                    tickprefix="€"
                ),
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=1.02,
                    xanchor="right",
                    x=1,
                    font=dict(size=15, color="#E2E8F0"),
                ),
                
            )

            fig.update_layout(
                hoverlabel=dict(
                    bgcolor="#292A33",
                    bordercolor="white",
                    font_size=14
                )
            )

            
            st.plotly_chart(fig)
       
            
            
            
        





# ================================================================



#                      INVESTMENTS PAGE



# ================================================================






# Form καταχώρησης investment entry
@st.dialog("Add investment")
def open_add_investment_entry_form():
    with st.form("add investment"):
        date = st.date_input("Date", value=datetime.today())
        category = st.selectbox(
            label = "Select Platform", options=utils.get_categories(database.get_investments_categories),index=0,
            accept_new_options = True, help="Select/Add Category"
        )   
        entry = st.number_input("Amount (€)", min_value=0.0)
        description = st.text_input("Description", )
        quantity = st.number_input("Quantity", min_value=0.0)
        currency = st.selectbox(
            label = "Select Currency", options=utils.get_categories(database.get_investments_currencies), 
            index=0, 
            accept_new_options = True,
            help="Enter/Add your preferred currency code (EUR, USD etc)"
            )
        # Μετατρέπω το currency σε κεφαλαία
        currency = currency.upper()
        
        account = st.text_input("Account", value="account@mail.com")
        platform = st.selectbox(
            label = "Select Platform", options=utils.get_categories(database.get_investments_platforms),index=0,
            accept_new_options = True, help="Select/Add Category"
        )

        active = st.toggle("Active", value=True, key="active_toggle")
        
        submit = st.form_submit_button("Add")
            
        if submit:
            database.add_investment_entry(category, date, entry, description, quantity, currency, platform, account, active)
            st.rerun()


def render_investments():
    
    # Περίπτωση όπου οι πίνακες costs και losses είναι κενοί 
    if not(database.get_investments()):
        upload_file_container("required Investments CSV")
        st.stop()
    
    st.title("Investments")
    # Κάνω hide τα instruction τα οποία δίνει το streamlit στο text input (search query)
    st.markdown(
    """
    <style>
        div[data-testid="stTextInput"] [data-testid="InputInstructions"] {
            display: none;
        }
    </style>
    """
    ,unsafe_allow_html=True)

    topcol1, topcol2, topcol3, topcol4 = st.columns(4)
    
    
    # METRICS
    with topcol1:
        total_port_value, error_msg = database.get_sum_investments()
        if isinstance(total_port_value, float):
                # Network or API error
                if st.session_state.error_msg_for_conversions is not None:
                    st.toast(body=st.session_state.error_message_for_conversions,  icon="⚠️", duration="infinite")
                st.metric("Total amount invested", f"{total_port_value:,.2f}€", border=True, delta=utils.calculate_percentage_difference_for_investments(), format="percent", delta_description="vs. last month")
        else:
            st.toast(f"{total_port_value}", icon="⚠️", duration="infinite")
    
    with topcol2:
        result = database.get_investments_count()
        if result == 0:
            result = "-"
        st.metric("Asset Count", f"{result}", border=True, delta="Total Divesrified Assets", delta_color="off", delta_arrow="off")
    with topcol3:
        active_investments = database.get_investments_active_status()
        if active_investments[0] == 0:
            result = "-"
            result_2 = 0
        else:
            result = active_investments[0]
            result_2 = database.get_investments_platforms_w_active()[0]
        
            
        st.metric("Active Investments", f"{result}", border=True, delta=f"Across {result_2} Platforms", delta_color="off", delta_arrow="off")
    with topcol4:
        most_exposed_platform = utils.get_platform_w_biggest_exposure()
        if isinstance(most_exposed_platform, str):
            st.toast(f"{most_exposed_platform}", icon="⚠️", duration="infinite")
        elif isinstance(most_exposed_platform, list):
            st.metric("Primary Platform Exposure", f"{most_exposed_platform[1]}", border=True, delta=most_exposed_platform[0], delta_color="blue", delta_arrow="off", format="percent")  
        else:
            st.metric("Primary Platform Exposure", "-", border=True, delta="0", delta_color="blue", delta_arrow="off", format="percent")

    
    st.divider()
    
    top_left_col, _,top_right_col = st.columns([3.2, 5, 1.5], vertical_alignment="bottom")
    with top_left_col:
    
        with st.form("form", border=False):       
            fc1, fc2 = st.columns(2)
            with fc1:
                search_query = st.text_input("Search entry", placeholder="Search", label_visibility="collapsed")
            with fc2:
                submit_button = st.form_submit_button(":material/search:")
                if submit_button and search_query.strip():
                    render_search_query(search_query)       
        
                
    with top_right_col:
        btn_col1, btn_col2 = st.columns([0.6,1.8])
        with btn_col1:     
            dataframe_investments = utils.get_investments()
            dataframe_investments = dataframe_investments.drop(columns=["ID"])
            st.download_button(
                ":material/download:",
                dataframe_investments.to_csv(index=False),
                file_name="investments.csv",
                mime="text/csv",
                key="export_losses"
            )
        
    with btn_col2:
        if st.button(":material/arrow_insert: Add Investment", type="secondary"):
            open_add_investment_entry_form()          

    
    tablec, uploadc = st.columns([6, 1.7])

    with tablec:     
                        
        
        # Πίνακας investments
        dataframe_investments = utils.get_investments()
        if dataframe_investments.empty:
            st.write("There are no data.")
        else:
            edited_df = st.data_editor(
                dataframe_investments, 
                num_rows="delete",
                height=428,
                disabled=['ID', 'CATEGORY', 'DATE', 'ENTRY', 'DESCRIPTION', 'AMOUNT', 'CURRENCY', 'PLATFORM', 'ACCOUNT'],
                column_config={
                                "DATE" : st.column_config.DateColumn("DATE",format="DD/MM/YYYY", help="DD/MM/YYYY"),
                                "ID" : None,
                                "CATEGORY": st.column_config.MultiselectColumn(
                                    disabled=True,
                                    options=utils.get_categories(database.get_investments_categories),
                                    color = ['#3B82F6', '#06B6D4', '#F43F5E', '#6366F1', '#8B5CF6', '#EC4899', '#475569'],                                
                                ),
                                "ACCOUNT": None,
                                "CURRENCY": st.column_config.Column(alignment="center"),
                                "ACTIVE": st.column_config.CheckboxColumn(),
                                "ENTRY": st.column_config.NumberColumn("ENTRY (TOTAL)")
                            }, 
                hide_index=True
            )
            deleted_ids = set(dataframe_investments['ID'].to_list()) - set(edited_df['ID'].to_list())
            if deleted_ids:
                for id in deleted_ids:
                    database.delete_investment_entry(id)
                st.rerun()
                

            # Χρησιμοποιείτε έτσι ώστε να αλλάζει η τιμή της ACTIVE στο database
            df_w_active_value_change = edited_df.loc[dataframe_investments['ACTIVE'] != edited_df['ACTIVE']]
                        
            if not df_w_active_value_change.empty:
                for index, row in df_w_active_value_change.iterrows():
                    database.update_investment_entry_ACTIVE(row["ID"], row["ACTIVE"])
                
                st.rerun()

    with uploadc:
        with st.container(border=True, height=428):
            upload_container_for_individual_page()

    # ----------    LINE CHART PORTOFOLIO VALUE    ----------
    with st.container(border=True):
        st.subheader("Portfolio Value")
        st.caption("Investments Over Time")
        dataframe_investments_for_chart = utils.get_investments_line_chart()
        dataframe_cumsum = dataframe_investments_for_chart["ENTRY"].cumsum()
        
            
        fig = go.Figure()
        fig.add_trace(
            go.Scatter(
                x=dataframe_investments_for_chart["DATE"],
                y=dataframe_cumsum,
                mode="lines+markers",
                name="Description",
                # Solid border line
                line=dict(color="#00d2ff", width=3, shape="linear"),  # smooth curve
                # Faded area
                fill="tozeroy",
                fillgradient=dict(
                    type="vertical",
                    colorscale=[
                        [0.0, "rgba(0, 210, 255, 0.00)"],  # 0% opacity (fades away)
                        [0.5, "rgba(0, 210, 255, 0.15)"],  # Soft tint in the middle
                        [1.0, "rgba(0, 210, 255, 0.45)"],  # Stronger accent near the line
                    ],
                ),
                marker=dict(
                    size=7,
                    color="#00d2ff",
                    line=dict(width=2, color="#ffffff"),  # Clean white center/ring
                ),
                hovertemplate=(
                    "<b>%{customdata[0]}</b><br>"
                    "Date: %{x}<br>"
                    "Total Value: %{y:,.2f}€<br>"
                    "Quantity: %{customdata[2]}<br>"
                    "Platform: %{customdata[1]}<extra></extra>"
                ),
                customdata=dataframe_investments_for_chart[["DESCRIPTION", "PLATFORM", "QUANTITY"]],
            )
        )

            
        fig.update_layout(
                autosize=True,   
                 
                paper_bgcolor="rgba(14, 17, 23, 0)",
                plot_bgcolor="rgba(14, 17, 23, 0)",
               
                
                margin=dict(l=40, r=40, t=50, b=40), # Increased left/right margins to prevent clipping
            )
        fig.update_yaxes(title_font=dict(size=22), tickfont=dict(size=18, color="#94A3B8"), tickprefix="€")
        fig.update_xaxes(title_font=dict(size=22), tickfont=dict(size=18, color="#94A3B8"), automargin=False, tickformat="%d %b %Y")
        fig.update_layout(
            hoverlabel=dict(
                bgcolor="#292A33",
                bordercolor="white",
                font_size=16,
                font_family='Inter, -apple-system, BlinkMacSystemFont, Segoe UI, Roboto, sans-serif',
            ),
            legend=dict(
                font=dict(size=15)
            ),
            hovermode="closest"          
        )   
        st.plotly_chart(fig, use_container_width=True)    
            
                              

# Άναλογα με την σελίδα καλείτε η function
# η οποία αντιπροσωπεύει την κάθε μια
if st.session_state.page == "Dashboard":
    render_dashboard()
elif st.session_state.page == "Costs&Losses":
    render_costs_losses()
elif st.session_state.page == "Earnings":
    render_earnings()
elif st.session_state.page == "Investments":
    render_investments()

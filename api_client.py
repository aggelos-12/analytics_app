import requests
import streamlit as st
import token_storage


def api_call(method ,url, **kwargs):
    try:
        return requests.request(method ,url=url, timeout=50, **kwargs)
    except requests.exceptions.Timeout:
        st.error(icon=":material/search_activity:", body="The authentication server took too long to respond. Please try again.")
    except requests.exceptions.ConnectionError:
        st.error(icon=":material/cloud_off:", body="Could not connect to the authentication server.")
    except requests.exceptions.RequestException:
        st.error(icon=":material/error:", body="There was an error. Please try logging in later.")

    return None

# Χρησιμοποιείτε για να ελέγξει ένα stored token στον υπολογιστή του χρήστη
def validate_token(token: str):
    try:
        return requests.get("https://fast-api-auth-fluw.onrender.com/users/me", headers={"Authorization": f"Bearer {token}"}, timeout=50), None
    except requests.exceptions.Timeout as e:
        return None, e
    except requests.exceptions.ConnectionError as e:
        return None, e
    except requests.exceptions.RequestException as e:
        return None,e
    

    

import requests
import streamlit as st

def api_call(method ,url, **kwargs):
    try:
        return requests.request(method ,url=url, timeout=10, **kwargs)
    except requests.exceptions.Timeout:
        st.error(icon=":material/search_activity:", body="The authentication server took too long to respond. Please try again.")
    except requests.exceptions.ConnectionError:
        st.error(icon=":material/cloud_off:", body="Could not connect to the authentication server.")
    except requests.exceptions.RequestException:
        st.error(icon=":material/error:", body="There was an error. Please try logging in later.")

    return None
        
import keyring
from pathlib import Path
import json

# Αποθηκεύει το JWT token στο PC του χρήστη μέσω του OS
def save_token(token: dict):
    # Conditions
    if isinstance(token, dict) is False:
            raise ValueError("Error")
    elif token.get("access_token") is None or token.get("token_type") is None:
        raise ValueError("Error")
    elif (isinstance(token.get("access_token"), str) == False) or (isinstance(token.get("token_type"), str) == False):
        raise ValueError("Error")
    elif (len(token.get("access_token")) == 0):
        raise ValueError("Error")
    elif (token.get("token_type") != "bearer"):
        raise ValueError("Error")
    else:
        
        keyring.set_password("analytics_app", "access_token", token.get("access_token"))
   
# Φορτώνει το stored JWT token από το PC του χρήστη
def load_token():
    return keyring.get_password("analytics_app", "access_token")
    
# Διαγράφει το αποθηκεμένο JWT token (αν υπάρχει)
def delete_token():
    if load_token() is not None:
        keyring.delete_password("analytics_app", "access_token")
    
   
    
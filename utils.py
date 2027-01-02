import database
import pandas as pd
from datetime import datetime, timedelta
import streamlit as st
import pandas as pd

current_year = datetime.now().year




def calculate_percentage_difference_year_to_year(func):
    # Τύπος για υπολογισμός διαφοράς ποσοστού : ((new value - old value) / abs(old value)) * 100
    # Δεν πολλαπλασίαζω με το 100 διότι το κάνει αυτόματα η st.metric 
    current_value = func(current_year)
    past_value = func(current_year - 1)
    
    # Σε περίπτωση που είναι άδεια η βάση δεδομένων
    if past_value == 0:
        return None
    percentage_diff = ((current_value - past_value) / abs(past_value))
    return percentage_diff


def calculate_percentage_difference_for_gross_profit():
    # Τύπος για υπολογισμός διαφοράς ποσοστού : ((new value - old value) / abs(old value)) * 100
    # Δεν πολλαπλασίαζω με το 100 διότι το κάνει αυτόματα η st.metric 
    current_value = database.get_total_gross_profit_year()
    print(current_value)
    past_value = database.get_gross_profit_except_current_year(current_year)
    print(past_value)
    if past_value == 0:
        return 0
    percentage_diff = ((current_value - past_value) / abs(past_value))
    return percentage_diff

def calculate_percentage_difference_for_net_profit():
    # Τύπος για υπολογισμός διαφοράς ποσοστού : ((new value - old value) / abs(old value)) * 100
    # Δεν πολλαπλασίαζω με το 100 διότι το κάνει αυτόματα η st.metric 
    current_value = database.get_total_net_profit_of_a_year()
    print(current_value)
    past_value = database.get_total_net_profit_except_current_year(current_year)
    print(past_value)
    if past_value == 0:
        return 0
    percentage_diff = ((current_value - past_value) / abs(past_value))
    return percentage_diff



def calculate_percentage_difference_for_costs():
    # Τύπος για υπολογισμός διαφοράς ποσοστού : ((new value - old value) / abs(old value)) * 100
    # Δεν πολλαπλασίαζω με το 100 διότι το κάνει αυτόματα η st.metric 
    current_value = database.get_total_costs_year()
    past_value = database.get_total_costs_except_current_year(current_year)
    if past_value == 0:
        return None
    percentage_diff = ((current_value - past_value) / abs(past_value))
    return percentage_diff

def calculate_percentage_difference_for_losses():
    # Τύπος για υπολογισμός διαφοράς ποσοστού : ((new value - old value) / abs(old value)) * 100
    # Δεν πολλαπλασίαζω με το 100 διότι το κάνει αυτόματα η st.metric 
    current_value = database.get_total_losses_year()
    past_value = database.get_total_losses_except_current_year(current_year)
    if past_value == 0:
        return None
    percentage_diff = ((current_value - past_value) / abs(past_value))
    return percentage_diff

def calculate_percentage_difference_for_costs_and_losses():
    # χρησιμοποιώ τα προηγούμενα ποσοστά για να υπολογίζω την
    # διαφορά για το ολικό costs&losses
    # Tύπος : (cost% * (total_costs_except_current_year/costs_and_losses_except_current_year)) * (loss% * (total_losses_except_current_year/costs_and_losses_except_current_year))
    cost_percentage_diff = calculate_percentage_difference_for_costs()
    loss_percentage_diff = calculate_percentage_difference_for_losses()
    
    if (cost_percentage_diff == None) or (loss_percentage_diff == None):
        return None
    
   
    total_costs = database.get_total_costs_except_current_year(current_year)
    total_losees = database.get_total_losses_except_current_year(current_year)
    total_costs_losses = total_costs + total_losees

    cost_weight = total_costs/total_costs_losses
    loss_weight = total_losees/total_costs_losses

    percentage_diff = (cost_percentage_diff * cost_weight) + (loss_percentage_diff * loss_weight)

    return percentage_diff


def calculate_percentage_difference_for_investments():
    today = datetime.today()
    # Μπορώ να αποθηκεύσω τον ακριβώς προηγούμενο μήνα αρκεί
    # μόνο να τροποποιήσω την ημερομινία ώστε να έχει ως μέρα 
    # την πρώτη μέρα του τωρινού μήνα και μετά να αφαιρέσω μία
    # μέρα απο αυτήν έτσι ώστε να πάει στον ακριβώς προηγούμενο
    # μήνα
    last_month_date = today.replace(day=1) - timedelta(days=1)
    last_month = last_month_date.strftime("%m")
    # Αποθηκεύω και τον χρόνο διότι αν ο μήνας είναι ο
    # ιανουάριος ο ακριβώς προοηγούμενος είναι ο δεκέμβριους του
    # προηγούμενου χρόνου
    last_months_year = last_month_date.year

    # Τύπος για υπολογισμός διαφοράς ποσοστού : ((new value - old value) / abs(old value)) * 100
    # Δεν πολλαπλασίαζω με το 100 διότι το κάνει αυτόματα η st.metric 
    current_value, error_message1 = database.get_investments_for_current_month(today.strftime("%m"), today.year)
    past_value, error_message2 = database.get_investments_for_current_month(last_month, last_months_year)

    if isinstance(error_message1, str):
        st.session_state.error_msg_for_conversions = error_message1

    if isinstance(error_message2, str):
        st.session_state.error_msg_for_conversions = error_message2
    
    if current_value == None or past_value == None:
        return None
    if past_value == 0:
        return None
    # Error from conversion rates
    if isinstance(current_value, str) or isinstance(past_value, str):
        return None
    percentage_diff = ((current_value - past_value) / abs(past_value))
    return percentage_diff


# Επιστρέφει τον πίνακα ΕARNINGS ως panas dataframe
def get_earnings():
    # ο πίνκας ΕARNINGS σε μορφή [(element1), (element1)]
    data_earnings = database.get_earnings()
    # μετατρέπεται σε τύπο pandas
    dataframe_earnings = pd.DataFrame(data_earnings, columns=['ID', 'CATEGORY', 'PROFIT', 'DESCRIPTION', 'ROI', 'NOTES', 'DATE', 'ORIGINAL_AMOUNT'])
    #Σε περίπτωση όπου ο πίνακας είναι άδειος, διαγράφεται η στήλη ID
    if dataframe_earnings.empty:
        dataframe_earnings = dataframe_earnings.drop(columns=['ID'])
        return dataframe_earnings
    # μετατρέπω την DATE στήλη σε datetime αντικείμενο, επιπλέον βάζω format mixed, δίοτι όταν
    # ο χρήσης προσθέτει ένα entry από το st.data_editor δεν θα έχει το ίδιο format με αυτό που
    # έχει θέσει η βάση οπότε έτσι θα μπορέσει η to_datetime να είναι δυναμική όταν αλλάζει
    # το date string σε datetime αντικείμενο
    dataframe_earnings['DATE'] = pd.to_datetime(dataframe_earnings['DATE'], format='mixed')
    # ταξινομώ το dataframe με βάση την ημερομηνία
    dataframe_earnings = dataframe_earnings.sort_values(by="DATE", ascending=False)
    return dataframe_earnings

# Επιστρέφει τον πίνακα LOSSES ή COSTS ως panas dataframe
def get_losses_or_costs(choice):
    if choice == "losses":
        # Αποθηκεύω όλα τα losses
        data_losses = database.get_losses()
        # Τα μετατρέπω σε pandas δεδομένα
        dataframe_losses = pd.DataFrame(data_losses, columns=['ID', 'CATEGORY', 'LOSS', 'DESCRIPTION', 'DATE', 'NOTES'])
        #Σε περίπτωση όπου ο πίνακας είναι άδειος, διαγράφεται η στήλη ID
        if dataframe_losses.empty:
            return dataframe_losses.drop(columns=['ID'])
        # Η στήλη DATE είναι τύπος str, επιπλέον έχει formats 
        # ( '2024-05-01 00:00:00' από το πίνακα sql και '2024-05-01' από το κουμπί add loss)
        # Μετατρέπω τα strings σε datetime τύπο με format='mixed' ώστε να διαβαστούν σωστά όλα τα formats,
        # επιτρέποντας στο st.column_config.DateColumn να τα μορφοποιήσει σε 'DD-MM-YYYY' στο UI
        dataframe_losses['DATE'] = pd.to_datetime(dataframe_losses['DATE'], format='mixed')
        dataframe_losses = dataframe_losses.sort_values(by='DATE', ascending=False)
        return dataframe_losses
    else:
        data_costs = database.get_costs()
        dataframe_costs = pd.DataFrame(data_costs, columns=['ID','DATE', 'COST', 'DESCRIPTION', 'CATEGORY', 'NOTES']) 
        #Σε περίπτωση όπου ο πίνακας είναι άδειος, διαγράφεται η στήλη ID
        if dataframe_costs.empty:
            return dataframe_costs.drop(columns=['ID'])
        dataframe_costs['DATE'] = pd.to_datetime(dataframe_costs['DATE'], format='mixed')
        dataframe_costs = dataframe_costs.sort_values(by='DATE', ascending=False)
        return dataframe_costs

# Επιστρέφει τον πίνακα INVESTMENTS ως pandas dataframe
def get_investments():
    #current_date = datetime.today()
    data_investments = database.get_investments()
    data_investments = pd.DataFrame(data_investments, columns=['ID', 'CATEGORY', 'DATE', 'ENTRY', 'DESCRIPTION', 'QUANTITY', 'CURRENCY', 'PLATFORM', 'ACCOUNT', 'ACTIVE'])
    data_investments['DATE'] = pd.to_datetime(data_investments['DATE'], format='mixed')
    
    #Σε περίπτωση όπου ο πίνακας είναι άδειος, διαγράφεται η στήλη ID
    if data_investments.empty:
        return data_investments.drop(columns=['ID'])
    
    # φιλτράρω τα δεδομένα έτσι ώστε να επιστρέφονται μόνο οι επενδύσεις οι οποίες είναι
    # ακόμα ενεργές βάση ημερομηνίας
    
    data_investments = data_investments.sort_values(by='DATE')
    return data_investments

# Επιστρέφει τον πίνακα INVESTMENTS ως panas dataframe με τις στήλες "DATE", "ENTRY", "DESCRIPTION", "CURRENCY"
def get_investments_line_chart():
    current_date = datetime.today()
    dataframe_investments_for_chart, error_msg = database.get_investments_for_line_chart()
    if error_msg is not None:
        st.session_state.error_msg_for_conversions = error_msg
    dataframe_investments_for_chart = pd.DataFrame(dataframe_investments_for_chart, columns=["DATE", "ENTRY", "DESCRIPTION", "PLATFORM", "QUANTITY"])
    dataframe_investments_for_chart["DATE"] = pd.to_datetime(dataframe_investments_for_chart["DATE"], format="mixed")
    
    
    return dataframe_investments_for_chart

# Επιστρέφει τον πίνακα PENDING_EARNINGS ως panas dataframe
def get_pending_earnings():
    data_pending_earnings = database.get_pending_earnings()
    dataframe_pending_earnings = pd.DataFrame(data_pending_earnings, columns=['ID', 'CATEGORY', 'PROFIT', 'DESCRIPTION', 'ROI', 'NOTES', 'DATE', 'IMMEDIATE_TRANSFER', 'CURRENCY'])
    #Σε περίπτωση όπου ο πίνακας είναι άδειος, διαγράφεται η στήλη ID
    if dataframe_pending_earnings.empty:
        return dataframe_pending_earnings.drop(columns=['ID'])
    
    dataframe_pending_earnings['DATE'] = pd.to_datetime(dataframe_pending_earnings['DATE'], format='mixed')
    dataframe_pending_earnings = dataframe_pending_earnings.sort_values(by="DATE", ascending=False)
    return dataframe_pending_earnings

# Επιστρέφει το σύνολο του πίνακα PENDING_EARNINGS με live rate conversions
def get_pending_earnings_total_sum():
    data_pending_earnings = database.get_pending_earnings()
    dataframe_pending_earnings = pd.DataFrame(data_pending_earnings, columns=['ID', 'CATEGORY', 'PROFIT', 'DESCRIPTION', 'ROI', 'NOTES', 'DATE', 'ISEVENT', 'TOTAL_ROI', 'IMMEDIATE_TRANSFER', 'DATE_OF_EVENT', 'CURRENCY'])
    usd_to_eur, gbp_to_eur  = database.get_exchange_rates()
    if isinstance(usd_to_eur, str):
        return " Unable to fetch live exchange rates. Pending Earnings total is not converted to EUR right now. Please try again shortly.", dataframe_pending_earnings["PROFIT"].sum()
    else:
        rates = {
            "USD": usd_to_eur,
            "EUR": 1.0,
            "GBP": gbp_to_eur
        }
        return (dataframe_pending_earnings["PROFIT"] * dataframe_pending_earnings["CURRENCY"].map(rates).fillna(1.0)).sum(), None


    


# Επιστρέφει κατηγορίες πινάκων
def get_categories(func):
    data_categories = func()
    data_categories = [element[0] for element in data_categories]
    return data_categories

def get_platform_w_biggest_exposure():
    data, error_msg = database.get_most_exposed_platform()
    if error_msg is not None:
        st.session_state.error_msg_for_conversions = error_msg
    if len(data) == 0:
        return None
    
    df = pd.DataFrame(data, columns=["TOTAL", "PLATFORM"])
    rows, columns = df.shape
    if rows >= 1:
        total_sum_of_investments, error_msg = database.get_sum_investments()
        if error_msg is not None:
            st.session_state.error_msg_for_conversions = error_msg
        platforms_part = df["TOTAL"][0]
        result = [platforms_part/total_sum_of_investments, df["PLATFORM"][0]]
        return result
    
        

# Συγχέει τα κόστη και τις ζημιές ανα κατηγορία σε ενα dataframe
# και βρίσκει το συνολίκο ποσό ανα κατηγορία
def merge_cost_and_losses():
    data = database.merge_costs_and_losses()
    data = pd.DataFrame(data,columns=['CATEGORY', 'AMOUNT'])
    return data

# Επιστρέφει τα κόστη του τωρινού μήνα, summed ανα κατηγορία
def get_costs_for_donut_chart():
    data = database.get_costs_for_current_month(datetime.today().strftime("%m"), datetime.today().year)
    data = pd.DataFrame(data, columns=['CATEGORY', 'AMOUNT'])
    return data

# Επιστρέφει το gross και net profit 
# για κάθε χρόνο σε ένα κοινό πίνακα
def get_gross_net_profit_for_each_year_merged():
    data_gross = database.get_gross_profit_each_year()
    data_net = database.get_total_net_profit_of_each_year()

    df_gross = pd.DataFrame(data_gross, columns=["YEAR", "GROSS"])
    df_net = pd.DataFrame(data_net, columns=["YEAR", "NET"])

    df3 = pd.merge(df_gross, df_net, on="YEAR", how="outer")
    df3 = df3.fillna(0)
    return df3

# Format function για τα CSVs
@st.cache_data(show_spinner=False)
def add_template_row(dataframe,table):
    if table == "earnings":
        template_row = pd.Series({ 
            "CATEGORY": "your category",
            "PROFIT": 0,
            "DESCRIPTION": "your description",
            "ROI" :0,
            "NOTES": "your notes",
            "DATE": "yyyy/mm/dd",
            "ORIGINAL_AMOUNT": "1 $"
        })
    elif table == "costs":
        template_row = pd.Series({ 
            "DATE": "yyyy/mm/dd",
            "COST": 0.0,
            "DESCRIPTION": "your description",
            "CATEGORY": "your category",
            "NOTES": "your notes"
            
        })
    elif table == "losses":
        template_row = pd.Series({
            "CATEGORY": "your category",
            "LOSS": 0.0,
            "DESCRIPTION": "your description", 
            "DATE": "yyyy/mm/dd",
            "NOTES": "your notes"
            
        })
    elif table == "investments":
        template_row = pd.Series({
            "CATEGORY": "your category",
            "DATE": "yyyy/mm/dd",
            "ENTRY": 0.0,
            "DESCRIPTION": "your description", 
            "AMOUNT": 0,
            "CURRENCY": "EUR",
            "PLATFORM": "your platform",
            "ACCOUNT": "your account",
            "ACTIVE": 1
        })
    elif table == "pearnings":
        template_row = pd.Series({ 
            "CATEGORY": "your category",
            "PROFIT": 0.0,
            "DESCRIPTION": "your description",
            "ROI" :0,
            "NOTES": "your notes",
            "DATE": "yyyy/mm/dd",
            "IMMEDIATE_TRANSFER": 1,
            "CURRENCY": "EUR"
        })        


    dataframe = pd.concat([dataframe,template_row.to_frame().T])
    return dataframe



def download_csv(table):
    
    if table == "earnings":
        dataframe = get_earnings()
        if dataframe.empty:
            dataframe = add_template_row(dataframe, "earnings")
            return dataframe
    elif table == "costs":
        dataframe = get_losses_or_costs("costs")
        if dataframe.empty:
            dataframe = add_template_row(dataframe, "costs")
            return dataframe

    elif table == "pearnings":
        dataframe = get_pending_earnings()
        if dataframe.empty:
            dataframe = add_template_row(dataframe, "pearnings")
            return dataframe
    elif table == "losses":
        dataframe = get_losses_or_costs("losses")
        if dataframe.empty:
            dataframe = add_template_row(dataframe, "losses")
            return dataframe
    elif table == "investments":
        dataframe = get_investments()
        if dataframe.empty:
            dataframe = add_template_row(dataframe, "investments")
            return dataframe
        
    return dataframe.drop(["ID"], axis=1)


# Κάνει merge τα costs και τα losses
# και επεξεργάζεται τα δεδομένα έτσι
# ώστε να ταιριάζουν με τις προυποθέσεις
# του donut chart
def format_donut_chart_data(df):
    
    
    # 6% threshold
    percentage_threshold = (df["AMOUNT"].sum() * 6) / 100
    

    # filtered df στο οποίο περιλαμβάνονται οι κατηγορίες 
    # οι οποίες έχουν μικρότερο ποσοστό συμμετοχης από 6%
    new_df = df[df["AMOUNT"] < percentage_threshold]

    # Εαν καμία κατηγορία δεν έχει ποσοστό συμμετοχής μικρότερο απο 6%
    if new_df.empty:
        return df

    # Συνολικό ποσό για την νέα κατηγορία OTHER
    other_sum_amount = new_df['AMOUNT'].sum()

    # Περιλαμάνοται μόνο οι κατηγίες που έχουν ποσοστό συμμετοχής μεγαλύτερο από 6%
    df = df[df["AMOUNT"] >= percentage_threshold]
    # Η OTHER κατηγορία
    new_df2 = pd.DataFrame({"CATEGORY": ["OTHER"], "AMOUNT": [other_sum_amount]})
    
    # Τελικό df
    final_df = pd.concat([df,new_df2], ignore_index=True)
    return final_df

# Convert τα profits σε ευρώ πρήν τα προσθέσει στον πίνακα earnings
def convert_currency_for_profits(row):
    usd_to_eur, gbp_to_eur  = database.get_currency_rates_conversion()
    # Network error or API error
    if isinstance(usd_to_eur, str):
        return " Unable to fetch live exchange rates. Please enter the EUR amount manually or try again shortly.", None
    else:
        if row["CURRENCY"].iloc[0] == "GBP":
            original_profit = f"{row["PROFIT"].iloc[0]}" + " £"
            converted_profit = round(row["PROFIT"].iloc[0] * gbp_to_eur, 2)
        else:
            original_profit = f"{row["PROFIT"].iloc[0]}" + " $"
            converted_profit = round(row["PROFIT"].iloc[0] * usd_to_eur, 2)
    return original_profit, converted_profit



def delete_all():
    database.delete_all_costs_entry()
    database.delete_all_earnings_entry()
    database.delete_all_investments_entry()
    database.delete_all_losses_entry()
    database.delete_all_pending_earnings_entry()


if __name__=='__main__':
    print(get_costs_for_donut_chart())
    
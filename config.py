import streamlit as st

# Gym & Fitness Membership Portal with QR Attendance
# Tries to load from Streamlit Secrets first (for Cloud Deployment), 
# otherwise falls back to your Aiven credentials (for local testing).

try:
    DB_HOST = st.secrets["DB_HOST"]
    DB_PORT = st.secrets["DB_PORT"]
    DB_USER = st.secrets["DB_USER"]
    DB_PASSWORD = st.secrets["DB_PASSWORD"]
    DB_NAME = st.secrets["DB_NAME"]
except (FileNotFoundError, KeyError):
    # Fallback to local settings if secrets aren't available
    DB_HOST = "localhost"
    DB_PORT = 3306
    DB_USER = "root"
    DB_PASSWORD = "password"
    DB_NAME = "defaultdb"

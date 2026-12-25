
import pymysql
import streamlit as st

def get_connection():
    return pymysql.connect(
        host="localhost",
        user="root",
        password=st.secrets["mysql"]["password"],
        database="bihar_real_estate",
        port=3306
    )

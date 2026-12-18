import streamlit as st

st.set_page_config(page_title="SpendShield Test", page_icon="🛡️", layout="wide")

st.title("🛡️ SpendShield")
st.success("Streamlit is working!")

st.header("Financial Dashboard")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Balance", "₹65,814")
col2.metric("Income", "₹84,365")
col3.metric("Expenses", "₹24,500")
col4.metric("Savings", "₹37,711")

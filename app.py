import streamlit as st
import pandas as pd
import numpy as np

# --- Page Config ---
st.set_page_config(page_title="Blinkit Dark Store AI", layout="wide", page_icon="⚡")

# --- Load Data ---
@st.cache_data
def load_data():
    # Load the simulation results we generated in Phase 3
    df = pd.read_csv('dark_store_simulation_results.csv')
    # If date is in the dataframe, make sure it's a datetime object
    if 'date' in df.columns:
        df['date'] = pd.to_datetime(df['date'])
    return df

df = load_data()

# --- Sidebar Controls ---
st.sidebar.image("https://upload.wikimedia.org/wikipedia/commons/2/25/Blinkit_logo.png", width=150)
st.sidebar.title("Dark Store Controls")

# Select Store
store_list = df['store'].unique()
selected_store = st.sidebar.selectbox("Select Dark Store ID:", store_list)

# Select Category
category_list = ['All'] + list(df['product_category'].unique())
selected_category = st.sidebar.selectbox("Select Product Category:", category_list)

# --- Filter Data ---
store_data = df[df['store'] == selected_store]
if selected_category != 'All':
    store_data = store_data[store_data['product_category'] == selected_category]

# --- Main Dashboard ---
st.title(f"⚡ AI Inventory Manager: Store #{selected_store}")
st.markdown("Live Demand Forecast & Perishability Tracking")

# --- KPI Metrics ---
total_demand = store_data['Actual_Demand'].sum()
total_wastage = store_data['Wastage_Units'].sum()
total_stockout = store_data['Stockout_Units'].sum()

wastage_rate = (total_wastage / total_demand) * 100 if total_demand > 0 else 0
stockout_rate = (total_stockout / total_demand) * 100 if total_demand > 0 else 0

col1, col2, col3 = st.columns(3)
col1.metric("Total Items Demanded", f"{total_demand:,.0f}")
col2.metric("Predicted Wastage (Overstock)", f"{total_wastage:,.0f} units", f"{wastage_rate:.2f}% Loss Rate", delta_color="inverse")
col3.metric("Predicted Stockouts (Understock)", f"{total_stockout:,.0f} units", f"{stockout_rate:.2f}% Missed Rate", delta_color="inverse")

st.divider()

# --- Chart: Actual vs Predicted Demand ---
st.subheader("📊 7-Day Demand vs. AI Forecast")

# Group by day to show a clean chart
if 'date' in store_data.columns:
    chart_data = store_data.groupby('date')[['Actual_Demand', 'Predicted_Stock_Level']].sum().tail(7)
else:
    # Fallback if date isn't carried over: just plot the last 50 rows
    chart_data = store_data[['Actual_Demand', 'Predicted_Stock_Level']].tail(50).reset_index(drop=True)

st.line_chart(chart_data)

# --- Expiry Risk Table ---
st.subheader("🚨 High Expiry Risk SKUs (Action Required)")
st.markdown("Items where AI predicts severe overstocking. Recommend pushing 10% discount on Blinkit app to liquidate.")

# Find items where predicted stock heavily exceeds actual demand
risk_items = store_data[store_data['Wastage_Units'] > 5].groupby(['item', 'product_category'])['Wastage_Units'].sum().reset_index()
risk_items = risk_items.sort_values(by='Wastage_Units', ascending=False).head(5)
risk_items.columns = ['Item ID', 'Category', 'Projected Wasted Units']

if not risk_items.empty:
    st.dataframe(risk_items, use_container_width=True)
else:
    st.success("No critical expiry risks detected for this selection!")
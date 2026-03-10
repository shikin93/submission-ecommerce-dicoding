import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st
from babel.numbers import format_currency

# Set Page Config
st.set_page_config(page_title="E-Commerce Performance Dashboard", layout="wide")
sns.set(style='dark')

# --- HELPER FUNCTIONS ---
def get_total_revenue_by_category(df):
    # Filter periode 2017 - 2018
    filtered_df = df[(df["order_purchase_timestamp"].dt.year >= 2017) & 
                     (df["order_purchase_timestamp"].dt.year <= 2018)]
    rev_df = filtered_df.groupby("product_category_name_english").price.sum().sort_values(ascending=False).reset_index()
    return rev_df.head(5)

def get_order_count_by_state(df):
    # Filter periode khusus tahun 2017
    filtered_df = df[df["order_purchase_timestamp"].dt.year == 2017]
    state_df = filtered_df.groupby("customer_state").customer_id.nunique().sort_values(ascending=False).reset_index()
    state_df.rename(columns={"customer_id": "customer_count"}, inplace=True)
    return state_df.head(10)

# --- LOAD DATA ---
all_df = pd.read_csv("all_data.csv")
all_df['order_purchase_timestamp'] = pd.to_datetime(all_df['order_purchase_timestamp'])

# --- SIDEBAR ---
with st.sidebar:
    st.image("https://github.com/dicodingacademy/assets/raw/main/logo.png")
    st.title("Filter Global Dashboard")
    
    min_date = all_df["order_purchase_timestamp"].min()
    max_date = all_df["order_purchase_timestamp"].max()

    start_date, end_date = st.date_input(
        label='Rentang Waktu Umum',
        min_value=min_date,
        max_value=max_date,
        value=[min_date, max_date]
    )

# Filter Data Berdasarkan Sidebar untuk Metrics Utama
main_df = all_df[(all_df["order_purchase_timestamp"] >= str(start_date)) & 
                (all_df["order_purchase_timestamp"] <= str(end_date))]

# Menyiapkan DataFrame spesifik sesuai kriteria Reviewer
category_rev_df = get_total_revenue_by_category(all_df) # Menggunakan all_df agar filter tahunan tetap akurat
state_cust_df = get_order_count_by_state(all_df)

# --- MAIN PAGE ---
st.header('E-Commerce Performance Dashboard')

# Metrics Section
col1, col2, col3 = st.columns(3)
with col1:
    total_orders = main_df.order_id.nunique()
    st.metric("Total Orders (Filtered)", value=total_orders)
with col2:
    total_revenue = format_currency(main_df.price.sum(), "BRL", locale='pt_BR')
    st.metric("Total Revenue (Filtered)", value=total_revenue)
with col3:
    total_customers = main_df.customer_unique_id.nunique()
    st.metric("Unique Customers (Filtered)", value=total_customers)

st.markdown("---")

# Row 2: Category & Geography
col_left, col_right = st.columns(2)

with col_left:
    st.subheader("Top 5 Product Categories (2017-2018)")
    fig, ax = plt.subplots(figsize=(10, 8))
    sns.barplot(
        x="price", 
        y="product_category_name_english", 
        data=category_rev_df, 
        palette="Blues_r",
        ax=ax
    )
    
    # Menambahkan Label Nilai (Revenue)
    for p in ax.patches:
        ax.annotate(f'R$ {p.get_width():,.2f}', 
                    (p.get_width(), p.get_y() + p.get_height() / 2), 
                    ha='left', va='center', 
                    xytext=(5, 0), 
                    textcoords='offset points',
                    fontsize=10)
    
    ax.set_xlabel("Total Revenue (BRL)")
    ax.set_ylabel(None)
    ax.set_title("Highest Revenue Categories (2017-2018)")
    st.pyplot(fig)

with col_right:
    st.subheader("Customer Distribution by State (2017)")
    fig, ax = plt.subplots(figsize=(10, 8))
    sns.barplot(
        x="customer_count", 
        y="customer_state", 
        data=state_cust_df, 
        palette="GnBu_r",
        ax=ax
    )
    
    # Menambahkan Label Nilai (Jumlah Customer)
    for p in ax.patches:
        ax.annotate(f'{int(p.get_width())}', 
                    (p.get_width(), p.get_y() + p.get_height() / 2), 
                    ha='left', va='center', 
                    xytext=(5, 0), 
                    textcoords='offset points',
                    fontsize=10,
                    fontweight='bold')
        
    ax.set_xlabel("Number of Unique Customers")
    ax.set_ylabel("State")
    ax.set_title("Total Customers per State in 2017")
    st.pyplot(fig)

st.caption('Copyright (c) Chosi\'in 2026')
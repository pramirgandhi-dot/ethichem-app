"""
Ethichem Laboratories - MR Visit & Order Management App
Mobile-friendly web app for medical representatives and order management.
"""

import json
import sqlite3
from pathlib import Path
from datetime import datetime
from typing import Optional

import streamlit as st
import pandas as pd

# Page config - mobile responsive
st.set_page_config(
    page_title="Ethichem Laboratories",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="auto"
)

# Custom CSS for mobile-friendly design
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;700&display=swap');
    
    .main {
        font-family: 'Poppins', sans-serif;
        background: linear-gradient(135deg, #f5f7fa 0%, #e4e8ec 100%);
        padding: 1rem;
    }
    
    .stApp {
        max-width: 1200px;
        margin: 0 auto;
    }
    
    .ethichem-header {
        background: linear-gradient(135deg, #2d5016 0%, #4a7c23 100%);
        color: white !important;
        padding: 1.5rem;
        border-radius: 12px;
        margin-bottom: 2rem;
        text-align: center;
        box-shadow: 0 4px 15px rgba(45, 80, 22, 0.3);
    }
    
    .ethichem-header h1 {
        color: white !important;
        font-weight: 700;
        margin: 0;
    }
    
    .ethichem-header p {
        color: rgba(255,255,255,0.9) !important;
        margin: 0.5rem 0 0 0;
    }
    
    .stTabs [data-baseweb="tab-list"] {
        gap: 0.5rem;
        background: white;
        padding: 0.5rem;
        border-radius: 10px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.08);
    }
    
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        padding: 0.5rem 1rem;
        font-weight: 600;
    }
    
    div[data-testid="stDataFrame"] {
        border-radius: 10px;
        overflow: hidden;
        box-shadow: 0 2px 10px rgba(0,0,0,0.08);
    }
    
    .product-card {
        background: white;
        border-radius: 12px;
        padding: 1rem;
        margin: 0.5rem 0;
        box-shadow: 0 2px 10px rgba(0,0,0,0.08);
        border: 1px solid #e8ecef;
    }
    
    .order-success {
        background: #d4edda;
        color: #155724;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
    }
    
    @media (max-width: 768px) {
        .main { padding: 0.5rem; }
        .ethichem-header { padding: 1rem; }
    }
</style>
""", unsafe_allow_html=True)

# Database setup (use /tmp for Streamlit Cloud compatibility)
DB_PATH = Path("/tmp/ethichem_data.db") if Path("/tmp").exists() else Path(__file__).parent / "ethichem_data.db"

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS visits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            mr_name TEXT,
            sr_no INTEGER,
            doctor_retailer_name TEXT,
            doctor_degree TEXT,
            address_contact TEXT,
            contact_no TEXT,
            city_town TEXT,
            date_of_visit DATE,
            new_routine TEXT,
            product_using_knowing TEXT,
            product_interest TEXT,
            product_ordered TEXT,
            getting_product_from TEXT,
            meeting_time TEXT,
            remarks TEXT,
            next_visit_date DATE,
            area_of_visit TEXT,
            visit_frequency TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT,
            contact TEXT,
            order_details TEXT,
            message TEXT,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

def add_visit(data: dict):
    conn = get_db()
    conn.execute("""
        INSERT INTO visits (
            mr_name, sr_no, doctor_retailer_name, doctor_degree, address_contact,
            contact_no, city_town, date_of_visit, new_routine, product_using_knowing,
            product_interest, product_ordered, getting_product_from, meeting_time,
            remarks, next_visit_date, area_of_visit, visit_frequency
        ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
    """, (
        data.get('mr_name', ''),
        data.get('sr_no', 0),
        data.get('doctor_retailer_name', ''),
        data.get('doctor_degree', ''),
        data.get('address_contact', ''),
        data.get('contact_no', ''),
        data.get('city_town', ''),
        data.get('date_of_visit', ''),
        data.get('new_routine', ''),
        data.get('product_using_knowing', ''),
        data.get('product_interest', ''),
        data.get('product_ordered', ''),
        data.get('getting_product_from', ''),
        data.get('meeting_time', ''),
        data.get('remarks', ''),
        data.get('next_visit_date', ''),
        data.get('area_of_visit', ''),
        data.get('visit_frequency', ''),
    ))
    conn.commit()
    conn.close()

def get_all_visits() -> pd.DataFrame:
    conn = get_db()
    df = pd.read_sql_query("SELECT * FROM visits ORDER BY date_of_visit DESC, id DESC", conn)
    conn.close()
    return df

def add_order(customer_name: str, contact: str, order_details: str, message: str):
    conn = get_db()
    conn.execute(
        "INSERT INTO orders (customer_name, contact, order_details, message) VALUES (?,?,?,?)",
        (customer_name, contact, order_details, message)
    )
    conn.commit()
    conn.close()

def get_orders() -> pd.DataFrame:
    conn = get_db()
    df = pd.read_sql_query("SELECT * FROM orders ORDER BY created_at DESC", conn)
    conn.close()
    return df

def load_products():
    products_path = Path(__file__).parent / "products.json"
    with open(products_path, "r", encoding="utf-8") as f:
        return json.load(f)

# Initialize DB
init_db()

# Header
st.markdown("""
<div class="ethichem-header">
    <h1>🌿 Ethichem Laboratories</h1>
    <p>Ayurvedic Products • MR Visit Management • Order Portal</p>
</div>
""", unsafe_allow_html=True)

# Main tabs
tab1, tab2, tab3, tab4 = st.tabs(["📋 Visit Entry", "📊 View Visits", "🛒 Products & Orders", "💬 Place Order"])

# Tab 1: Visit Entry Form
with tab1:
    st.subheader("Daily Visit Entry")
    with st.form("visit_form"):
        col1, col2 = st.columns(2)
        with col1:
            mr_name = st.text_input("MR Name *", placeholder="Medical Representative name")
            sr_no = st.number_input("Sr. No.", min_value=1, value=1)
            doctor_retailer_name = st.text_input("Name of Doctor / Retailer *", placeholder="Full name")
            doctor_degree = st.text_input("Doctor Degree", placeholder="e.g. MBBS, MD")
            address_contact = st.text_area("Address / Contact", placeholder="Full address")
            contact_no = st.text_input("Contact No.", placeholder="Phone number")
            city_town = st.text_input("City / Town", placeholder="City or town name")
            date_of_visit = st.date_input("Date of Visit", value=datetime.now().date())
        with col2:
            new_routine = st.selectbox("New / Routine", ["New", "Routine"])
            product_using_knowing = st.text_area("Which product of Ethichem He/She is using/knowing", placeholder="List products")
            product_interest = st.text_area("Product shown interest", placeholder="Products of interest")
            product_ordered = st.text_area("Product ordered", placeholder="Ordered items")
            getting_product_from = st.text_input("Getting product from", placeholder="Source/Supplier")
            meeting_time = st.text_input("Meeting time", placeholder="e.g. 10:00 AM")
            remarks = st.text_area("Remarks", placeholder="Additional notes")
            next_visit_date = st.date_input("Next visit date", value=datetime.now().date())
            area_of_visit = st.text_input("Area of visit", placeholder="Area/locality")
            visit_frequency = st.selectbox("Visit frequency", ["Weekly", "Fortnightly", "Monthly", "Quarterly", "Other"])

        submitted = st.form_submit_button("Save Visit")
        if submitted:
            if mr_name and doctor_retailer_name:
                add_visit({
                    "mr_name": mr_name, "sr_no": sr_no, "doctor_retailer_name": doctor_retailer_name,
                    "doctor_degree": doctor_degree, "address_contact": address_contact,
                    "contact_no": contact_no, "city_town": city_town, "date_of_visit": str(date_of_visit),
                    "new_routine": new_routine, "product_using_knowing": product_using_knowing,
                    "product_interest": product_interest, "product_ordered": product_ordered,
                    "getting_product_from": getting_product_from, "meeting_time": meeting_time,
                    "remarks": remarks, "next_visit_date": str(next_visit_date),
                    "area_of_visit": area_of_visit, "visit_frequency": visit_frequency
                })
                st.success("✅ Visit saved successfully!")
            else:
                st.error("Please fill MR Name and Doctor/Retailer Name.")

# Tab 2: View Visits (Sortable)
with tab2:
    st.subheader("Visit Records (Click column headers to sort)")
    df = get_all_visits()
    if df.empty:
        st.info("No visits recorded yet. Add visits in the 'Visit Entry' tab.")
    else:
        # Rename columns for display
        display_cols = {
            "mr_name": "MR Name", "sr_no": "Sr No", "doctor_retailer_name": "Doctor/Retailer",
            "doctor_degree": "Degree", "address_contact": "Address", "contact_no": "Contact",
            "city_town": "City", "date_of_visit": "Date", "new_routine": "New/Routine",
            "product_using_knowing": "Using/Knowing", "product_interest": "Interest",
            "product_ordered": "Ordered", "getting_product_from": "Getting From",
            "meeting_time": "Meeting Time", "remarks": "Remarks",
            "next_visit_date": "Next Visit", "area_of_visit": "Area", "visit_frequency": "Frequency"
        }
        df_display = df.rename(columns=display_cols)
        df_display = df_display[[c for c in display_cols.values() if c in df_display.columns]]
        st.dataframe(df_display, use_container_width=True, hide_index=True)
        st.download_button("📥 Download as CSV", df.to_csv(index=False), file_name=f"ethichem_visits_{datetime.now().strftime('%Y%m%d')}.csv", mime="text/csv")

# Tab 3: Products & Orders
with tab3:
    st.subheader("Product Catalog")
    st.markdown("Source: [ethichem.in](https://www.ethichem.in) • Select products and go to 'Place Order' tab to submit")
    products = load_products()
    categories = sorted(set(p["category"] for p in products if p.get("category")))
    cat_filter = st.selectbox("Filter by category", ["All"] + categories)
    
    filtered = [p for p in products if cat_filter == "All" or p.get("category") == cat_filter]
    
    # Store selected products in session for order tab
    if "cart" not in st.session_state:
        st.session_state.cart = []
    
    cols = st.columns(2)
    for i, p in enumerate(filtered):
        with cols[i % 2]:
            with st.container():
                price_str = f"₹{p['price']}" if p.get("price") and p["price"] > 0 else "Contact for price"
                st.markdown(f"**{p['name']}** - {price_str}")
                if p.get("category"): st.caption(p["category"])
                if p.get("url"): st.markdown(f"[View on ethichem.in →]({p['url']})")
                if st.button(f"Add to order", key=f"add_{p['name']}_{i}"):
                    st.session_state.cart.append(p)
                    st.rerun()
                st.divider()
    
    if st.session_state.cart:
        st.info("Selected: " + ", ".join(p["name"] for p in st.session_state.cart))
        if st.button("Clear selection"):
            st.session_state.cart = []
            st.rerun()

# Tab 4: Place Order (Message to Owner)
with tab4:
    st.subheader("Place Order / Send Message")
    st.info("Send your order or message through the app instead of WhatsApp. We'll respond promptly.")
    
    # Pre-fill from cart if products were selected
    default_order = ""
    if "cart" in st.session_state and st.session_state.cart:
        default_order = "\n".join(f"- {p['name']}" + (f" (₹{p['price']})" if p.get("price") else "") for p in st.session_state.cart)
    
    with st.form("order_form"):
        customer_name = st.text_input("Your Name *", placeholder="Name")
        contact = st.text_input("Contact No. / Email *", placeholder="Phone or email")
        order_details = st.text_area("Order Details", value=default_order, placeholder="List products and quantities, e.g.\n- Acilax Syrup x 5\n- Adamil Capsule x 2")
        message = st.text_area("Additional Message", placeholder="Any special instructions or notes")
        
        if st.form_submit_button("Submit Order"):
            if customer_name and contact:
                add_order(customer_name, contact, order_details or "-", message or "-")
                if "cart" in st.session_state:
                    st.session_state.cart = []
                st.success("✅ Order submitted! We'll contact you shortly.")
            else:
                st.error("Please enter your name and contact.")

# Sidebar - Order Inbox (for owner/MR to view)
with st.sidebar:
    st.subheader("📬 Order Inbox")
    orders_df = get_orders()
    if orders_df.empty:
        st.caption("No orders yet")
    else:
        for _, row in orders_df.head(10).iterrows():
            with st.expander(f"Order #{row['id']} - {row['customer_name']}"):
                st.write(f"**Contact:** {row['contact']}")
                st.write(f"**Order:** {row['order_details']}")
                st.write(f"**Message:** {row['message']}")
                st.caption(row['created_at'])

st.markdown("---")
st.caption("Ethichem Laboratories © | [Visit ethichem.in](https://www.ethichem.in) for full product range")

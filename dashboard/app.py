
import os
from pathlib import Path
from urllib.parse import quote_plus

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from sqlalchemy import create_engine

# --------------------------------------------------
# 1. Page configuration
# --------------------------------------------------

st.set_page_config(
    page_title="Marketplace Analytics Platform",
    page_icon="📊",
    layout="wide"
)

# --------------------------------------------------
# 2. Database connection
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

password = os.getenv("POSTGRES_PASSWORD")

if not password:
    st.error("Database password not configured.")
    st.stop()

connection_url = (
    "postgresql+psycopg2://marketplace_user:"
    f"{quote_plus(password)}"
    "@localhost:5432/marketplace_db"
)

@st.cache_resource
def get_engine():
    return create_engine(connection_url, pool_pre_ping=True)

engine = get_engine()

# --------------------------------------------------
# 3. Load analytical datasets
# --------------------------------------------------

@st.cache_data(ttl=300)
def load_data():
    daily = pd.read_sql(
        "SELECT * FROM daily_analytics ORDER BY event_date",
        engine
    )

    products = pd.read_sql(
        "SELECT * FROM product_analytics",
        engine
    )

    categories = pd.read_sql(
        "SELECT * FROM category_analytics",
        engine
    )

    return daily, products, categories

try:
    daily, products, categories = load_data()
except Exception as error:
    st.error(f"Could not load database data: {error}")
    st.stop()

# --------------------------------------------------
# 4. Dashboard header
# --------------------------------------------------

st.title("Marketplace Analytics Dashboard")

st.caption(
    "Retailrocket public dataset | Batch processing | "
    "PySpark + PostgreSQL"
)

st.divider()

# --------------------------------------------------
# 5. KPI metrics
# --------------------------------------------------

total_views = int(products["views"].sum())
total_carts = int(products["add_to_carts"].sum())
total_transactions = int(products["transactions"].sum())
total_products = int(products["itemid"].nunique())

col1, col2, col3, col4 = st.columns(4)

col1.metric("Product Views", f"{total_views:,}")
col2.metric("Add to Carts", f"{total_carts:,}")
col3.metric("Transaction Events", f"{total_transactions:,}")
col4.metric("Products", f"{total_products:,}")

st.divider()

# --------------------------------------------------
# 6. Daily event trends
# --------------------------------------------------

st.subheader("Daily Marketplace Activity")

daily_pivot = (
    daily.pivot(
        index="event_date",
        columns="event",
        values="event_count"
    )
    .fillna(0)
)

st.line_chart(daily_pivot)

# --------------------------------------------------
# 7. Top products
# --------------------------------------------------

st.subheader("Top 10 Products by Views")

top_products = products.nlargest(10, "views")

st.dataframe(
    top_products,
    use_container_width=True,
    hide_index=True
)

# --------------------------------------------------
# 8. Category performance
# --------------------------------------------------

st.subheader("Category Performance")

category_display = categories[
    categories["category"] != "Unknown"
].sort_values("views", ascending=False).head(15)

st.bar_chart(
    category_display.set_index("category")["views"]
)

# --------------------------------------------------
# 9. Footer
# --------------------------------------------------

st.divider()

st.caption(
    "Data source: Retailrocket public e-commerce dataset. "
    "Metrics represent recorded events, not unique orders or revenue."
)

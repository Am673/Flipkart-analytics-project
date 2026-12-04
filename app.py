
import os
import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy import create_engine, URL, text, bindparam
from sqlalchemy.exc import SQLAlchemyError

st.set_page_config(
    page_title="Flipkart Product Dashboard",
    layout="wide"
)

# ---------- MySQL connection settings ----------
DB_USER = os.getenv("DB_USER", "flipkart_app")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_NAME = os.getenv("DB_NAME", "flipkart_db")

if not DB_PASSWORD:
    st.error("MySQL password is missing.")
    st.info("Please set the DB_PASSWORD environment variable.")
    st.stop()

# Safely construct the connection URL
db_url = URL.create(
    drivername="mysql+pymysql",
    username=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=DB_PORT,
    database=DB_NAME
)

engine = create_engine(
    db_url,
    pool_pre_ping=True,
    connect_args={"connect_timeout": 10}
)

# ---------- Test database connection ----------
try:
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
        connection.execute(
            text("SELECT 1 FROM products_clean LIMIT 1")
        )

except SQLAlchemyError as error:
    st.error("MySQL connection failed or products_clean table is unavailable.")
    st.code(str(error).splitlines()[0])
    st.stop()

def run(sql, cats, brands):
    stmt = text(sql).bindparams(
        bindparam("cats", expanding=True),
        bindparam("brands", expanding=True),
    )
    return pd.read_sql(stmt, engine, params={"cats": cats, "brands": brands})


st.title("Flipkart Product Analytics Dashboard")

# ---------- Sidebar filters ----------
all_cats = pd.read_sql("select distinct category from products_clean order by category", engine)["category"].tolist()
all_brands = pd.read_sql("select distinct brand from products_clean order by brand", engine)["brand"].tolist()

st.sidebar.header("Filters")
cats = st.sidebar.multiselect("Category", all_cats, default=all_cats)
brands = st.sidebar.multiselect("Brand", all_brands, default=all_brands)

if not cats or not brands:
    st.warning("Select at least one category and one brand.")
    st.stop()

W = "where category in :cats and brand in :brands"

# ---------- KPI cards ----------
k = run(f"""select count(*) as products, avg(retail_price) as avg_price,
            avg(rating) as avg_rating, sum(num_reviews) as total_reviews
            from products_clean {W}""", cats, brands).iloc[0]

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total products", f"{int(k['products']):,}")
c2.metric("Average retail price", f"Rs {k['avg_price']:,.0f}")
c3.metric("Average rating", f"{k['avg_rating']:.2f}")
c4.metric("Total reviews", f"{int(k['total_reviews']):,}")

st.divider()

tab1, tab2, tab3, tab4 = st.tabs(["Products", "Price and discount", "Rating and reviews", "Sellers"])

# ---------- Tab 1: products ----------
with tab1:
    by_cat = run(f"select category, count(*) as products from products_clean {W} group by category", cats, brands)
    by_brand = run(f"select brand, count(*) as products from products_clean {W} group by brand order by products desc", cats, brands)
    by_sub = run(f"select category, sub_category, count(*) as products from products_clean {W} group by category, sub_category order by products desc", cats, brands)
    a, b = st.columns(2)
    a.plotly_chart(px.pie(by_cat, names="category", values="products", title="Products by category"), use_container_width=True)
    b.plotly_chart(px.bar(by_brand, x="brand", y="products", title="Products by brand"), use_container_width=True)
    st.subheader("Products by category and subcategory")
    st.dataframe(by_sub, use_container_width=True)

# ---------- Tab 2: price and discount ----------
with tab2:
    price = run(f"""select category, avg(retail_price) as avg_retail, avg(discount_price) as avg_discount_price,
                    avg(discount_percentage) as avg_discount_pct
                    from products_clean {W} group by category""", cats, brands)
    st.dataframe(price.round(2), use_container_width=True)
    st.plotly_chart(px.bar(price, x="category", y=["avg_retail", "avg_discount_price"], barmode="group",
                           title="Retail price vs discount price"), use_container_width=True)
    drange = run(f"select discount_range, count(*) as products from products_clean {W} group by discount_range", cats, brands)
    st.plotly_chart(px.bar(drange, x="discount_range", y="products", title="Products by discount range"), use_container_width=True)
    top = run(f"select product_name, brand, discount_amount from products_clean {W} order by discount_amount desc limit 10", cats, brands)
    st.subheader("Top 10 products by discount amount")
    st.dataframe(top, use_container_width=True)

# ---------- Tab 3: rating and reviews ----------
with tab3:
    rr = run(f"select rating_range, count(*) as products from products_clean {W} group by rating_range", cats, brands)
    st.plotly_chart(px.bar(rr, x="rating_range", y="products", title="Products by rating range"), use_container_width=True)
    cr = run(f"select category, avg(rating) as avg_rating from products_clean {W} group by category", cats, brands)
    st.plotly_chart(px.bar(cr, x="category", y="avg_rating", title="Average rating by category"), use_container_width=True)
    top_rev = run(f"select product_name, brand, num_reviews from products_clean {W} order by num_reviews desc limit 10", cats, brands)
    st.subheader("Top 10 products by reviews")
    st.dataframe(top_rev, use_container_width=True)
    sample = run(f"select rating, num_reviews from products_clean {W} limit 3000", cats, brands)
    st.plotly_chart(px.scatter(sample, x="rating", y="num_reviews", title="Rating vs number of reviews (sample)"), use_container_width=True)

# ---------- Tab 4: sellers ----------
with tab4:
    sellers = run(f"""select seller_name, count(*) as listings, avg(rating) as avg_rating,
                      avg(discount_percentage) as avg_discount_pct
                      from products_clean {W} group by seller_name order by listings desc limit 10""", cats, brands)
    st.subheader("Top 10 sellers by listings, rating and discount")
    st.dataframe(sellers.round(2), use_container_width=True)
    best_disc = run(f"select seller_name, avg(discount_percentage) as avg_discount_pct from products_clean {W} group by seller_name order by avg_discount_pct desc limit 10", cats, brands)
    st.plotly_chart(px.bar(best_disc, x="seller_name", y="avg_discount_pct", title="Top 10 sellers by average discount"), use_container_width=True)
    stock = run(f"select seller_name, stock_status, count(*) as products from products_clean {W} group by seller_name, stock_status", cats, brands)
    st.plotly_chart(px.bar(stock, x="seller_name", y="products", color="stock_status", title="Stock status by seller"), use_container_width=True)
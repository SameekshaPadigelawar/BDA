import streamlit as st
import psycopg2
import pandas as pd
import time

st.set_page_config(page_title="Ad Fraud Dashboard", layout="wide")

st.title("🚨 Real-Time Ad Fraud Detection Dashboard")

conn = psycopg2.connect(
    dbname="ads",
    user="postgres",
    password="mysql",
    host="localhost"
)

# Placeholders
metric_ph = st.empty()
table_ph = st.empty()
chart_ph = st.empty()
trend_ph = st.empty()

def clean_ip(ip):
    if str(ip).startswith(("192.168.", "10.", "172.")):
        return "Private Network"
    return ip


while True:

    df = pd.read_sql(
        "SELECT * FROM fraud_data ORDER BY timestamp DESC LIMIT 200",
        conn
    )

    if df.empty:
        st.warning("Waiting for data...")
        time.sleep(1)
        continue

    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df["ip_clean"] = df["ip"].apply(clean_ip)

    # ---------------- METRICS ----------------
    total = len(df)
    unique_ips = df["ip_clean"].nunique()
    top_country = df["country"].mode()[0]

    with metric_ph.container():
        c1, c2, c3 = st.columns(3)
        c1.metric("🚨 Total Fraud", total)
        c2.metric("🌐 Unique IPs", unique_ips)
        c3.metric("🌍 Top Country", top_country)

    # ---------------- TABLE ----------------
    with table_ph.container():
        st.subheader("📋 Recent Fraud Events")
        st.dataframe(df, use_container_width=True)

    # ---------------- BAR CHARTS ----------------
    with chart_ph.container():
        st.subheader("📊 Fraud Analysis")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### 🌍 Country")
            st.bar_chart(df["country"].value_counts())

        with col2:
            st.markdown("### 🚨 IP")
            ip_data = df.groupby("ip_clean").size()
            st.bar_chart(ip_data)

    # ---------------- REAL-TIME TREND ----------------

    st.subheader("📈 Live Fraud Trend (Last 30 sec)")

    trend_placeholder = st.empty()   # ✅ create ONCE

    while True:

        df["timestamp"] = pd.to_datetime(df["timestamp"])

        last_30 = df[df["timestamp"] > (pd.Timestamp.now() - pd.Timedelta(seconds=30))]

        trend = last_30.groupby(
           last_30["timestamp"].dt.floor("1s")
        ).size()

        trend = trend.cumsum()

        trend = trend.sort_index()

    # ✅ THIS replaces the old graph instead of stacking
        trend_placeholder.line_chart(trend)

        time.sleep(1)









# import streamlit as st
# import psycopg2
# import pandas as pd
# import time

# st.set_page_config(page_title="Ad Fraud Dashboard", layout="wide")

# st.title("🚨 Real-Time Ad Fraud Detection Dashboard")

# # ---------------- DB CONNECTION ----------------
# conn = psycopg2.connect(
#     dbname="ads",
#     user="postgres",
#     password="mysql",
#     host="localhost"
# )

# # ---------------- PLACEHOLDERS ----------------
# metric_placeholder = st.empty()
# table_placeholder = st.empty()
# charts_placeholder = st.empty()
# trend_placeholder = st.empty()
# alert_placeholder = st.empty()

# # ---------------- CLEAN IP ----------------
# def clean_ip(ip):
#     if str(ip).startswith(("192.168.", "10.", "172.")):
#         return "Private Network"
#     return ip


# # ---------------- LIVE LOOP ----------------
# while True:

#     # Fetch fresh data
#     query = "SELECT * FROM fraud_data ORDER BY timestamp DESC LIMIT 200"
#     df = pd.read_sql(query, conn)

#     if df.empty:
#         table_placeholder.warning("No data yet...")
#         time.sleep(1)
#         continue

#     # Clean data
#     df["country"] = df["country"].fillna("Unknown")
#     df["country"] = df["country"].replace(["", "None", "null"], "Unknown")
#     df["ip_clean"] = df["ip"].apply(clean_ip)

#     # ---------------- METRICS ----------------
#     total = len(df)
#     unique_ips = df["ip_clean"].nunique()
#     top_country = (
#         df[df["country"] != "Unknown"]["country"].mode()[0]
#         if not df[df["country"] != "Unknown"].empty
#         else "N/A"
#     )

#     with metric_placeholder.container():
#         col1, col2, col3 = st.columns(3)
#         col1.metric("🚨 Total Fraud Events", total)
#         col2.metric("🌐 Unique IPs", unique_ips)
#         col3.metric("🌍 Top Country", top_country)

#     # ---------------- TABLE ----------------
#     with table_placeholder.container():
#         st.subheader("📋 Recent Fraud Events")
#         st.dataframe(df, use_container_width=True)

#     # ---------------- CHARTS ----------------
#     with charts_placeholder.container():
#         st.subheader("📊 Fraud Analysis")
#         col1, col2 = st.columns(2)

#         with col1:
#             st.markdown("### 🌍 Fraud by Country")
#             country_data = df[df["country"] != "Unknown"]["country"].value_counts()
#             st.bar_chart(country_data)

#         with col2:
#             st.markdown("### 🚨 Fraud by IP Address")
#             ip_data = df.groupby("ip_clean").size().reset_index(name="fraud_count")
#             ip_data = ip_data.sort_values(by="fraud_count", ascending=False)
#             top_ips = ip_data.head(10)
#             st.bar_chart(top_ips.set_index("ip_clean")["fraud_count"])

#     # ---------------- TREND ----------------
#     with trend_placeholder.container():
#         st.subheader("📈 Fraud Trend Over Time")
#         df["timestamp"] = pd.to_datetime(df["timestamp"])
#         trend = df.groupby(df["timestamp"].dt.floor("s")).size()
#         st.line_chart(trend)

#     # ---------------- ALERT ----------------
#     with alert_placeholder.container():
#         if total > 20:
#             st.error("🚨 High Fraud Activity Detected!")

#     # ⚡ Smooth refresh (no full rerun)
#     time.sleep(1)





# import streamlit as st
# import psycopg2
# import pandas as pd
# import time

# st.set_page_config(page_title="Ad Fraud Dashboard", layout="wide")

# st.title("🚨 Real-Time Ad Fraud Detection Dashboard")

# # ---------------- DB CONNECTION ----------------
# conn = psycopg2.connect(
#     dbname="ads",
#     user="postgres",
#     password="mysql",
#     host="localhost"
# )

# # ---------------- FETCH DATA ----------------
# query = "SELECT * FROM fraud_data ORDER BY timestamp DESC LIMIT 200"
# df = pd.read_sql(query, conn)

# # ---------------- EMPTY CHECK ----------------
# if df.empty:
#     st.warning("No data available yet...")
#     st.stop()

# # ---------------- CLEAN DATA ----------------

# # Fix country issues
# df["country"] = df["country"].fillna("Unknown")
# df["country"] = df["country"].replace(["", "None", "null"], "Unknown")

# # Clean IPs (handle private networks)
# def clean_ip(ip):
#     if str(ip).startswith("192.168.") or str(ip).startswith("10.") or str(ip).startswith("172."):
#         return "Private Network"
#     return ip

# df["ip_clean"] = df["ip"].apply(clean_ip)

# # ---------------- METRICS ----------------
# total = len(df)
# unique_ips = df["ip_clean"].nunique()
# top_country = df[df["country"] != "Unknown"]["country"].mode()[0] if not df[df["country"] != "Unknown"].empty else "N/A"

# col1, col2, col3 = st.columns(3)

# col1.metric("🚨 Total Fraud Events", total)
# col2.metric("🌐 Unique IPs", unique_ips)
# col3.metric("🌍 Top Country", top_country)

# st.divider()

# # ---------------- TABLE ----------------
# st.subheader("📋 Recent Fraud Events")
# st.dataframe(df, use_container_width=True)

# st.divider()

# # ---------------- SIDE-BY-SIDE CHARTS ----------------
# st.subheader("📊 Fraud Analysis")

# col1, col2 = st.columns(2)

# # 🌍 Country Chart
# with col1:
#     st.markdown("### 🌍 Fraud by Country")
#     country_data = df[df["country"] != "Unknown"]["country"].value_counts()
#     st.bar_chart(country_data)

# # 🚨 IP Chart
# with col2:
#     st.markdown("### 🚨 Fraud by IP Address")

#     ip_data = df.groupby("ip_clean").size().reset_index(name="fraud_count")
#     ip_data = ip_data.sort_values(by="fraud_count", ascending=False)

#     top_ips = ip_data.head(10)
#     st.bar_chart(top_ips.set_index("ip_clean")["fraud_count"])

# st.divider()

# # ---------------- TOP IP TABLE ----------------
# st.subheader("🔥 Top 5 Fraud IPs")
# st.table(ip_data.head(5))

# st.divider()

# # ---------------- TREND ----------------
# st.subheader("📈 Fraud Trend Over Time")

# df["timestamp"] = pd.to_datetime(df["timestamp"])
# trend = df.groupby(df["timestamp"].dt.floor("s")).size()

# st.line_chart(trend)

# st.divider()

# # ---------------- ALERT ----------------
# if total > 20:
#     st.error("🚨 High Fraud Activity Detected!")

# # ---------------- AUTO REFRESH ----------------
# time.sleep(2)
# st.rerun()
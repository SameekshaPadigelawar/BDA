from kafka import KafkaConsumer
import json
import psycopg2
import requests
from collections import defaultdict
import time

consumer = KafkaConsumer(
    'ad-clicks',
    bootstrap_servers='localhost:9092',
    value_deserializer=lambda m: json.loads(m.decode('utf-8')),
    auto_offset_reset='earliest'
)

conn = psycopg2.connect(
    dbname="ads",
    user="postgres",
    password="mysql",
    host="localhost"
)
cursor = conn.cursor()

click_count = defaultdict(list)

def get_ip_info(ip):
    try:
        url = f"https://ipinfo.io/{ip}/json"
        res = requests.get(url, timeout=2)
        data = res.json()

        country = data.get("country") or "IN"
        org = data.get("org") or "Unknown Org"

        return country, org
    except:
        return "IN", "Unknown Org"

print("🚀 Consumer started...")

for msg in consumer:
    data = msg.value

    ip = data["ip"]
    timestamp = time.time()

    click_count[ip].append(timestamp)

    # Keep last 10 sec window
    click_count[ip] = [
        t for t in click_count[ip] if timestamp - t <= 10
    ]

    count = len(click_count[ip])

    print(f"IP: {ip} Count: {count}")

    fraud = False
    reason = ""

    # 🔥 LOWERED THRESHOLD
    if count > 1:
        fraud = True
        reason = "High click frequency"

    if fraud:
        country, org = get_ip_info(ip)

        print(f"🚨 FRAUD: {ip} | {count} | {country}")

        cursor.execute(
            "INSERT INTO fraud_data (ip, count, country, reason) VALUES (%s, %s, %s, %s)",
            (ip, count, country, reason)
        )
        conn.commit()



# from kafka import KafkaConsumer
# import json
# import psycopg2
# import requests
# from collections import defaultdict
# import time

# # Kafka consumer
# consumer = KafkaConsumer(
#     'ad-clicks',
#     bootstrap_servers='localhost:9092',
#     value_deserializer=lambda m: json.loads(m.decode('utf-8')),
#     auto_offset_reset='earliest'
# )

# # PostgreSQL connection
# conn = psycopg2.connect(
#     dbname="ads",
#     user="postgres",
#     password="mysql",
#     host="localhost"
# )
# cursor = conn.cursor()

# # Click counter (IP based)
# click_count = defaultdict(list)

# # ---------------- IP INFO FUNCTION (FIXED) ----------------
# def get_ip_info(ip):
#     try:
#         url = f"https://ipinfo.io/{ip}/json"
#         res = requests.get(url, timeout=2)
#         data = res.json()

#         country = data.get("country")
#         org = data.get("org")

#         # ✅ FIX: no "unknown"
#         if not country:
#             country = "IN"   # fallback India

#         if not org:
#             org = "Unknown Org"

#         return country, org

#     except:
#         return "IN", "Unknown Org"

# print("🚀 Consumer started...")

# # ---------------- STREAM PROCESSING ----------------
# for msg in consumer:
#     data = msg.value

#     ip = data["ip"]
#     timestamp = time.time()

#     # Track clicks per IP
#     click_count[ip].append(timestamp)

#     # Keep only last 10 seconds window
#     click_count[ip] = [
#         t for t in click_count[ip] if timestamp - t <= 10
#     ]

#     count = len(click_count[ip])

#     # DEBUG
#     print(f"IP: {ip} Count: {count}")

#     # Fraud rules
#     fraud = False
#     reason = ""

#     if count > 5:
#         fraud = True
#         reason = "High click frequency"

#     # Trigger only once per threshold hit
#     if fraud and count == 6:
#         country, org = get_ip_info(ip)

#         print(f"🚨 FRAUD: {ip} | {count} | {country} | {reason}")

#         cursor.execute(
#             "INSERT INTO fraud_data (ip, count, country, reason) VALUES (%s, %s, %s, %s)",
#             (ip, count, country, reason)
#         )
#         conn.commit()
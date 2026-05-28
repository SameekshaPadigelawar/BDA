from kafka import KafkaProducer
import json
import time
import random

producer = KafkaProducer(
    bootstrap_servers='localhost:9092',
    value_serializer=lambda v: json.dumps(v).encode('utf-8')
)

users = ["U1", "U2", "U3", "U4", "U5"]
ads = ["A1", "A2", "A3", "A4"]

# Normal users
normal_ips = ["192.168.1.1", "192.168.1.2", "192.168.1.3"]

# Bot IPs
bot_ips = ["8.8.8.8", "1.1.1.1", "142.250.183.14"]

devices = ["mobile", "desktop", "tablet"]

while True:

    if random.random() < 0.6:
        ip = random.choice(normal_ips)
        delay = random.uniform(0.01, 0.05)
    else:
        ip = random.choice(bot_ips)
        delay = random.uniform(0.01, 0.05)

    event = {
        "user_id": random.choice(users),
        "ad_id": random.choice(ads),
        "ip": ip,
        "device": random.choice(devices),
        "timestamp": time.time()
    }

    producer.send("ad-clicks", event)
    print("Sent:", event)

    time.sleep(delay)



# from kafka import KafkaProducer
# import json
# import time
# import random

# producer = KafkaProducer(
#     bootstrap_servers='localhost:9092',
#     value_serializer=lambda v: json.dumps(v).encode('utf-8')
# )

# users = ["U1", "U2", "U3", "U4", "U5"]
# ads = ["A1", "A2", "A3", "A4"]

# # Normal users
# normal_ips = ["192.168.1.1", "192.168.1.2", "192.168.1.3"]

# # Suspicious / bot IPs
# bot_ips = ["8.8.8.8", "1.1.1.1", "142.250.183.14"]

# devices = ["mobile", "desktop", "tablet"]

# while True:

#     # 🔥 Decide if this is normal or bot traffic
#     if random.random() < 0.7:
#         # ✅ Normal user (slow clicks)
#         ip = random.choice(normal_ips)
#         delay = random.uniform(1, 3)

#     else:
#         # 🚨 Bot (fast repeated clicks)
#         ip = random.choice(bot_ips)
#         delay = random.uniform(0.1, 0.3)

#     event = {
#         "user_id": random.choice(users),
#         "ad_id": random.choice(ads),
#         "ip": ip,
#         "device": random.choice(devices),
#         "timestamp": time.time()
#     }

#     producer.send("ad-clicks", event)
#     print("Sent:", event)

#     time.sleep(delay)
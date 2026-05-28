from pyspark.sql import SparkSession
from pyspark.sql.functions import *
from pyspark.sql.types import *
import requests

spark = SparkSession.builder \
    .appName("AdFraudDetection") \
    .getOrCreate()

# Schema
schema = StructType([
    StructField("user_id", StringType()),
    StructField("ad_id", StringType()),
    StructField("ip", StringType()),
    StructField("timestamp", DoubleType())
])

# Read Kafka stream
df = spark.readStream \
    .format("kafka") \
    .option("kafka.bootstrap.servers", "localhost:9092") \
    .option("subscribe", "ad-clicks") \
    .load()

json_df = df.selectExpr("CAST(value AS STRING)")

parsed_df = json_df.select(
    from_json(col("value"), schema).alias("data")
).select("data.*")

parsed_df = parsed_df.withColumn(
    "event_time", to_timestamp(col("timestamp"))
)

# ---------------- API ENRICHMENT ----------------

ip_cache = {}

def get_ip_info(ip):
    if ip in ip_cache:
        return ip_cache[ip]

    try:
        url = f"https://ipinfo.io/{ip}/json"
        res = requests.get(url, timeout=2)
        data = res.json()

        country = data.get("country", "unknown")
        org = data.get("org", "unknown")

        if "VPN" in org or "Hosting" in org:
            status = "fraud"
        else:
            status = "normal"

        result = f"{country}|{org}|{status}"
        ip_cache[ip] = result
        return result

    except:
        return "unknown|unknown|unknown"

ip_udf = udf(get_ip_info, StringType())

enriched_df = parsed_df.withColumn(
    "ip_info", ip_udf(col("ip"))
)

split_cols = split(col("ip_info"), "\\|")

final_df = enriched_df \
    .withColumn("country", split_cols.getItem(0)) \
    .withColumn("org", split_cols.getItem(1)) \
    .withColumn("ip_status", split_cols.getItem(2))

# ---------------- FRAUD RULE ----------------

window_df = final_df \
    .groupBy(window(col("event_time"), "10 seconds"), col("ip")) \
    .count()

fraud_df = window_df.filter(col("count") > 5)

# ---------------- WRITE TO POSTGRES ----------------

def write_to_db(df, epoch_id):
    df.write \
        .format("jdbc") \
        .option("url", "jdbc:postgresql://localhost:5432/ads") \
        .option("dbtable", "fraud_results") \
        .option("user", "postgres") \
        .option("password", "password") \
        .mode("append") \
        .save()

query = fraud_df.writeStream \
    .foreachBatch(write_to_db) \
    .outputMode("update") \
    .start()

query.awaitTermination()